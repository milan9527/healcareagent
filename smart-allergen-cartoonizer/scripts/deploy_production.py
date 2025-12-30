#!/usr/bin/env python3
"""
Production deployment script for Smart Allergen Cartoonizer.
"""

import os
import sys
import json
import subprocess
import boto3
from pathlib import Path
import argparse


def run_command(command, cwd=None, check=True):
    """Run a shell command and return the result."""
    print(f"Running: {' '.join(command)}")
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
    
    if check and result.returncode != 0:
        print(f"Command failed with exit code {result.returncode}")
        print(f"STDOUT: {result.stdout}")
        print(f"STDERR: {result.stderr}")
        sys.exit(1)
    
    return result


def get_aws_account_id():
    """Get the current AWS account ID."""
    try:
        sts = boto3.client('sts')
        return sts.get_caller_identity()['Account']
    except Exception as e:
        print(f"Error getting AWS account ID: {e}")
        sys.exit(1)


def deploy_iam_roles(project_name, environment, region):
    """Deploy IAM roles using CloudFormation."""
    print(f"\n🔐 Deploying IAM roles for {project_name}-{environment}...")
    
    stack_name = f"{project_name}-{environment}-iam-roles"
    template_path = Path(__file__).parent.parent / "infrastructure" / "cloudformation" / "iam-roles.yaml"
    
    command = [
        "aws", "cloudformation", "deploy",
        "--template-file", str(template_path),
        "--stack-name", stack_name,
        "--parameter-overrides",
        f"ProjectName={project_name}",
        f"Environment={environment}",
        "--capabilities", "CAPABILITY_NAMED_IAM",
        "--region", region
    ]
    
    run_command(command)
    print("✅ IAM roles deployed successfully")


def create_ecr_repositories(project_name, region):
    """Create ECR repositories for container images."""
    print(f"\n📦 Creating ECR repositories...")
    
    ecr = boto3.client('ecr', region_name=region)
    repositories = ['patient-agent', 'admin-api']
    
    for repo in repositories:
        repo_name = f"{project_name}/{repo}"
        try:
            ecr.create_repository(repositoryName=repo_name)
            print(f"✅ Created ECR repository: {repo_name}")
        except ecr.exceptions.RepositoryAlreadyExistsException:
            print(f"✅ ECR repository already exists: {repo_name}")
        except Exception as e:
            print(f"❌ Error creating ECR repository {repo_name}: {e}")
            sys.exit(1)


def build_and_push_images(project_name, region, account_id):
    """Build and push Docker images to ECR."""
    print(f"\n🐳 Building and pushing Docker images...")
    
    # Login to ECR
    ecr_uri = f"{account_id}.dkr.ecr.{region}.amazonaws.com"
    login_command = ["aws", "ecr", "get-login-password", "--region", region]
    login_result = run_command(login_command)
    
    docker_login = ["docker", "login", "--username", "AWS", "--password-stdin", ecr_uri]
    subprocess.run(docker_login, input=login_result.stdout, text=True, check=True)
    
    project_root = Path(__file__).parent.parent
    
    # Build and push patient agent
    agent_image = f"{ecr_uri}/{project_name}/patient-agent:latest"
    run_command(["docker", "build", "-f", "Dockerfile.agent", "-t", agent_image, "."], cwd=project_root)
    run_command(["docker", "push", agent_image])
    print(f"✅ Pushed patient agent image: {agent_image}")
    
    # Build and push admin API
    admin_image = f"{ecr_uri}/{project_name}/admin-api:latest"
    run_command(["docker", "build", "-f", "Dockerfile.admin", "-t", admin_image, "."], cwd=project_root)
    run_command(["docker", "push", admin_image])
    print(f"✅ Pushed admin API image: {admin_image}")


def create_ecs_cluster(project_name, environment, region):
    """Create ECS cluster."""
    print(f"\n🚀 Creating ECS cluster...")
    
    ecs = boto3.client('ecs', region_name=region)
    cluster_name = f"{project_name}-{environment}"
    
    try:
        ecs.create_cluster(
            clusterName=cluster_name,
            capacityProviders=['FARGATE'],
            defaultCapacityProviderStrategy=[
                {
                    'capacityProvider': 'FARGATE',
                    'weight': 1
                }
            ]
        )
        print(f"✅ Created ECS cluster: {cluster_name}")
    except ecs.exceptions.ClusterAlreadyExistsException:
        print(f"✅ ECS cluster already exists: {cluster_name}")
    except Exception as e:
        print(f"❌ Error creating ECS cluster: {e}")
        sys.exit(1)


def register_task_definition(project_name, environment, region, account_id):
    """Register ECS task definition."""
    print(f"\n📋 Registering ECS task definition...")
    
    task_def_path = Path(__file__).parent.parent / "infrastructure" / "ecs" / "task-definition.json"
    
    # Read and update task definition
    with open(task_def_path, 'r') as f:
        task_def = json.load(f)
    
    # Replace placeholders
    task_def_str = json.dumps(task_def)
    task_def_str = task_def_str.replace("ACCOUNT_ID", account_id)
    task_def = json.loads(task_def_str)
    
    # Update role ARNs
    task_def['executionRoleArn'] = f"arn:aws:iam::{account_id}:role/{project_name}-{environment}-agentcore-execution-role"
    task_def['taskRoleArn'] = f"arn:aws:iam::{account_id}:role/{project_name}-{environment}-ecs-task-role"
    
    # Register task definition
    ecs = boto3.client('ecs', region_name=region)
    response = ecs.register_task_definition(**task_def)
    
    task_def_arn = response['taskDefinition']['taskDefinitionArn']
    print(f"✅ Registered task definition: {task_def_arn}")
    
    return task_def_arn


def create_cloudwatch_logs(project_name, region):
    """Create CloudWatch log groups."""
    print(f"\n📊 Creating CloudWatch log groups...")
    
    logs = boto3.client('logs', region_name=region)
    log_groups = [
        f"/ecs/{project_name}/patient-agent",
        f"/ecs/{project_name}/admin-api"
    ]
    
    for log_group in log_groups:
        try:
            logs.create_log_group(logGroupName=log_group)
            print(f"✅ Created log group: {log_group}")
        except logs.exceptions.ResourceAlreadyExistsException:
            print(f"✅ Log group already exists: {log_group}")
        except Exception as e:
            print(f"❌ Error creating log group {log_group}: {e}")


def create_production_env_file(project_name, environment):
    """Create production environment file template."""
    print(f"\n📝 Creating production environment file...")
    
    env_file = Path(__file__).parent.parent / f".env.{environment}"
    
    with open(env_file, 'w') as f:
        f.write(f"""# Production environment configuration for {project_name}
# Update these values with your actual AWS resource ARNs

# AWS Configuration
AWS_REGION=us-west-2
ENVIRONMENT={environment}

# Database Configuration
DATABASE_CLUSTER_ARN=arn:aws:rds:us-west-2:ACCOUNT_ID:cluster:{project_name}-{environment}-db
DATABASE_SECRET_ARN=arn:aws:secretsmanager:us-west-2:ACCOUNT_ID:secret:{project_name}-{environment}-db-secret

# S3 Configuration
S3_BUCKET_NAME={project_name}-{environment}-storage

# Cognito Configuration
COGNITO_USER_POOL_ID=us-west-2_XXXXXXXXX
COGNITO_CLIENT_ID=XXXXXXXXXXXXXXXXXXXXXXXXXX

# AgentCore Configuration
AGENTCORE_LOG_LEVEL=INFO
AGENTCORE_RUNTIME_MODE=production

# Security Configuration
ENCRYPTION_KEY_ARN=arn:aws:kms:us-west-2:ACCOUNT_ID:key/XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX

# Monitoring Configuration
ENABLE_METRICS=true
ENABLE_TRACING=true
""")
    
    print(f"✅ Created environment file: {env_file}")
    print("⚠️  Please update the ARNs and IDs with your actual AWS resources")


def main():
    """Main deployment function."""
    parser = argparse.ArgumentParser(description='Deploy Smart Allergen Cartoonizer to production')
    parser.add_argument('--project-name', default='smart-allergen-cartoonizer', help='Project name')
    parser.add_argument('--environment', default='prod', help='Environment name')
    parser.add_argument('--region', default='us-west-2', help='AWS region')
    parser.add_argument('--skip-build', action='store_true', help='Skip Docker build and push')
    parser.add_argument('--skip-iam', action='store_true', help='Skip IAM role deployment')
    
    args = parser.parse_args()
    
    print("Smart Allergen Cartoonizer - Production Deployment")
    print("=" * 60)
    print(f"Project: {args.project_name}")
    print(f"Environment: {args.environment}")
    print(f"Region: {args.region}")
    print("=" * 60)
    
    # Get AWS account ID
    account_id = get_aws_account_id()
    print(f"AWS Account ID: {account_id}")
    
    try:
        # Deploy IAM roles
        if not args.skip_iam:
            deploy_iam_roles(args.project_name, args.environment, args.region)
        
        # Create ECR repositories
        create_ecr_repositories(args.project_name, args.region)
        
        # Build and push images
        if not args.skip_build:
            build_and_push_images(args.project_name, args.region, account_id)
        
        # Create CloudWatch log groups
        create_cloudwatch_logs(args.project_name, args.region)
        
        # Create ECS cluster
        create_ecs_cluster(args.project_name, args.environment, args.region)
        
        # Register task definition
        task_def_arn = register_task_definition(args.project_name, args.environment, args.region, account_id)
        
        # Create production environment file
        create_production_env_file(args.project_name, args.environment)
        
        print("\n" + "=" * 60)
        print("🎉 Production deployment setup complete!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Update the .env.prod file with your actual AWS resource ARNs")
        print("2. Set up your Aurora PostgreSQL database")
        print("3. Configure your Cognito user pools")
        print("4. Create an S3 bucket for file storage")
        print("5. Set up your VPC and security groups")
        print("6. Create an ECS service to run the task definition")
        print("7. Set up Application Load Balancer for public access")
        print("8. Configure Route 53 for DNS")
        print("9. Set up SSL certificates")
        print("\nFor detailed instructions, see doc/DEPLOYMENT.md")
        
    except Exception as e:
        print(f"\n❌ Deployment failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
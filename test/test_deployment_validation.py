#!/usr/bin/env python3
"""
Test suite for validating production deployment configurations.
"""

import json
import yaml
import os
import sys
from pathlib import Path
import subprocess
import tempfile

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def test_cloudformation_template_validation():
    """Test CloudFormation template syntax and structure."""
    print("Testing CloudFormation template validation...")
    
    template_path = project_root / "infrastructure" / "cloudformation" / "iam-roles.yaml"
    assert template_path.exists(), f"CloudFormation template not found: {template_path}"
    
    # Read template content as text for basic validation
    with open(template_path, 'r') as f:
        template_content = f.read()
    
    # Check required sections exist in the template
    required_sections = [
        'AWSTemplateFormatVersion:',
        'Description:',
        'Parameters:',
        'Resources:',
        'Outputs:'
    ]
    
    for section in required_sections:
        assert section in template_content, f"Missing section: {section}"
    
    # Check required parameters
    assert 'ProjectName:' in template_content
    assert 'Environment:' in template_content
    
    # Check required resources
    assert 'AgentCoreExecutionRole:' in template_content
    assert 'AdminAPIExecutionRole:' in template_content
    assert 'ECSTaskRole:' in template_content
    
    # Check IAM role types
    assert 'Type: AWS::IAM::Role' in template_content
    
    # Check for required policies
    assert 'BedrockAccess' in template_content
    assert 'DatabaseAccess' in template_content
    assert 'S3Access' in template_content
    assert 'CognitoAccess' in template_content
    
    print("✅ CloudFormation template validation passed")


def test_ecs_task_definition_validation():
    """Test ECS task definition structure."""
    print("Testing ECS task definition validation...")
    
    task_def_path = project_root / "infrastructure" / "ecs" / "task-definition.json"
    assert task_def_path.exists(), f"Task definition not found: {task_def_path}"
    
    # Load and validate JSON syntax
    with open(task_def_path, 'r') as f:
        task_def = json.load(f)
    
    # Check required fields
    assert 'family' in task_def
    assert 'networkMode' in task_def
    assert 'requiresCompatibilities' in task_def
    assert 'cpu' in task_def
    assert 'memory' in task_def
    assert 'executionRoleArn' in task_def
    assert 'taskRoleArn' in task_def
    assert 'containerDefinitions' in task_def
    
    # Check container definitions
    containers = task_def['containerDefinitions']
    assert len(containers) == 2
    
    container_names = [c['name'] for c in containers]
    assert 'patient-agent' in container_names
    assert 'admin-api' in container_names
    
    # Check each container has required fields
    for container in containers:
        assert 'name' in container
        assert 'image' in container
        assert 'portMappings' in container
        assert 'essential' in container
        assert 'environment' in container
        assert 'secrets' in container
        assert 'logConfiguration' in container
        assert 'healthCheck' in container
    
    print("✅ ECS task definition validation passed")


def test_docker_configurations():
    """Test Docker configurations."""
    print("Testing Docker configurations...")
    
    # Test Dockerfile.agent
    agent_dockerfile = project_root / "Dockerfile.agent"
    assert agent_dockerfile.exists(), "Dockerfile.agent not found"
    
    with open(agent_dockerfile, 'r') as f:
        agent_content = f.read()
    
    assert 'FROM python:3.11-slim' in agent_content
    assert 'WORKDIR /app' in agent_content
    assert 'EXPOSE 8000' in agent_content
    assert 'bedrock_agentcore.cli' in agent_content
    
    # Test Dockerfile.admin
    admin_dockerfile = project_root / "Dockerfile.admin"
    assert admin_dockerfile.exists(), "Dockerfile.admin not found"
    
    with open(admin_dockerfile, 'r') as f:
        admin_content = f.read()
    
    assert 'FROM python:3.11-slim' in admin_content
    assert 'WORKDIR /app' in admin_content
    assert 'EXPOSE 8001' in admin_content
    assert 'uvicorn' in admin_content
    
    print("✅ Docker configurations validation passed")


def test_nginx_configuration():
    """Test Nginx configuration."""
    print("Testing Nginx configuration...")
    
    nginx_conf = project_root / "infrastructure" / "nginx" / "nginx.conf"
    assert nginx_conf.exists(), "nginx.conf not found"
    
    with open(nginx_conf, 'r') as f:
        nginx_content = f.read()
    
    # Check basic structure
    assert 'events {' in nginx_content
    assert 'http {' in nginx_content
    assert 'upstream patient_agent' in nginx_content
    assert 'upstream admin_api' in nginx_content
    
    # Check SSL configuration
    assert 'ssl_certificate' in nginx_content
    assert 'ssl_protocols TLSv1.2 TLSv1.3' in nginx_content
    
    # Check security headers
    assert 'X-Frame-Options DENY' in nginx_content
    assert 'X-Content-Type-Options nosniff' in nginx_content
    assert 'Strict-Transport-Security' in nginx_content
    
    # Check rate limiting
    assert 'limit_req_zone' in nginx_content
    
    print("✅ Nginx configuration validation passed")


def test_deployment_script():
    """Test deployment script functionality."""
    print("Testing deployment script...")
    
    deploy_script = project_root / "scripts" / "deploy_production.py"
    assert deploy_script.exists(), "deploy_production.py not found"
    
    # Test script syntax
    result = subprocess.run([
        sys.executable, '-m', 'py_compile', str(deploy_script)
    ], capture_output=True, text=True)
    
    assert result.returncode == 0, f"Deployment script syntax error: {result.stderr}"
    
    # Test help output
    result = subprocess.run([
        sys.executable, str(deploy_script), '--help'
    ], capture_output=True, text=True, cwd=project_root)
    
    assert result.returncode == 0, f"Deployment script help failed: {result.stderr}"
    assert 'Deploy Smart Allergen Cartoonizer to production' in result.stdout
    
    print("✅ Deployment script validation passed")


def test_environment_configuration():
    """Test environment configuration templates."""
    print("Testing environment configuration...")
    
    # Check if .env.local exists (for local development)
    env_local = project_root / ".env.local"
    if env_local.exists():
        with open(env_local, 'r') as f:
            env_content = f.read()
        
        # Check for required environment variables
        required_vars = [
            'AWS_REGION',
            'ENVIRONMENT',
            'DATABASE_CLUSTER_ARN',
            'DATABASE_SECRET_ARN',
            'S3_BUCKET_NAME',
            'COGNITO_USER_POOL_ID',
            'COGNITO_CLIENT_ID'
        ]
        
        for var in required_vars:
            assert var in env_content, f"Missing environment variable: {var}"
    
    print("✅ Environment configuration validation passed")


def test_documentation_completeness():
    """Test deployment documentation completeness."""
    print("Testing documentation completeness...")
    
    deployment_doc = project_root / "doc" / "DEPLOYMENT.md"
    assert deployment_doc.exists(), "DEPLOYMENT.md not found"
    
    with open(deployment_doc, 'r') as f:
        doc_content = f.read()
    
    # Check for required sections
    required_sections = [
        '# Production Deployment Guide',
        '## Prerequisites',
        '## Architecture Overview',
        '## Deployment Steps',
        '## Monitoring and Logging',
        '## Security Considerations',
        '## Troubleshooting'
    ]
    
    for section in required_sections:
        assert section in doc_content, f"Missing documentation section: {section}"
    
    print("✅ Documentation completeness validation passed")


def test_infrastructure_directory_structure():
    """Test infrastructure directory structure."""
    print("Testing infrastructure directory structure...")
    
    infra_dir = project_root / "infrastructure"
    assert infra_dir.exists(), "Infrastructure directory not found"
    
    # Check required subdirectories
    required_dirs = [
        "cloudformation",
        "ecs",
        "nginx"
    ]
    
    for dir_name in required_dirs:
        dir_path = infra_dir / dir_name
        assert dir_path.exists(), f"Missing infrastructure directory: {dir_name}"
    
    # Check required files
    required_files = [
        "cloudformation/iam-roles.yaml",
        "ecs/task-definition.json",
        "nginx/nginx.conf"
    ]
    
    for file_path in required_files:
        full_path = infra_dir / file_path
        assert full_path.exists(), f"Missing infrastructure file: {file_path}"
    
    print("✅ Infrastructure directory structure validation passed")


def main():
    """Run all deployment validation tests."""
    print("Smart Allergen Cartoonizer - Deployment Configuration Validation")
    print("=" * 70)
    
    tests = [
        test_cloudformation_template_validation,
        test_ecs_task_definition_validation,
        test_docker_configurations,
        test_nginx_configuration,
        test_deployment_script,
        test_environment_configuration,
        test_documentation_completeness,
        test_infrastructure_directory_structure
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"❌ {test.__name__} failed: {e}")
            failed += 1
    
    print("\n" + "=" * 70)
    print(f"Deployment Validation Results: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("🎉 All deployment configurations are valid!")
        return 0
    else:
        print("❌ Some deployment configurations need attention")
        return 1


if __name__ == "__main__":
    sys.exit(main())
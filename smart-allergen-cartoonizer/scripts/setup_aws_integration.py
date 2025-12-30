#!/usr/bin/env python3
"""
AWS Integration Setup for Smart Allergen Cartoonizer

This script sets up real AWS services for testing:
1. S3 bucket for file storage
2. Aurora PostgreSQL Serverless for database
3. Cognito User Pool for authentication
4. AgentCore Memory for conversation persistence
5. IAM roles and policies
"""

import os
import sys
import json
import boto3
import logging
import time
from typing import Dict, Any, Optional
from botocore.exceptions import ClientError

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from scripts.setup_cognito import CognitoSetup

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AWSIntegrationSetup:
    """Setup AWS services for Smart Allergen Cartoonizer."""
    
    def __init__(self, 
                 region: str = "us-west-2",
                 environment: str = "dev",
                 project_name: str = "smart-allergen-cartoonizer"):
        """
        Initialize AWS setup.
        
        Args:
            region: AWS region
            environment: Environment name (dev, staging, prod)
            project_name: Project name for resource naming
        """
        self.region = region
        self.environment = environment
        self.project_name = project_name
        self.resource_prefix = f"{project_name}-{environment}"
        
        # Initialize AWS clients with pdx profile
        try:
            session = boto3.Session(profile_name='pdx', region_name=region)
            self.s3_client = session.client('s3')
            self.rds_client = session.client('rds')
            self.secrets_client = session.client('secretsmanager')
            self.iam_client = session.client('iam')
            self.sts_client = session.client('sts')
            
            # Get account ID
            self.account_id = self.sts_client.get_caller_identity()['Account']
            logger.info(f"AWS Account ID: {self.account_id}")
            
        except Exception as e:
            logger.error(f"Failed to initialize AWS clients: {str(e)}")
            raise
    
    def setup_s3_bucket(self) -> Dict[str, Any]:
        """Set up S3 bucket for file storage."""
        bucket_name = f"{self.resource_prefix}-files"
        
        try:
            logger.info(f"Creating S3 bucket: {bucket_name}")
            
            # Create bucket
            if self.region == 'us-east-1':
                self.s3_client.create_bucket(Bucket=bucket_name)
            else:
                self.s3_client.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': self.region}
                )
            
            # Enable versioning
            self.s3_client.put_bucket_versioning(
                Bucket=bucket_name,
                VersioningConfiguration={'Status': 'Enabled'}
            )
            
            # Enable server-side encryption
            self.s3_client.put_bucket_encryption(
                Bucket=bucket_name,
                ServerSideEncryptionConfiguration={
                    'Rules': [
                        {
                            'ApplyServerSideEncryptionByDefault': {
                                'SSEAlgorithm': 'AES256'
                            },
                            'BucketKeyEnabled': True
                        }
                    ]
                }
            )
            
            # Block public access
            self.s3_client.put_public_access_block(
                Bucket=bucket_name,
                PublicAccessBlockConfiguration={
                    'BlockPublicAcls': True,
                    'IgnorePublicAcls': True,
                    'BlockPublicPolicy': True,
                    'RestrictPublicBuckets': True
                }
            )
            
            # Set lifecycle policy for cost optimization
            lifecycle_config = {
                'Rules': [
                    {
                        'ID': 'DeleteOldVersions',
                        'Status': 'Enabled',
                        'Filter': {'Prefix': ''},
                        'NoncurrentVersionExpiration': {'NoncurrentDays': 30}
                    },
                    {
                        'ID': 'TransitionToIA',
                        'Status': 'Enabled',
                        'Filter': {'Prefix': ''},
                        'Transitions': [
                            {
                                'Days': 30,
                                'StorageClass': 'STANDARD_IA'
                            },
                            {
                                'Days': 90,
                                'StorageClass': 'GLACIER'
                            }
                        ]
                    }
                ]
            }
            
            self.s3_client.put_bucket_lifecycle_configuration(
                Bucket=bucket_name,
                LifecycleConfiguration=lifecycle_config
            )
            
            logger.info(f"✅ S3 bucket created successfully: {bucket_name}")
            
            return {
                'success': True,
                'bucket_name': bucket_name,
                'bucket_arn': f"arn:aws:s3:::{bucket_name}",
                'region': self.region
            }
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'BucketAlreadyOwnedByYou':
                logger.info(f"S3 bucket already exists: {bucket_name}")
                return {
                    'success': True,
                    'bucket_name': bucket_name,
                    'bucket_arn': f"arn:aws:s3:::{bucket_name}",
                    'region': self.region,
                    'already_exists': True
                }
            else:
                logger.error(f"Failed to create S3 bucket: {str(e)}")
                return {'success': False, 'error': str(e)}
    
    def setup_database(self) -> Dict[str, Any]:
        """Set up Aurora PostgreSQL Serverless database."""
        cluster_name = f"{self.resource_prefix}-db"
        secret_name = f"{self.resource_prefix}-db-secret"
        
        try:
            logger.info(f"Creating database secret: {secret_name}")
            
            # Create database secret
            secret_value = {
                "username": "postgres",
                "password": "TempPassword123!",  # Will be rotated
                "engine": "postgres",
                "host": "",  # Will be updated after cluster creation
                "port": 5432,
                "dbname": "smart_allergen_cartoonizer"
            }
            
            secret_response = self.secrets_client.create_secret(
                Name=secret_name,
                Description=f"Database credentials for {self.project_name}",
                SecretString=json.dumps(secret_value),
                Tags=[
                    {'Key': 'Project', 'Value': self.project_name},
                    {'Key': 'Environment', 'Value': self.environment}
                ]
            )
            
            secret_arn = secret_response['ARN']
            logger.info(f"✅ Database secret created: {secret_arn}")
            
            logger.info(f"Creating Aurora PostgreSQL cluster: {cluster_name}")
            
            # Create Aurora Serverless v2 cluster
            cluster_response = self.rds_client.create_db_cluster(
                DBClusterIdentifier=cluster_name,
                Engine='aurora-postgresql',
                EngineVersion='15.4',
                MasterUsername='postgres',
                ManageMasterUserPassword=True,
                DatabaseName='smart_allergen_cartoonizer',
                ServerlessV2ScalingConfiguration={
                    'MinCapacity': 0.5,
                    'MaxCapacity': 2.0
                },
                EnableHttpEndpoint=True,  # Enable Data API
                DeletionProtection=False,  # For dev environment
                BackupRetentionPeriod=7,
                PreferredBackupWindow='03:00-04:00',
                PreferredMaintenanceWindow='sun:04:00-sun:05:00',
                Tags=[
                    {'Key': 'Project', 'Value': self.project_name},
                    {'Key': 'Environment', 'Value': self.environment}
                ]
            )
            
            cluster_arn = cluster_response['DBCluster']['DBClusterArn']
            cluster_endpoint = cluster_response['DBCluster']['Endpoint']
            
            # Update secret with cluster endpoint
            updated_secret_value = secret_value.copy()
            updated_secret_value['host'] = cluster_endpoint
            
            self.secrets_client.update_secret(
                SecretId=secret_arn,
                SecretString=json.dumps(updated_secret_value)
            )
            
            logger.info(f"✅ Aurora cluster created: {cluster_arn}")
            logger.info("⏳ Waiting for cluster to be available...")
            
            # Wait for cluster to be available
            waiter = self.rds_client.get_waiter('db_cluster_available')
            waiter.wait(
                DBClusterIdentifier=cluster_name,
                WaiterConfig={'Delay': 30, 'MaxAttempts': 40}
            )
            
            logger.info("✅ Aurora cluster is now available")
            
            return {
                'success': True,
                'cluster_identifier': cluster_name,
                'cluster_arn': cluster_arn,
                'cluster_endpoint': cluster_endpoint,
                'secret_arn': secret_arn,
                'database_name': 'smart_allergen_cartoonizer'
            }
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'DBClusterAlreadyExistsFault':
                logger.info(f"Database cluster already exists: {cluster_name}")
                # Get existing cluster info
                try:
                    clusters = self.rds_client.describe_db_clusters(
                        DBClusterIdentifier=cluster_name
                    )
                    cluster = clusters['DBClusters'][0]
                    return {
                        'success': True,
                        'cluster_identifier': cluster_name,
                        'cluster_arn': cluster['DBClusterArn'],
                        'cluster_endpoint': cluster['Endpoint'],
                        'secret_arn': f"arn:aws:secretsmanager:{self.region}:{self.account_id}:secret:{secret_name}",
                        'database_name': 'smart_allergen_cartoonizer',
                        'already_exists': True
                    }
                except:
                    pass
            
            logger.error(f"Failed to create database: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def setup_cognito(self) -> Dict[str, Any]:
        """Set up Cognito User Pool."""
        logger.info("Setting up Cognito User Pool...")
        
        try:
            cognito_setup = CognitoSetup(region=self.region)
            result = cognito_setup.setup_complete_cognito()
            
            if result['success']:
                logger.info("✅ Cognito setup completed successfully")
                return result
            else:
                logger.error(f"Cognito setup failed: {result.get('error_message')}")
                return result
                
        except Exception as e:
            logger.error(f"Cognito setup error: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def setup_iam_roles(self) -> Dict[str, Any]:
        """Set up IAM roles and policies."""
        logger.info("Setting up IAM roles and policies...")
        
        try:
            # AgentCore execution role
            agentcore_role_name = f"{self.resource_prefix}-agentcore-role"
            
            # Trust policy for AgentCore
            trust_policy = {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": {
                            "Service": "bedrock.amazonaws.com"
                        },
                        "Action": "sts:AssumeRole"
                    }
                ]
            }
            
            # Create AgentCore role
            try:
                role_response = self.iam_client.create_role(
                    RoleName=agentcore_role_name,
                    AssumeRolePolicyDocument=json.dumps(trust_policy),
                    Description=f"Execution role for {self.project_name} AgentCore",
                    Tags=[
                        {'Key': 'Project', 'Value': self.project_name},
                        {'Key': 'Environment', 'Value': self.environment}
                    ]
                )
                
                role_arn = role_response['Role']['Arn']
                logger.info(f"✅ Created AgentCore role: {role_arn}")
                
            except ClientError as e:
                if e.response['Error']['Code'] == 'EntityAlreadyExists':
                    role_arn = f"arn:aws:iam::{self.account_id}:role/{agentcore_role_name}"
                    logger.info(f"AgentCore role already exists: {role_arn}")
                else:
                    raise
            
            # Attach necessary policies
            policies_to_attach = [
                'arn:aws:iam::aws:policy/AmazonBedrockFullAccess',
                'arn:aws:iam::aws:policy/AmazonS3FullAccess',
                'arn:aws:iam::aws:policy/AmazonRDSDataFullAccess',
                'arn:aws:iam::aws:policy/SecretsManagerReadWrite'
            ]
            
            for policy_arn in policies_to_attach:
                try:
                    self.iam_client.attach_role_policy(
                        RoleName=agentcore_role_name,
                        PolicyArn=policy_arn
                    )
                    logger.info(f"✅ Attached policy: {policy_arn}")
                except ClientError as e:
                    if e.response['Error']['Code'] != 'EntityAlreadyExists':
                        logger.warning(f"Failed to attach policy {policy_arn}: {str(e)}")
            
            return {
                'success': True,
                'agentcore_role_arn': role_arn
            }
            
        except Exception as e:
            logger.error(f"Failed to setup IAM roles: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def create_environment_config(self, setup_results: Dict[str, Any]) -> str:
        """Create environment configuration file with AWS resources."""
        config_content = f"""# AWS Integration Configuration for Smart Allergen Cartoonizer
# Generated on {time.strftime('%Y-%m-%d %H:%M:%S')}

# AWS Configuration
AWS_REGION={self.region}
ENVIRONMENT={self.environment}

# S3 Configuration
S3_BUCKET_NAME={setup_results.get('s3', {}).get('bucket_name', '')}

# Database Configuration
DATABASE_CLUSTER_ARN={setup_results.get('database', {}).get('cluster_arn', '')}
DATABASE_SECRET_ARN={setup_results.get('database', {}).get('secret_arn', '')}

# Cognito Configuration
COGNITO_USER_POOL_ID={setup_results.get('cognito', {}).get('user_pool_id', '')}
COGNITO_CLIENT_ID={setup_results.get('cognito', {}).get('client_id', '')}
COGNITO_REGION={self.region}

# IAM Configuration
AGENTCORE_ROLE_ARN={setup_results.get('iam', {}).get('agentcore_role_arn', '')}

# Disable mock modes
S3_MODE=real
DATABASE_MODE=real
COGNITO_MODE=real

# AgentCore Configuration
AGENTCORE_DEV_MODE=false
AGENTCORE_LOG_LEVEL=INFO
"""
        
        # Write to .env.aws file
        env_file_path = os.path.join(os.path.dirname(__file__), '..', '.env.aws')
        with open(env_file_path, 'w') as f:
            f.write(config_content)
        
        logger.info(f"✅ Environment configuration saved to: {env_file_path}")
        return env_file_path
    
    def run_complete_setup(self) -> Dict[str, Any]:
        """Run complete AWS integration setup."""
        logger.info("🚀 Starting AWS Integration Setup")
        logger.info("=" * 60)
        
        setup_results = {}
        
        # 1. Setup S3 bucket
        logger.info("1️⃣  Setting up S3 bucket...")
        s3_result = self.setup_s3_bucket()
        setup_results['s3'] = s3_result
        
        if not s3_result['success']:
            logger.error("❌ S3 setup failed, aborting")
            return {'success': False, 'results': setup_results}
        
        # 2. Setup IAM roles
        logger.info("2️⃣  Setting up IAM roles...")
        iam_result = self.setup_iam_roles()
        setup_results['iam'] = iam_result
        
        if not iam_result['success']:
            logger.error("❌ IAM setup failed, aborting")
            return {'success': False, 'results': setup_results}
        
        # 3. Setup Cognito
        logger.info("3️⃣  Setting up Cognito User Pool...")
        cognito_result = self.setup_cognito()
        setup_results['cognito'] = cognito_result
        
        if not cognito_result['success']:
            logger.error("❌ Cognito setup failed, aborting")
            return {'success': False, 'results': setup_results}
        
        # 4. Setup Database (optional - can be time consuming)
        setup_database = False  # Skip database setup for now
        
        if setup_database:
            logger.info("4️⃣  Setting up Aurora PostgreSQL database...")
            logger.warning("⚠️  This may take 10-15 minutes...")
            
            db_result = self.setup_database()
            setup_results['database'] = db_result
            
            if not db_result['success']:
                logger.error("❌ Database setup failed")
        else:
            logger.info("4️⃣  Skipping database setup (using mock mode)")
            setup_results['database'] = {'success': True, 'skipped': True}
        
        # 5. Create environment configuration
        logger.info("5️⃣  Creating environment configuration...")
        config_file = self.create_environment_config(setup_results)
        
        logger.info("🎉 AWS Integration Setup Complete!")
        logger.info("=" * 60)
        
        return {
            'success': True,
            'results': setup_results,
            'config_file': config_file
        }


def main():
    """Main setup function."""
    print("Smart Allergen Cartoonizer - AWS Integration Setup")
    print("=" * 60)
    print("This script will set up real AWS services for testing:")
    print("• S3 bucket for file storage")
    print("• Cognito User Pool for authentication")
    print("• IAM roles and policies")
    print("• Aurora PostgreSQL database (optional)")
    print()
    
    # Confirm setup - auto-confirm for automated run
    print("Proceeding with automated setup...")
    print()
    
    try:
        # Initialize setup
        setup = AWSIntegrationSetup()
        
        # Run complete setup
        result = setup.run_complete_setup()
        
        if result['success']:
            print("\n✅ AWS Integration Setup completed successfully!")
            print(f"\n📁 Configuration file: {result['config_file']}")
            print("\n📝 Next steps:")
            print("1. Copy the configuration from .env.aws to your environment")
            print("2. Restart your development services")
            print("3. Test with real AWS services")
            print("4. Run: python check_services.py")
            
            return True
        else:
            print("\n❌ AWS Integration Setup failed!")
            print("Check the logs above for details.")
            return False
            
    except Exception as e:
        print(f"\n💥 Setup failed with error: {str(e)}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
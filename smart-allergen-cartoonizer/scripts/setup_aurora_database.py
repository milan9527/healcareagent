#!/usr/bin/env python3
"""
Aurora PostgreSQL Database Setup for Smart Allergen Cartoonizer

This script creates an Aurora PostgreSQL Serverless v2 cluster with Data API enabled.
"""

import os
import sys
import json
import boto3
import time
import logging
from typing import Dict, Any, Optional
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AuroraSetup:
    """Setup Aurora PostgreSQL Serverless cluster."""
    
    def __init__(self, region: str = "us-west-2"):
        """Initialize Aurora setup."""
        self.region = region
        self.environment = "dev"
        self.project_name = "smart-allergen-cartoonizer"
        
        # Initialize AWS clients
        session = boto3.Session(profile_name='pdx', region_name=region)
        self.rds_client = session.client('rds')
        self.secrets_client = session.client('secretsmanager')
        
        # Resource names
        self.cluster_identifier = f"{self.project_name}-{self.environment}-cluster"
        self.secret_name = f"{self.project_name}-{self.environment}-db-secret"
        self.database_name = "smart_allergen_cartoonizer"
    
    def create_database_secret(self) -> str:
        """Create database credentials in Secrets Manager."""
        logger.info("Creating database secret...")
        
        try:
            # Check if secret already exists
            try:
                response = self.secrets_client.describe_secret(SecretId=self.secret_name)
                logger.info(f"Secret already exists: {response['ARN']}")
                return response['ARN']
            except self.secrets_client.exceptions.ResourceNotFoundException:
                pass
            
            # Create new secret
            secret_value = {
                "username": "postgres",
                "password": "SmartAllergen2025!",  # In production, use a generated password
                "engine": "postgres",
                "host": "",  # Will be updated after cluster creation
                "port": 5432,
                "dbname": self.database_name
            }
            
            response = self.secrets_client.create_secret(
                Name=self.secret_name,
                Description=f"Database credentials for {self.project_name}",
                SecretString=json.dumps(secret_value),
                Tags=[
                    {'Key': 'Project', 'Value': self.project_name},
                    {'Key': 'Environment', 'Value': self.environment}
                ]
            )
            
            logger.info(f"✅ Database secret created: {response['ARN']}")
            return response['ARN']
            
        except Exception as e:
            logger.error(f"Failed to create database secret: {str(e)}")
            raise
    
    def create_aurora_cluster(self, secret_arn: str) -> str:
        """Create Aurora PostgreSQL Serverless cluster."""
        logger.info("Creating Aurora PostgreSQL cluster...")
        
        try:
            # Check if cluster already exists
            try:
                response = self.rds_client.describe_db_clusters(
                    DBClusterIdentifier=self.cluster_identifier
                )
                cluster = response['DBClusters'][0]
                logger.info(f"Cluster already exists: {cluster['DBClusterArn']}")
                return cluster['DBClusterArn']
            except self.rds_client.exceptions.DBClusterNotFoundFault:
                pass
            
            # Create Aurora Serverless v2 cluster
            response = self.rds_client.create_db_cluster(
                DBClusterIdentifier=self.cluster_identifier,
                Engine='aurora-postgresql',
                EngineVersion='15.15',  # Use available PostgreSQL version
                MasterUsername='postgres',
                MasterUserPassword='SmartAllergen2025!',  # Use direct password for simplicity
                DatabaseName=self.database_name,
                ServerlessV2ScalingConfiguration={
                    'MinCapacity': 0.5,  # Minimum ACUs
                    'MaxCapacity': 2.0   # Maximum ACUs
                },
                EnableHttpEndpoint=True,  # Enable Data API
                DeletionProtection=False,  # Allow deletion for dev environment
                BackupRetentionPeriod=7,
                Tags=[
                    {'Key': 'Project', 'Value': self.project_name},
                    {'Key': 'Environment', 'Value': self.environment}
                ]
            )
            
            cluster_arn = response['DBCluster']['DBClusterArn']
            logger.info(f"✅ Aurora cluster creation initiated: {cluster_arn}")
            
            # Wait for cluster to be available
            logger.info("Waiting for cluster to become available...")
            waiter = self.rds_client.get_waiter('db_cluster_available')
            waiter.wait(
                DBClusterIdentifier=self.cluster_identifier,
                WaiterConfig={'Delay': 30, 'MaxAttempts': 40}  # Wait up to 20 minutes
            )
            
            logger.info("✅ Aurora cluster is now available")
            
            # Create DB instance for the cluster
            logger.info("Creating DB instance for the cluster...")
            instance_response = self.rds_client.create_db_instance(
                DBInstanceIdentifier=f"{self.cluster_identifier}-instance-1",
                DBInstanceClass='db.serverless',
                Engine='aurora-postgresql',
                DBClusterIdentifier=self.cluster_identifier,
                PubliclyAccessible=False,
                Tags=[
                    {'Key': 'Project', 'Value': self.project_name},
                    {'Key': 'Environment', 'Value': self.environment}
                ]
            )
            
            # Wait for instance to be available
            logger.info("Waiting for DB instance to become available...")
            instance_waiter = self.rds_client.get_waiter('db_instance_available')
            instance_waiter.wait(
                DBInstanceIdentifier=f"{self.cluster_identifier}-instance-1",
                WaiterConfig={'Delay': 30, 'MaxAttempts': 20}
            )
            
            logger.info("✅ DB instance is now available")
            return cluster_arn
            
        except Exception as e:
            logger.error(f"Failed to create Aurora cluster: {str(e)}")
            raise
    
    def update_secret_with_cluster_info(self, secret_arn: str, cluster_arn: str) -> None:
        """Update secret with cluster endpoint information."""
        logger.info("Updating secret with cluster information...")
        
        try:
            # Get cluster information
            response = self.rds_client.describe_db_clusters(
                DBClusterIdentifier=self.cluster_identifier
            )
            cluster = response['DBClusters'][0]
            endpoint = cluster['Endpoint']
            
            # Update secret with cluster info
            secret_value = {
                "username": "postgres",
                "password": "SmartAllergen2025!",
                "engine": "postgres",
                "host": endpoint,
                "port": 5432,
                "dbname": self.database_name,
                "dbClusterIdentifier": self.cluster_identifier
            }
            
            self.secrets_client.update_secret(
                SecretId=secret_arn,
                SecretString=json.dumps(secret_value)
            )
            
            logger.info(f"✅ Updated secret with cluster endpoint: {endpoint}")
            
        except Exception as e:
            logger.error(f"Failed to update secret with cluster info: {str(e)}")
            # Don't raise - this is not critical for basic functionality
    
    def update_env_file(self, cluster_arn: str, secret_arn: str) -> None:
        """Update .env.aws file with database ARNs."""
        logger.info("Updating .env.aws file...")
        
        try:
            env_file = Path(__file__).parent.parent / ".env.aws"
            
            # Read current content
            if env_file.exists():
                with open(env_file, 'r') as f:
                    content = f.read()
            else:
                content = ""
            
            # Update database ARNs
            lines = content.split('\n')
            updated_lines = []
            
            cluster_updated = False
            secret_updated = False
            
            for line in lines:
                if line.startswith('DATABASE_CLUSTER_ARN='):
                    updated_lines.append(f'DATABASE_CLUSTER_ARN={cluster_arn}')
                    cluster_updated = True
                elif line.startswith('DATABASE_SECRET_ARN='):
                    updated_lines.append(f'DATABASE_SECRET_ARN={secret_arn}')
                    secret_updated = True
                else:
                    updated_lines.append(line)
            
            # Add missing entries
            if not cluster_updated:
                updated_lines.append(f'DATABASE_CLUSTER_ARN={cluster_arn}')
            if not secret_updated:
                updated_lines.append(f'DATABASE_SECRET_ARN={secret_arn}')
            
            # Write updated content
            with open(env_file, 'w') as f:
                f.write('\n'.join(updated_lines))
            
            logger.info(f"✅ Updated {env_file}")
            
        except Exception as e:
            logger.error(f"Failed to update .env.aws file: {str(e)}")
            raise
    
    def setup_database(self) -> Dict[str, str]:
        """Set up complete Aurora database infrastructure."""
        logger.info("🗄️  Setting up Aurora PostgreSQL database...")
        logger.info("=" * 60)
        
        try:
            # Step 1: Create database secret
            secret_arn = self.create_database_secret()
            
            # Step 2: Create Aurora cluster
            cluster_arn = self.create_aurora_cluster(secret_arn)
            
            # Step 3: Update secret with cluster information
            self.update_secret_with_cluster_info(secret_arn, cluster_arn)
            
            # Step 4: Update environment file
            self.update_env_file(cluster_arn, secret_arn)
            
            logger.info("🎉 Database setup completed successfully!")
            logger.info("=" * 60)
            logger.info(f"Cluster ARN: {cluster_arn}")
            logger.info(f"Secret ARN: {secret_arn}")
            logger.info(f"Database Name: {self.database_name}")
            logger.info("")
            logger.info("📝 Next steps:")
            logger.info("1. Run the database schema setup script")
            logger.info("2. Test the database connection")
            logger.info("3. Run the AWS integration tests")
            
            return {
                'cluster_arn': cluster_arn,
                'secret_arn': secret_arn,
                'database_name': self.database_name
            }
            
        except Exception as e:
            logger.error(f"Database setup failed: {str(e)}")
            raise
            self.update_secret_with_cluster_info(secret_arn, cluster_arn)
            
            # Step 4: Update environment file
            self.update_env_file(cluster_arn, secret_arn)
            
            logger.info("🎉 Database setup completed successfully!")
            logger.info("=" * 60)
            logger.info(f"Cluster ARN: {cluster_arn}")
            logger.info(f"Secret ARN: {secret_arn}")
            logger.info(f"Database Name: {self.database_name}")
            logger.info("")
            logger.info("📝 Next steps:")
            logger.info("1. Run the database schema setup script")
            logger.info("2. Test the database connection")
            logger.info("3. Run the AWS integration tests")
            
            return {
                'cluster_arn': cluster_arn,
                'secret_arn': secret_arn,
                'database_name': self.database_name
            }
            
        except Exception as e:
            logger.error(f"Database setup failed: {str(e)}")
            raise


def main():
    """Main setup function."""
    print("Smart Allergen Cartoonizer - Aurora Database Setup")
    print("=" * 60)
    print("This will create:")
    print("• Aurora PostgreSQL Serverless v2 cluster")
    print("• Database credentials in Secrets Manager")
    print("• Enable Data API for serverless access")
    print("")
    
    try:
        # Initialize setup
        setup = AuroraSetup()
        
        # Run setup
        result = setup.setup_database()
        
        print(f"\n✅ Database setup completed successfully!")
        print(f"\n📊 Resources created:")
        print(f"• Cluster: {result['cluster_arn']}")
        print(f"• Secret: {result['secret_arn']}")
        print(f"• Database: {result['database_name']}")
        
        return True
        
    except Exception as e:
        print(f"\n💥 Database setup failed: {str(e)}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
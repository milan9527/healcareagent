#!/usr/bin/env python3
"""
Verify Cognito Configuration for Smart Allergen Cartoonizer
"""

import os
import sys
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

def verify_cognito_config():
    """Verify that the Cognito configuration is valid."""
    
    # Load configuration from .env.aws
    env_aws_path = os.path.join(os.path.dirname(__file__), '.env.aws')
    config = {}
    
    if os.path.exists(env_aws_path):
        with open(env_aws_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    config[key] = value
    
    user_pool_id = config.get('COGNITO_USER_POOL_ID')
    client_id = config.get('COGNITO_CLIENT_ID')
    region = config.get('COGNITO_REGION', 'us-west-2')
    
    print("🔍 Verifying Cognito Configuration")
    print("=" * 50)
    print(f"User Pool ID: {user_pool_id}")
    print(f"Client ID: {client_id}")
    print(f"Region: {region}")
    print()
    
    if not user_pool_id or not client_id:
        print("❌ Missing Cognito configuration in .env.aws")
        return False
    
    try:
        # Try to connect to AWS
        session = boto3.Session(region_name=region)
        cognito_client = session.client('cognito-idp')
        
        # Verify User Pool exists
        try:
            pool_response = cognito_client.describe_user_pool(UserPoolId=user_pool_id)
            pool_name = pool_response['UserPool']['Name']
            print(f"✅ User Pool exists: {pool_name}")
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                print(f"❌ User Pool not found: {user_pool_id}")
                return False
            else:
                print(f"❌ Error checking User Pool: {e}")
                return False
        
        # Verify User Pool Client exists
        try:
            client_response = cognito_client.describe_user_pool_client(
                UserPoolId=user_pool_id,
                ClientId=client_id
            )
            client_name = client_response['UserPoolClient']['ClientName']
            print(f"✅ User Pool Client exists: {client_name}")
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                print(f"❌ User Pool Client not found: {client_id}")
                print("💡 This is likely the cause of the 'User pool client does not exist' error")
                return False
            else:
                print(f"❌ Error checking User Pool Client: {e}")
                return False
        
        print("\n🎉 Cognito configuration is valid!")
        return True
        
    except NoCredentialsError:
        print("❌ No AWS credentials found")
        print("💡 Make sure you have AWS credentials configured")
        return False
    except Exception as e:
        print(f"❌ Error connecting to AWS: {e}")
        return False

def suggest_fixes():
    """Suggest fixes for common issues."""
    print("\n🔧 Troubleshooting Steps:")
    print("1. Check AWS credentials: aws sts get-caller-identity")
    print("2. Verify region matches your Cognito resources")
    print("3. Run setup script: python scripts/setup_cognito.py")
    print("4. Enable mock mode: Set NEXT_PUBLIC_MOCK_MODE=true in frontend/.env.local")

if __name__ == "__main__":
    success = verify_cognito_config()
    if not success:
        suggest_fixes()
    sys.exit(0 if success else 1)
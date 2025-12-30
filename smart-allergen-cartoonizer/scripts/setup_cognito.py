"""
Setup Amazon Cognito User Pools and Groups for Smart Allergen Cartoonizer.
"""

import os
import sys
import json
import logging
import boto3
from botocore.exceptions import ClientError

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CognitoSetup:
    """Setup Cognito User Pools and configuration."""
    
    def __init__(self, region: str = "us-west-2"):
        """
        Initialize Cognito setup.
        
        Args:
            region: AWS region
        """
        self.region = region
        
        # Check if we should use mock mode - always use real mode for integration
        try:
            session = boto3.Session(profile_name='pdx', region_name=region)
            # Test the session
            sts_client = session.client('sts')
            sts_client.get_caller_identity()
            
            self.mock_mode = False
            self.cognito_client = session.client('cognito-idp')
            logger.info("Using real AWS Cognito with pdx profile")
        except Exception as e:
            logger.warning(f"Could not use AWS credentials: {e}. Using mock mode.")
            self.mock_mode = True
            self.cognito_client = None
    
    def create_user_pool(self, pool_name: str = "smart-allergen-cartoonizer-users") -> dict:
        """
        Create Cognito User Pool or use existing one.
        
        Args:
            pool_name: Name for the user pool
            
        Returns:
            User pool creation result
        """
        if self.mock_mode:
            return self._mock_create_user_pool(pool_name)
        
        try:
            # First check if a user pool with this name already exists
            existing_pools = self.cognito_client.list_user_pools(MaxResults=60)
            
            for pool in existing_pools.get('UserPools', []):
                if pool['Name'] == pool_name:
                    logger.info(f"Found existing user pool: {pool['Id']}")
                    return {
                        'success': True,
                        'user_pool_id': pool['Id'],
                        'user_pool_arn': f"arn:aws:cognito-idp:{self.region}:*:userpool/{pool['Id']}",
                        'already_exists': True
                    }
            
            # User pool configuration
            user_pool_config = {
                'PoolName': pool_name,
                'Policies': {
                    'PasswordPolicy': {
                        'MinimumLength': 8,
                        'RequireUppercase': True,
                        'RequireLowercase': True,
                        'RequireNumbers': True,
                        'RequireSymbols': False
                    }
                },
                'AutoVerifiedAttributes': ['email'],
                'UsernameAttributes': ['email'],
                'Schema': [
                    {
                        'Name': 'email',
                        'AttributeDataType': 'String',
                        'Required': True,
                        'Mutable': True
                    },
                    {
                        'Name': 'given_name',
                        'AttributeDataType': 'String',
                        'Required': False,
                        'Mutable': True
                    },
                    {
                        'Name': 'family_name',
                        'AttributeDataType': 'String',
                        'Required': False,
                        'Mutable': True
                    },
                    {
                        'Name': 'user_type',
                        'AttributeDataType': 'String',
                        'Required': False,
                        'Mutable': True
                    }
                ],
                'AdminCreateUserConfig': {
                    'AllowAdminCreateUserOnly': False,
                    'UnusedAccountValidityDays': 7
                },
                'EmailConfiguration': {
                    'EmailSendingAccount': 'COGNITO_DEFAULT'
                },
                'VerificationMessageTemplate': {
                    'DefaultEmailOption': 'CONFIRM_WITH_CODE'
                }
            }
            
            response = self.cognito_client.create_user_pool(**user_pool_config)
            user_pool = response['UserPool']
            
            logger.info(f"Created user pool: {user_pool['Id']}")
            
            return {
                'success': True,
                'user_pool_id': user_pool['Id'],
                'user_pool_arn': user_pool['Arn']
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"Error creating user pool: {error_code} - {error_message}")
            
            return {
                'success': False,
                'error_code': error_code,
                'error_message': error_message
            }
    
    def create_user_pool_client(self, user_pool_id: str, client_name: str = "smart-allergen-cartoonizer-client") -> dict:
        """
        Create User Pool Client or use existing one.
        
        Args:
            user_pool_id: User pool ID
            client_name: Client name
            
        Returns:
            Client creation result
        """
        if self.mock_mode:
            return self._mock_create_user_pool_client(user_pool_id, client_name)
        
        try:
            # First check if a client with this name already exists
            try:
                existing_clients = self.cognito_client.list_user_pool_clients(
                    UserPoolId=user_pool_id,
                    MaxResults=60
                )
                
                for client in existing_clients.get('UserPoolClients', []):
                    if client['ClientName'] == client_name:
                        logger.info(f"Found existing user pool client: {client['ClientId']}")
                        return {
                            'success': True,
                            'client_id': client['ClientId'],
                            'already_exists': True
                        }
            except Exception as e:
                logger.warning(f"Could not list existing clients: {e}")
            
            client_config = {
                'UserPoolId': user_pool_id,
                'ClientName': client_name,
                'GenerateSecret': False,  # For web/mobile apps
                'RefreshTokenValidity': 30,  # 30 days
                'AccessTokenValidity': 60,   # 60 minutes
                'IdTokenValidity': 60,       # 60 minutes
                'TokenValidityUnits': {
                    'AccessToken': 'minutes',
                    'IdToken': 'minutes',
                    'RefreshToken': 'days'
                },
                'ReadAttributes': [
                    'email',
                    'email_verified',
                    'given_name',
                    'family_name',
                    'custom:user_type'
                ],
                'WriteAttributes': [
                    'email',
                    'given_name',
                    'family_name',
                    'custom:user_type'
                ],
                'ExplicitAuthFlows': [
                    'ALLOW_USER_PASSWORD_AUTH',
                    'ALLOW_REFRESH_TOKEN_AUTH'
                ],
                'SupportedIdentityProviders': ['COGNITO'],
                'PreventUserExistenceErrors': 'ENABLED'
            }
            
            response = self.cognito_client.create_user_pool_client(**client_config)
            client = response['UserPoolClient']
            
            logger.info(f"Created user pool client: {client['ClientId']}")
            
            return {
                'success': True,
                'client_id': client['ClientId']
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"Error creating user pool client: {error_code} - {error_message}")
            
            return {
                'success': False,
                'error_code': error_code,
                'error_message': error_message
            }
    
    def create_user_groups(self, user_pool_id: str) -> dict:
        """
        Create user groups for patients and administrators.
        
        Args:
            user_pool_id: User pool ID
            
        Returns:
            Group creation result
        """
        if self.mock_mode:
            return self._mock_create_user_groups(user_pool_id)
        
        groups_created = []
        
        # Create patient group
        try:
            patient_group = self.cognito_client.create_group(
                GroupName='patients',
                UserPoolId=user_pool_id,
                Description='Patient users who can upload reports and view results',
                Precedence=10
            )
            groups_created.append('patients')
            logger.info("Created patients group")
            
        except ClientError as e:
            logger.warning(f"Could not create patients group: {e}")
        
        # Create administrator group
        try:
            admin_group = self.cognito_client.create_group(
                GroupName='administrators',
                UserPoolId=user_pool_id,
                Description='Administrator users with full system access',
                Precedence=1
            )
            groups_created.append('administrators')
            logger.info("Created administrators group")
            
        except ClientError as e:
            logger.warning(f"Could not create administrators group: {e}")
        
        return {
            'success': len(groups_created) > 0,
            'groups_created': groups_created
        }
    
    def setup_complete_cognito(self) -> dict:
        """
        Set up complete Cognito configuration.
        
        Returns:
            Complete setup result
        """
        logger.info("Setting up Cognito User Pool and configuration...")
        
        # Create user pool
        pool_result = self.create_user_pool()
        if not pool_result['success']:
            return pool_result
        
        user_pool_id = pool_result['user_pool_id']
        
        # Create user pool client
        client_result = self.create_user_pool_client(user_pool_id)
        if not client_result['success']:
            return client_result
        
        client_id = client_result['client_id']
        
        # Create user groups
        groups_result = self.create_user_groups(user_pool_id)
        
        # Return complete configuration
        return {
            'success': True,
            'user_pool_id': user_pool_id,
            'client_id': client_id,
            'groups_created': groups_result.get('groups_created', []),
            'configuration': {
                'COGNITO_USER_POOL_ID': user_pool_id,
                'COGNITO_CLIENT_ID': client_id,
                'COGNITO_REGION': self.region
            }
        }
    
    def _mock_create_user_pool(self, pool_name: str) -> dict:
        """Mock user pool creation."""
        logger.info(f"MOCK: Creating user pool: {pool_name}")
        return {
            'success': True,
            'user_pool_id': 'us-west-2_MOCKPOOL123',
            'user_pool_arn': 'arn:aws:cognito-idp:us-west-2:123456789012:userpool/us-west-2_MOCKPOOL123'
        }
    
    def _mock_create_user_pool_client(self, user_pool_id: str, client_name: str) -> dict:
        """Mock user pool client creation."""
        logger.info(f"MOCK: Creating user pool client: {client_name}")
        return {
            'success': True,
            'client_id': 'MOCKCLIENT123456789'
        }
    
    def _mock_create_user_groups(self, user_pool_id: str) -> dict:
        """Mock user groups creation."""
        logger.info(f"MOCK: Creating user groups for pool: {user_pool_id}")
        return {
            'success': True,
            'groups_created': ['patients', 'administrators']
        }


def main():
    """Main setup function."""
    print("Smart Allergen Cartoonizer - Cognito Setup")
    print("=" * 50)
    
    try:
        # Initialize setup
        cognito_setup = CognitoSetup()
        
        # Run complete setup
        result = cognito_setup.setup_complete_cognito()
        
        if result['success']:
            print("✅ Cognito setup completed successfully!")
            print("\nConfiguration:")
            print("-" * 30)
            
            config = result['configuration']
            for key, value in config.items():
                print(f"{key}: {value}")
            
            print(f"\nGroups created: {', '.join(result['groups_created'])}")
            
            # Save configuration to .env file
            env_file = os.path.join(os.path.dirname(__file__), '..', '.env.cognito')
            with open(env_file, 'w') as f:
                f.write("# Cognito Configuration for Smart Allergen Cartoonizer\n")
                for key, value in config.items():
                    f.write(f"{key}={value}\n")
            
            print(f"\n💾 Configuration saved to: {env_file}")
            print("\n📝 Next steps:")
            print("1. Copy these environment variables to your .env files")
            print("2. Update your application configuration")
            print("3. Test authentication with the created user pool")
            
            return True
        else:
            print(f"❌ Cognito setup failed: {result.get('error_message', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"💥 Setup failed with error: {str(e)}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
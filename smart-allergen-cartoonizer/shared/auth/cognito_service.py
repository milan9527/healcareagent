"""
Amazon Cognito service for user authentication and management.
"""

import os
import json
import logging
from typing import Dict, Any, Optional, List
import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


class CognitoService:
    """Amazon Cognito User Pool service for authentication."""
    
    def __init__(self, 
                 user_pool_id: Optional[str] = None,
                 client_id: Optional[str] = None,
                 region: str = "us-west-2"):
        """
        Initialize Cognito service.
        
        Args:
            user_pool_id: Cognito User Pool ID (from environment if not provided)
            client_id: Cognito App Client ID (from environment if not provided)
            region: AWS region
        """
        self.user_pool_id = user_pool_id or os.getenv("COGNITO_USER_POOL_ID")
        self.client_id = client_id or os.getenv("COGNITO_CLIENT_ID")
        self.region = region
        
        if not self.user_pool_id or not self.client_id:
            logger.warning("Cognito configuration not found. Using mock mode for local development.")
            self.mock_mode = True
        else:
            self.mock_mode = False
        
        if not self.mock_mode:
            session = boto3.Session(profile_name='pdx', region_name=region)
            self.cognito_client = session.client('cognito-idp')
            self.cognito_identity = session.client('cognito-identity')
        else:
            self.cognito_client = None
            self.cognito_identity = None
    
    def create_user(self, 
                   email: str, 
                   temporary_password: str,
                   user_attributes: Optional[Dict[str, str]] = None,
                   user_type: str = "patient") -> Dict[str, Any]:
        """
        Create a new user in Cognito User Pool.
        
        Args:
            email: User email address
            temporary_password: Temporary password for the user
            user_attributes: Additional user attributes
            user_type: User type (patient or administrator)
            
        Returns:
            User creation result dictionary
        """
        if self.mock_mode:
            return self._mock_create_user(email, temporary_password, user_attributes, user_type)
        
        try:
            # Prepare user attributes
            attributes = [
                {'Name': 'email', 'Value': email},
                {'Name': 'email_verified', 'Value': 'true'},
                {'Name': 'custom:user_type', 'Value': user_type}
            ]
            
            if user_attributes:
                for key, value in user_attributes.items():
                    if key not in ['email', 'email_verified']:
                        attributes.append({'Name': key, 'Value': value})
            
            # Create user
            response = self.cognito_client.admin_create_user(
                UserPoolId=self.user_pool_id,
                Username=email,
                UserAttributes=attributes,
                TemporaryPassword=temporary_password,
                MessageAction='SUPPRESS'  # Don't send welcome email in dev
            )
            
            # Add user to appropriate group
            self._add_user_to_group(email, user_type)
            
            logger.info(f"Created Cognito user: {email}")
            return {
                'success': True,
                'user_id': response['User']['Username'],
                'cognito_user_id': response['User']['Username'],
                'user_status': response['User']['UserStatus']
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"Error creating Cognito user {email}: {error_code} - {error_message}")
            
            return {
                'success': False,
                'error_code': error_code,
                'error_message': error_message
            }
        except Exception as e:
            logger.error(f"Unexpected error creating Cognito user {email}: {str(e)}")
            return {
                'success': False,
                'error_code': 'UnknownError',
                'error_message': str(e)
            }
    
    def authenticate_user(self, email: str, password: str) -> Dict[str, Any]:
        """
        Authenticate user with email and password.
        
        Args:
            email: User email address
            password: User password
            
        Returns:
            Authentication result with tokens
        """
        if self.mock_mode:
            return self._mock_authenticate_user(email, password)
        
        try:
            response = self.cognito_client.admin_initiate_auth(
                UserPoolId=self.user_pool_id,
                ClientId=self.client_id,
                AuthFlow='ADMIN_NO_SRP_AUTH',
                AuthParameters={
                    'USERNAME': email,
                    'PASSWORD': password
                }
            )
            
            # Handle challenge if needed (e.g., NEW_PASSWORD_REQUIRED)
            if 'ChallengeName' in response:
                return {
                    'success': False,
                    'challenge': response['ChallengeName'],
                    'session': response.get('Session'),
                    'challenge_parameters': response.get('ChallengeParameters', {})
                }
            
            # Successful authentication
            auth_result = response['AuthenticationResult']
            
            logger.info(f"User authenticated successfully: {email}")
            return {
                'success': True,
                'access_token': auth_result['AccessToken'],
                'id_token': auth_result['IdToken'],
                'refresh_token': auth_result['RefreshToken'],
                'expires_in': auth_result['ExpiresIn'],
                'token_type': auth_result['TokenType']
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"Authentication failed for {email}: {error_code} - {error_message}")
            
            return {
                'success': False,
                'error_code': error_code,
                'error_message': error_message
            }
        except Exception as e:
            logger.error(f"Unexpected authentication error for {email}: {str(e)}")
            return {
                'success': False,
                'error_code': 'UnknownError',
                'error_message': str(e)
            }
    
    def get_user_info(self, access_token: str) -> Dict[str, Any]:
        """
        Get user information from access token.
        
        Args:
            access_token: Cognito access token
            
        Returns:
            User information dictionary
        """
        if self.mock_mode:
            return self._mock_get_user_info(access_token)
        
        try:
            response = self.cognito_client.get_user(AccessToken=access_token)
            
            # Parse user attributes
            user_attributes = {}
            for attr in response['UserAttributes']:
                user_attributes[attr['Name']] = attr['Value']
            
            return {
                'success': True,
                'username': response['Username'],
                'user_attributes': user_attributes,
                'user_status': response.get('UserStatus', 'CONFIRMED')
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"Error getting user info: {error_code} - {error_message}")
            
            return {
                'success': False,
                'error_code': error_code,
                'error_message': error_message
            }
        except Exception as e:
            logger.error(f"Unexpected error getting user info: {str(e)}")
            return {
                'success': False,
                'error_code': 'UnknownError',
                'error_message': str(e)
            }
    
    def refresh_token(self, refresh_token: str) -> Dict[str, Any]:
        """
        Refresh access token using refresh token.
        
        Args:
            refresh_token: Cognito refresh token
            
        Returns:
            New token information
        """
        if self.mock_mode:
            return self._mock_refresh_token(refresh_token)
        
        try:
            response = self.cognito_client.admin_initiate_auth(
                UserPoolId=self.user_pool_id,
                ClientId=self.client_id,
                AuthFlow='REFRESH_TOKEN_AUTH',
                AuthParameters={
                    'REFRESH_TOKEN': refresh_token
                }
            )
            
            auth_result = response['AuthenticationResult']
            
            return {
                'success': True,
                'access_token': auth_result['AccessToken'],
                'id_token': auth_result['IdToken'],
                'expires_in': auth_result['ExpiresIn'],
                'token_type': auth_result['TokenType']
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"Token refresh failed: {error_code} - {error_message}")
            
            return {
                'success': False,
                'error_code': error_code,
                'error_message': error_message
            }
        except Exception as e:
            logger.error(f"Unexpected token refresh error: {str(e)}")
            return {
                'success': False,
                'error_code': 'UnknownError',
                'error_message': str(e)
            }
    
    def _add_user_to_group(self, username: str, user_type: str) -> None:
        """Add user to appropriate Cognito group."""
        try:
            group_name = f"{user_type}s"  # patients or administrators
            
            self.cognito_client.admin_add_user_to_group(
                UserPoolId=self.user_pool_id,
                Username=username,
                GroupName=group_name
            )
            
            logger.info(f"Added user {username} to group {group_name}")
            
        except ClientError as e:
            logger.warning(f"Could not add user to group: {str(e)}")
    
    def _mock_create_user(self, email: str, temporary_password: str, 
                         user_attributes: Optional[Dict[str, str]], user_type: str) -> Dict[str, Any]:
        """Mock user creation for local development."""
        logger.info(f"MOCK: Creating Cognito user: {email} (type: {user_type})")
        return {
            'success': True,
            'user_id': f"mock_user_{email.split('@')[0]}",
            'cognito_user_id': f"mock_cognito_{email.split('@')[0]}",
            'user_status': 'CONFIRMED'
        }
    
    def _mock_authenticate_user(self, email: str, password: str) -> Dict[str, Any]:
        """Mock authentication for local development."""
        logger.info(f"MOCK: Authenticating user: {email}")
        return {
            'success': True,
            'access_token': f"mock_access_token_{email.split('@')[0]}",
            'id_token': f"mock_id_token_{email.split('@')[0]}",
            'refresh_token': f"mock_refresh_token_{email.split('@')[0]}",
            'expires_in': 3600,
            'token_type': 'Bearer'
        }
    
    def _mock_get_user_info(self, access_token: str) -> Dict[str, Any]:
        """Mock get user info for local development."""
        logger.info(f"MOCK: Getting user info for token: {access_token[:20]}...")
        return {
            'success': True,
            'username': 'mock_user@example.com',
            'user_attributes': {
                'email': 'mock_user@example.com',
                'email_verified': 'true',
                'custom:user_type': 'patient'
            },
            'user_status': 'CONFIRMED'
        }
    
    def _mock_refresh_token(self, refresh_token: str) -> Dict[str, Any]:
        """Mock token refresh for local development."""
        logger.info(f"MOCK: Refreshing token: {refresh_token[:20]}...")
        return {
            'success': True,
            'access_token': f"mock_new_access_token_{refresh_token[:10]}",
            'id_token': f"mock_new_id_token_{refresh_token[:10]}",
            'expires_in': 3600,
            'token_type': 'Bearer'
        }
    def get_user_pool_info(self) -> Optional[Dict[str, Any]]:
        """Get user pool information."""
        if self.mock_mode:
            return {
                'Id': 'mock_pool_id',
                'Name': 'mock_pool',
                'Status': 'Active'
            }
        
        try:
            response = self.cognito_client.describe_user_pool(
                UserPoolId=self.user_pool_id
            )
            return response['UserPool']
        except ClientError as e:
            logger.error(f"Error getting user pool info: {str(e)}")
            return None
    
    def list_user_groups(self) -> List[Dict[str, Any]]:
        """List user groups in the user pool."""
        if self.mock_mode:
            return [
                {'GroupName': 'patients', 'Description': 'Patient users'},
                {'GroupName': 'administrators', 'Description': 'Admin users'}
            ]
        
        try:
            response = self.cognito_client.list_groups(
                UserPoolId=self.user_pool_id
            )
            return response.get('Groups', [])
        except ClientError as e:
            logger.error(f"Error listing user groups: {str(e)}")
            return []
    
    def validate_token(self, token: str) -> Dict[str, Any]:
        """Validate JWT token."""
        if self.mock_mode:
            return {
                'valid': False,
                'error': 'Mock mode - token validation not implemented'
            }
        
        try:
            # For now, just return invalid for any token in real mode
            # In production, you'd implement proper JWT validation
            return {
                'valid': False,
                'error': 'Token validation not implemented'
            }
        except Exception as e:
            return {
                'valid': False,
                'error': str(e)
            }
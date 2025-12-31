#!/usr/bin/env python3
"""
Fix Cognito User Pool Client configuration.
"""

import boto3
import sys
from botocore.exceptions import ClientError

def fix_cognito_client():
    """Fix the User Pool Client configuration."""
    print("Fixing Cognito User Pool Client Configuration")
    print("=" * 50)
    
    try:
        # Configuration
        user_pool_id = "us-west-2_39oPizCrq"
        client_id = "7hhcfo763om383tpu2phultv0o"
        
        # Initialize Cognito client
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        cognito_client = session.client('cognito-idp')
        
        print(f"🔧 Updating client configuration...")
        
        # Update the client to enable the required auth flows
        response = cognito_client.update_user_pool_client(
            UserPoolId=user_pool_id,
            ClientId=client_id,
            ExplicitAuthFlows=[
                'ALLOW_USER_PASSWORD_AUTH',
                'ALLOW_REFRESH_TOKEN_AUTH',
                'ALLOW_ADMIN_USER_PASSWORD_AUTH',  # This is what we need
                'ALLOW_USER_SRP_AUTH'  # This is what the frontend needs
            ],
            RefreshTokenValidity=30,
            AccessTokenValidity=60,
            IdTokenValidity=60,
            TokenValidityUnits={
                'AccessToken': 'minutes',
                'IdToken': 'minutes',
                'RefreshToken': 'days'
            },
            ReadAttributes=[
                'email',
                'email_verified',
                'given_name',
                'family_name'
            ],
            WriteAttributes=[
                'email',
                'given_name',
                'family_name'
            ],
            SupportedIdentityProviders=['COGNITO'],
            PreventUserExistenceErrors='ENABLED'
        )
        
        print("✅ User Pool Client updated successfully!")
        print("   Enabled auth flows:")
        print("   - ALLOW_USER_PASSWORD_AUTH")
        print("   - ALLOW_REFRESH_TOKEN_AUTH") 
        print("   - ALLOW_ADMIN_USER_PASSWORD_AUTH")
        print("   - ALLOW_USER_SRP_AUTH")
        
        return True
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        print(f"❌ Failed to update client: {error_code} - {error_message}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = fix_cognito_client()
    sys.exit(0 if success else 1)
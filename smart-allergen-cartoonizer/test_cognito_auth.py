#!/usr/bin/env python3
"""
Test Cognito authentication directly.
"""

import boto3
import sys
from botocore.exceptions import ClientError

def test_cognito_auth():
    """Test authentication with Cognito."""
    print("Testing Cognito Authentication")
    print("=" * 40)
    
    try:
        # Configuration
        user_pool_id = "us-west-2_39oPizCrq"
        client_id = "7hhcfo763om383tpu2phultv0o"
        email = "pingaws@amazon.com"
        password = "PingAws123!"
        
        # Initialize Cognito client
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        cognito_client = session.client('cognito-idp')
        
        print(f"🔍 Testing authentication for: {email}")
        
        # Test authentication
        response = cognito_client.admin_initiate_auth(
            UserPoolId=user_pool_id,
            ClientId=client_id,
            AuthFlow='ADMIN_NO_SRP_AUTH',
            AuthParameters={
                'USERNAME': email,
                'PASSWORD': password
            }
        )
        
        if 'AuthenticationResult' in response:
            print("✅ Authentication successful!")
            print(f"   Access Token: {response['AuthenticationResult']['AccessToken'][:50]}...")
            print(f"   ID Token: {response['AuthenticationResult']['IdToken'][:50]}...")
            return True
        else:
            print("❌ Authentication failed - no tokens returned")
            return False
            
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        print(f"❌ Authentication failed: {error_code} - {error_message}")
        
        if error_code == 'NotAuthorizedException':
            print("💡 This usually means incorrect username/password")
        elif error_code == 'UserNotFoundException':
            print("💡 User doesn't exist in the User Pool")
        elif error_code == 'InvalidParameterException':
            print("💡 Check User Pool ID and Client ID")
            
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_cognito_auth()
    sys.exit(0 if success else 1)
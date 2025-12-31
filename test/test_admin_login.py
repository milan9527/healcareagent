#!/usr/bin/env python3
"""
Test admin login functionality.
"""

import boto3
from botocore.exceptions import ClientError

def test_admin_login():
    """Test admin user login and group membership."""
    print("Testing Admin Login Configuration")
    print("=" * 40)
    
    try:
        # Configuration
        user_pool_id = "us-west-2_39oPizCrq"
        client_id = "7hhcfo763om383tpu2phultv0o"
        admin_email = "admin@smartallergen.com"
        admin_password = "Admin123!"
        
        # Initialize Cognito client
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        cognito_client = session.client('cognito-idp')
        
        print(f"🔐 Testing login for: {admin_email}")
        
        # Test authentication
        try:
            auth_response = cognito_client.admin_initiate_auth(
                UserPoolId=user_pool_id,
                ClientId=client_id,
                AuthFlow='ADMIN_NO_SRP_AUTH',
                AuthParameters={
                    'USERNAME': admin_email,
                    'PASSWORD': admin_password
                }
            )
            
            print("✅ Authentication successful!")
            
            # Get access token
            access_token = auth_response['AuthenticationResult']['AccessToken']
            
            # Decode token to check groups (this is just for verification)
            import base64
            import json
            
            # Split token and decode payload (note: this is for testing only)
            token_parts = access_token.split('.')
            if len(token_parts) >= 2:
                # Add padding if needed
                payload = token_parts[1]
                payload += '=' * (4 - len(payload) % 4)
                
                try:
                    decoded_payload = base64.b64decode(payload)
                    token_data = json.loads(decoded_payload)
                    
                    print(f"👤 Username: {token_data.get('username', 'N/A')}")
                    print(f"👥 Groups: {token_data.get('cognito:groups', [])}")
                    
                    if 'administrators' in token_data.get('cognito:groups', []):
                        print("✅ User has administrator privileges!")
                    else:
                        print("❌ User does NOT have administrator privileges!")
                        
                except Exception as e:
                    print(f"⚠️  Could not decode token: {e}")
            
        except ClientError as e:
            print(f"❌ Authentication failed: {e}")
            return False
        
        print(f"\n🎉 Admin login test completed!")
        print("=" * 40)
        print("You should now be able to login at:")
        print("- URL: http://localhost:3001")
        print("- Email: admin@smartallergen.com")
        print("- Password: Admin123!")
        
    except Exception as e:
        print(f"💥 Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    test_admin_login()
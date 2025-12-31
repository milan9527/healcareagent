#!/usr/bin/env python3
"""
Update user password in Cognito.
"""

import boto3
import sys
from botocore.exceptions import ClientError

def update_user_password():
    """Update password for pingaws@amazon.com."""
    print("Updating password for pingaws@amazon.com")
    print("=" * 40)
    
    try:
        # Configuration
        user_pool_id = "us-west-2_39oPizCrq"
        email = "pingaws@amazon.com"
        new_password = "PingAws123!"
        
        # Initialize Cognito client
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        cognito_client = session.client('cognito-idp')
        
        # Set permanent password
        cognito_client.admin_set_user_password(
            UserPoolId=user_pool_id,
            Username=email,
            Password=new_password,
            Permanent=True
        )
        
        # Add to patients group if not already there
        try:
            cognito_client.admin_add_user_to_group(
                UserPoolId=user_pool_id,
                Username=email,
                GroupName="patients"
            )
            print(f"✅ Added {email} to patients group")
        except ClientError as e:
            if "already a member" in str(e).lower():
                print(f"✅ {email} already in patients group")
            else:
                print(f"⚠️  Could not add to patients group: {e}")
        
        print(f"✅ Password updated for: {email}")
        print(f"   New password: {new_password}")
        print(f"   Login URL: http://localhost:3000")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = update_user_password()
    sys.exit(0 if success else 1)
#!/usr/bin/env python3
"""
Fix admin user attributes and group membership.
"""

import boto3
import os
import sys
from botocore.exceptions import ClientError

def fix_admin_user():
    """Fix admin user attributes and group membership."""
    print("Smart Allergen Cartoonizer - Fix Admin User")
    print("=" * 50)
    
    try:
        # Configuration
        user_pool_id = "us-west-2_39oPizCrq"
        admin_email = "admin@smartallergen.com"
        
        # Initialize Cognito client
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        cognito_client = session.client('cognito-idp')
        
        print(f"🔍 Checking user: {admin_email}")
        
        # Get current user details
        try:
            user_response = cognito_client.admin_get_user(
                UserPoolId=user_pool_id,
                Username=admin_email
            )
            print(f"✅ User found: {admin_email}")
            
            # Print current attributes
            print("\n📋 Current User Attributes:")
            for attr in user_response.get('UserAttributes', []):
                print(f"   {attr['Name']}: {attr['Value']}")
            
        except ClientError as e:
            print(f"❌ User not found: {e}")
            return False
        
        # Check current groups
        print(f"\n👥 Checking group membership...")
        try:
            groups_response = cognito_client.admin_list_groups_for_user(
                UserPoolId=user_pool_id,
                Username=admin_email
            )
            current_groups = [group['GroupName'] for group in groups_response.get('Groups', [])]
            print(f"   Current groups: {current_groups}")
        except ClientError as e:
            print(f"   ⚠️  Could not get groups: {e}")
            current_groups = []
        
        # Ensure administrators group exists
        print(f"\n🏗️  Ensuring 'administrators' group exists...")
        try:
            cognito_client.create_group(
                GroupName='administrators',
                UserPoolId=user_pool_id,
                Description='System administrators with full access',
                Precedence=1
            )
            print("   ✅ Created 'administrators' group")
        except ClientError as e:
            if e.response['Error']['Code'] == 'GroupExistsException':
                print("   ✅ 'administrators' group already exists")
            else:
                print(f"   ⚠️  Could not create group: {e}")
        
        # Add user to administrators group if not already there
        if 'administrators' not in current_groups:
            print(f"\n➕ Adding user to 'administrators' group...")
            try:
                cognito_client.admin_add_user_to_group(
                    UserPoolId=user_pool_id,
                    Username=admin_email,
                    GroupName='administrators'
                )
                print("   ✅ Added to 'administrators' group")
            except ClientError as e:
                print(f"   ❌ Could not add to group: {e}")
        else:
            print(f"\n✅ User already in 'administrators' group")
        
        # Update user attributes to include custom:user_type
        print(f"\n🔧 Setting custom:user_type attribute...")
        try:
            cognito_client.admin_update_user_attributes(
                UserPoolId=user_pool_id,
                Username=admin_email,
                UserAttributes=[
                    {
                        'Name': 'custom:user_type',
                        'Value': 'administrator'
                    }
                ]
            )
            print("   ✅ Set custom:user_type = administrator")
        except ClientError as e:
            print(f"   ❌ Could not set attribute: {e}")
        
        # Verify the changes
        print(f"\n🔍 Verifying changes...")
        try:
            user_response = cognito_client.admin_get_user(
                UserPoolId=user_pool_id,
                Username=admin_email
            )
            
            print("\n📋 Updated User Attributes:")
            for attr in user_response.get('UserAttributes', []):
                print(f"   {attr['Name']}: {attr['Value']}")
            
            groups_response = cognito_client.admin_list_groups_for_user(
                UserPoolId=user_pool_id,
                Username=admin_email
            )
            updated_groups = [group['GroupName'] for group in groups_response.get('Groups', [])]
            print(f"\n👥 Updated Groups: {updated_groups}")
            
        except ClientError as e:
            print(f"❌ Could not verify changes: {e}")
        
        print(f"\n🎉 Admin user fix completed!")
        print("=" * 40)
        print("Now try logging in again:")
        print("- Go to http://localhost:3001")
        print("- Email: admin@smartallergen.com")
        print("- Password: Admin123!")
        
    except Exception as e:
        print(f"💥 Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = fix_admin_user()
    sys.exit(0 if success else 1)
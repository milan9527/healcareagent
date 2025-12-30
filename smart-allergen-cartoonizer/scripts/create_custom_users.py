#!/usr/bin/env python3
"""
Create custom users for Smart Allergen Cartoonizer.
"""

import boto3
import os
import sys
from botocore.exceptions import ClientError

def create_custom_users():
    """Create custom users in Cognito."""
    print("Smart Allergen Cartoonizer - Create Custom Users")
    print("=" * 50)
    
    try:
        # Configuration
        user_pool_id = "us-west-2_39oPizCrq"
        
        # Initialize Cognito client
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        cognito_client = session.client('cognito-idp')
        
        # Custom users to create
        custom_users = [
            {
                "email": "pingaws@amazon.com",
                "password": "PingAws123!",
                "user_type": "patient",
                "name": "Ping AWS",
                "given_name": "Ping",
                "family_name": "AWS"
            },
            {
                "email": "testpatient@example.com",
                "password": "Patient123!",
                "user_type": "patient", 
                "name": "Test Patient",
                "given_name": "Test",
                "family_name": "Patient"
            },
            {
                "email": "admin@smartallergen.com",
                "password": "Admin123!",
                "user_type": "administrator",
                "name": "System Admin",
                "given_name": "System",
                "family_name": "Admin"
            }
        ]
        
        created_users = []
        
        for user_data in custom_users:
            try:
                print(f"\n📝 Creating user: {user_data['email']}")
                
                # Create user
                response = cognito_client.admin_create_user(
                    UserPoolId=user_pool_id,
                    Username=user_data['email'],
                    UserAttributes=[
                        {'Name': 'email', 'Value': user_data['email']},
                        {'Name': 'email_verified', 'Value': 'true'},
                        {'Name': 'given_name', 'Value': user_data['given_name']},
                        {'Name': 'family_name', 'Value': user_data['family_name']}
                    ],
                    TemporaryPassword=user_data['password'],
                    MessageAction='SUPPRESS'  # Don't send email
                )
                
                # Set permanent password
                cognito_client.admin_set_user_password(
                    UserPoolId=user_pool_id,
                    Username=user_data['email'],
                    Password=user_data['password'],
                    Permanent=True
                )
                
                # Add to appropriate group
                group_name = "patients" if user_data['user_type'] == "patient" else "administrators"
                try:
                    cognito_client.admin_add_user_to_group(
                        UserPoolId=user_pool_id,
                        Username=user_data['email'],
                        GroupName=group_name
                    )
                    print(f"   ✅ Added to group: {group_name}")
                except ClientError as e:
                    print(f"   ⚠️  Could not add to group {group_name}: {e}")
                
                created_users.append(user_data)
                print(f"   ✅ Created: {user_data['email']}")
                
            except ClientError as e:
                if e.response['Error']['Code'] == 'UsernameExistsException':
                    print(f"   ⚠️  User already exists: {user_data['email']}")
                    created_users.append(user_data)  # Still add to list for login info
                else:
                    print(f"   ❌ Error creating {user_data['email']}: {e}")
        
        if created_users:
            print("\n🎉 Custom Users Ready!")
            print("=" * 40)
            
            for user in created_users:
                app_url = "http://localhost:3001" if user['user_type'] == "administrator" else "http://localhost:3000"
                app_name = "Admin Dashboard" if user['user_type'] == "administrator" else "Patient App"
                
                print(f"\n👤 {user['user_type'].title()}: {user['name']}")
                print(f"   Email: {user['email']}")
                print(f"   Password: {user['password']}")
                print(f"   Login URL: {app_url} ({app_name})")
        
        print("\n📱 Quick Test Instructions:")
        print("=" * 30)
        print("1. Patient Login:")
        print("   - Go to http://localhost:3000")
        print("   - Email: pingaws@amazon.com")
        print("   - Password: PingAws123!")
        print()
        print("2. Admin Login:")
        print("   - Go to http://localhost:3001")
        print("   - Email: admin@smartallergen.com")
        print("   - Password: Admin123!")
        print()
        print("3. Alternative Patient:")
        print("   - Email: testpatient@example.com")
        print("   - Password: Patient123!")
        
    except Exception as e:
        print(f"💥 Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = create_custom_users()
    sys.exit(0 if success else 1)
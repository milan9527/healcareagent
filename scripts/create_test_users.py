#!/usr/bin/env python3
"""
Create test users for Smart Allergen Cartoonizer.
"""

import boto3
import os
import sys
from botocore.exceptions import ClientError

def create_test_users():
    """Create test users in Cognito."""
    print("Smart Allergen Cartoonizer - Create Test Users")
    print("=" * 50)
    
    try:
        # Configuration
        user_pool_id = "us-west-2_39oPizCrq"
        
        # Initialize Cognito client
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        cognito_client = session.client('cognito-idp')
        
        # Test users to create
        test_users = [
            {
                "email": "patient@example.com",
                "password": "TestPass123!",
                "user_type": "patient",
                "name": "Test Patient"
            },
            {
                "email": "admin@example.com", 
                "password": "AdminPass123!",
                "user_type": "administrator",
                "name": "Test Admin"
            }
        ]
        
        created_users = []
        
        for user_data in test_users:
            try:
                print(f"\n📝 Creating user: {user_data['email']}")
                
                # Create user
                response = cognito_client.admin_create_user(
                    UserPoolId=user_pool_id,
                    Username=user_data['email'],
                    UserAttributes=[
                        {'Name': 'email', 'Value': user_data['email']},
                        {'Name': 'email_verified', 'Value': 'true'},
                        {'Name': 'given_name', 'Value': user_data['name']}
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
            print("\n🎉 Test Users Ready!")
            print("=" * 30)
            
            for user in created_users:
                print(f"\n👤 {user['user_type'].title()}: {user['email']}")
                print(f"   Password: {user['password']}")
                print(f"   Login URL: http://localhost:{'3001' if user['user_type'] == 'administrator' else '3000'}")
        
        print("\n📱 Quick Test:")
        print("1. Go to http://localhost:3000 (Patient App)")
        print("2. Login with: patient@example.com / TestPass123!")
        print("3. Upload a test allergen report")
        print()
        print("4. Go to http://localhost:3001 (Admin Dashboard)")
        print("5. Login with: admin@example.com / AdminPass123!")
        print("6. View system statistics and user data")
        
    except Exception as e:
        print(f"💥 Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = create_test_users()
    sys.exit(0 if success else 1)
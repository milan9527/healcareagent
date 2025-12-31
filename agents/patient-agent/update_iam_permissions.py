#!/usr/bin/env python3
"""
Update IAM permissions for Smart Allergen Cartoonizer AgentCore deployment.
Adds S3, Textract, and RDS Data API permissions to the existing execution role.
"""

import json
import boto3
import sys
from botocore.exceptions import ClientError

def update_iam_permissions():
    """Update the IAM role with additional permissions for enhanced functionality."""
    
    # Configuration
    role_name = "AmazonBedrockAgentCoreSDKRuntime-us-west-2-5120325bda"
    policy_name = "BedrockAgentCoreRuntimeExecutionPolicy-smart_allergen_cartoonizer"
    
    # Initialize IAM client
    iam_client = boto3.client('iam', region_name='us-west-2')
    
    try:
        # Get current policy
        print(f"📋 Getting current policy: {policy_name}")
        response = iam_client.get_role_policy(
            RoleName=role_name,
            PolicyName=policy_name
        )
        
        current_policy = response['PolicyDocument']
        print(f"✅ Current policy has {len(current_policy['Statement'])} statements")
        
        # Additional permissions to add
        additional_statements = [
            {
                "Sid": "S3FileAccess",
                "Effect": "Allow",
                "Action": [
                    "s3:GetObject",
                    "s3:PutObject",
                    "s3:DeleteObject"
                ],
                "Resource": [
                    "arn:aws:s3:::smart-allergen-cartoonizer-dev-files/*"
                ]
            },
            {
                "Sid": "TextractDocumentProcessing",
                "Effect": "Allow",
                "Action": [
                    "textract:DetectDocumentText",
                    "textract:AnalyzeDocument"
                ],
                "Resource": "*"
            },
            {
                "Sid": "RDSDataAPIAccess",
                "Effect": "Allow",
                "Action": [
                    "rds-data:ExecuteStatement",
                    "rds-data:BatchExecuteStatement"
                ],
                "Resource": [
                    "arn:aws:rds:us-west-2:632930644527:cluster:smart-allergen-cartoonizer-dev-cluster"
                ]
            },
            {
                "Sid": "DatabaseSecretAccess",
                "Effect": "Allow",
                "Action": [
                    "secretsmanager:GetSecretValue"
                ],
                "Resource": [
                    "arn:aws:secretsmanager:us-west-2:632930644527:secret:smart-allergen-cartoonizer-dev-db-secret-*"
                ]
            }
        ]
        
        # Check if statements already exist (by Sid)
        existing_sids = {stmt.get('Sid') for stmt in current_policy['Statement']}
        new_statements = []
        
        for stmt in additional_statements:
            if stmt['Sid'] not in existing_sids:
                new_statements.append(stmt)
                print(f"➕ Adding new statement: {stmt['Sid']}")
            else:
                print(f"⏭️  Statement already exists: {stmt['Sid']}")
        
        if not new_statements:
            print("✅ All required permissions already exist!")
            return True
        
        # Add new statements to policy
        updated_policy = current_policy.copy()
        updated_policy['Statement'].extend(new_statements)
        
        # Update the policy
        print(f"🔄 Updating policy with {len(new_statements)} new statements...")
        iam_client.put_role_policy(
            RoleName=role_name,
            PolicyName=policy_name,
            PolicyDocument=json.dumps(updated_policy, indent=2)
        )
        
        print(f"✅ Successfully updated IAM policy!")
        print(f"📊 Policy now has {len(updated_policy['Statement'])} total statements")
        
        # Verify the update
        print("🔍 Verifying update...")
        response = iam_client.get_role_policy(
            RoleName=role_name,
            PolicyName=policy_name
        )
        
        verified_policy = response['PolicyDocument']
        verified_sids = {stmt.get('Sid') for stmt in verified_policy['Statement']}
        
        for stmt in additional_statements:
            if stmt['Sid'] in verified_sids:
                print(f"✅ Verified: {stmt['Sid']}")
            else:
                print(f"❌ Missing: {stmt['Sid']}")
                return False
        
        print("🎉 All permissions successfully added and verified!")
        return True
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        print(f"❌ AWS Error ({error_code}): {error_message}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 Starting IAM permissions update for Smart Allergen Cartoonizer...")
    success = update_iam_permissions()
    
    if success:
        print("\n✅ IAM permissions update completed successfully!")
        print("🔄 The AgentCore agent will now have access to:")
        print("   • S3 file storage and retrieval")
        print("   • Textract document text extraction")
        print("   • RDS Data API for database operations")
        print("   • Secrets Manager for database credentials")
        sys.exit(0)
    else:
        print("\n❌ IAM permissions update failed!")
        sys.exit(1)
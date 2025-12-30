#!/usr/bin/env python3
"""
Direct test of AWS Bedrock connectivity.
"""

import boto3
import json
from datetime import datetime
from botocore.exceptions import ClientError, NoCredentialsError

def test_aws_credentials():
    """Test AWS credentials and profile."""
    print("🔐 Testing AWS Credentials")
    print("=" * 40)
    
    try:
        # Test with pdx profile
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        sts = session.client('sts')
        
        identity = sts.get_caller_identity()
        print(f"✅ AWS Profile 'pdx' working")
        print(f"   Account: {identity.get('Account')}")
        print(f"   User: {identity.get('Arn', 'Unknown')}")
        print(f"   Region: us-west-2")
        return True
        
    except NoCredentialsError:
        print(f"❌ No credentials found for profile 'pdx'")
        return False
    except Exception as e:
        print(f"❌ AWS credentials error: {str(e)}")
        return False

def test_bedrock_access():
    """Test Bedrock service access."""
    print("\n🤖 Testing Bedrock Service Access")
    print("=" * 40)
    
    try:
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        bedrock = session.client('bedrock-runtime')
        
        # Test with a simple prompt
        test_prompt = "Hello, this is a test. Please respond with 'Bedrock is working'."
        
        request_body = {
            "messages": [
                {
                    "role": "user",
                    "content": [{"text": test_prompt}]
                }
            ],
            "inferenceConfig": {
                "maxTokens": 100,
                "temperature": 0.1,
                "topP": 0.9
            }
        }
        
        print(f"📤 Sending test request to Nova Pro...")
        start_time = datetime.now()
        
        response = bedrock.converse(
            modelId="us.amazon.nova-pro-v1:0",
            messages=request_body["messages"],
            inferenceConfig=request_body["inferenceConfig"]
        )
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        response_text = response['output']['message']['content'][0]['text']
        
        print(f"✅ Bedrock response received in {processing_time:.1f} seconds")
        print(f"📝 Response: {response_text[:100]}...")
        
        if processing_time > 1:
            print(f"✅ REAL BEDROCK: Processing time indicates real API call")
            return True
        else:
            print(f"⚠️  FAST RESPONSE: Unusually quick for Bedrock")
            return False
            
    except ClientError as e:
        error_code = e.response.get('Error', {}).get('Code', 'Unknown')
        error_message = e.response.get('Error', {}).get('Message', str(e))
        
        print(f"❌ Bedrock API error: {error_code}")
        print(f"   Message: {error_message}")
        
        if error_code == 'UnauthorizedOperation':
            print(f"   💡 Check IAM permissions for Bedrock")
        elif error_code == 'ValidationException':
            print(f"   💡 Check model ID and request format")
        
        return False
    except Exception as e:
        print(f"❌ Bedrock connection error: {str(e)}")
        return False

def test_bedrock_models():
    """Test available Bedrock models."""
    print("\n📋 Testing Available Bedrock Models")
    print("=" * 40)
    
    try:
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        bedrock = session.client('bedrock')
        
        # List foundation models
        response = bedrock.list_foundation_models()
        
        nova_models = [
            model for model in response['modelSummaries'] 
            if 'nova' in model['modelId'].lower()
        ]
        
        print(f"✅ Found {len(nova_models)} Nova models:")
        for model in nova_models:
            print(f"   - {model['modelId']}")
            print(f"     Status: {model.get('modelLifecycle', {}).get('status', 'Unknown')}")
        
        # Check if our target model is available
        target_model = "us.amazon.nova-pro-v1:0"
        available = any(model['modelId'] == target_model for model in nova_models)
        
        if available:
            print(f"✅ Target model {target_model} is available")
            return True
        else:
            print(f"❌ Target model {target_model} not found")
            return False
            
    except Exception as e:
        print(f"❌ Model listing error: {str(e)}")
        return False

def main():
    """Run all AWS Bedrock tests."""
    print("🔬 AWS Bedrock Direct Connectivity Test")
    print("=" * 50)
    
    # Test 1: AWS Credentials
    creds_ok = test_aws_credentials()
    
    # Test 2: Bedrock Access
    bedrock_ok = test_bedrock_access() if creds_ok else False
    
    # Test 3: Available Models
    models_ok = test_bedrock_models() if creds_ok else False
    
    print("\n" + "=" * 50)
    print("📊 AWS BEDROCK TEST SUMMARY")
    print("=" * 50)
    
    if creds_ok and bedrock_ok and models_ok:
        print("✅ ALL TESTS PASSED: Bedrock is fully accessible")
        print("\n💡 If AllergenAnalyzer is still fast, check:")
        print("   1. Error handling in the analyzer")
        print("   2. Mock mode fallback logic")
        print("   3. Exception catching that switches to mock")
    elif creds_ok and models_ok:
        print("⚠️  PARTIAL SUCCESS: Credentials and models OK, but API call failed")
        print("   Check IAM permissions for bedrock:InvokeModel")
    elif creds_ok:
        print("⚠️  CREDENTIALS OK: But Bedrock access failed")
        print("   Check service availability and permissions")
    else:
        print("❌ CREDENTIALS FAILED: Fix AWS profile 'pdx' configuration")
    
    print(f"\n🌐 Test completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Test Bedrock inference profiles.
"""

import boto3
import json
from datetime import datetime
from botocore.exceptions import ClientError

def test_inference_profiles():
    """Test available inference profiles."""
    print("🔍 Testing Bedrock Inference Profiles")
    print("=" * 50)
    
    try:
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        bedrock = session.client('bedrock')
        
        # List inference profiles
        response = bedrock.list_inference_profiles()
        
        print(f"✅ Found {len(response['inferenceProfileSummaries'])} inference profiles:")
        
        nova_profiles = []
        for profile in response['inferenceProfileSummaries']:
            profile_id = profile['inferenceProfileId']
            profile_name = profile.get('inferenceProfileName', 'Unknown')
            status = profile.get('status', 'Unknown')
            
            print(f"\n📋 Profile: {profile_name}")
            print(f"   ID: {profile_id}")
            print(f"   Status: {status}")
            
            # Get detailed info
            try:
                detail_response = bedrock.get_inference_profile(
                    inferenceProfileIdentifier=profile_id
                )
                
                models = detail_response.get('models', [])
                if models:
                    print(f"   Models: {len(models)}")
                    for model in models:
                        model_id = model.get('modelId', 'Unknown')
                        print(f"     - {model_id}")
                        
                        if 'nova' in model_id.lower():
                            nova_profiles.append({
                                'profile_id': profile_id,
                                'profile_name': profile_name,
                                'model_id': model_id,
                                'status': status
                            })
                            
            except Exception as e:
                print(f"   ⚠️  Could not get details: {str(e)}")
        
        return nova_profiles
        
    except Exception as e:
        print(f"❌ Error listing inference profiles: {str(e)}")
        return []

def test_nova_profile_call(profile_id: str, model_name: str):
    """Test calling Nova through an inference profile."""
    print(f"\n🤖 Testing Nova Call via Profile: {model_name}")
    print("=" * 50)
    
    try:
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        bedrock = session.client('bedrock-runtime')
        
        test_prompt = "Hello, this is a test. Please respond with 'Nova is working via inference profile'."
        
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
        
        print(f"📤 Sending test request via profile {profile_id}...")
        start_time = datetime.now()
        
        response = bedrock.converse(
            modelId=profile_id,  # Use profile ID instead of model ID
            messages=request_body["messages"],
            inferenceConfig=request_body["inferenceConfig"]
        )
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        response_text = response['output']['message']['content'][0]['text']
        
        print(f"✅ Response received in {processing_time:.1f} seconds")
        print(f"📝 Response: {response_text[:100]}...")
        
        if processing_time > 1:
            print(f"✅ REAL BEDROCK: Processing time indicates real API call")
            return True
        else:
            print(f"⚠️  FAST RESPONSE: Unusually quick for Bedrock")
            return False
            
    except Exception as e:
        print(f"❌ Profile call error: {str(e)}")
        return False

def main():
    """Test inference profiles and Nova calls."""
    print("🔬 Bedrock Inference Profiles Test")
    print("=" * 60)
    
    # Get available profiles
    nova_profiles = test_inference_profiles()
    
    if nova_profiles:
        print(f"\n🎯 Found {len(nova_profiles)} Nova profiles:")
        for profile in nova_profiles:
            print(f"   - {profile['profile_name']}: {profile['profile_id']}")
        
        # Test the first Nova Pro profile
        nova_pro_profiles = [p for p in nova_profiles if 'pro' in p['model_id'].lower()]
        if nova_pro_profiles:
            profile = nova_pro_profiles[0]
            success = test_nova_profile_call(profile['profile_id'], profile['profile_name'])
            
            if success:
                print(f"\n✅ SOLUTION FOUND!")
                print(f"   Use profile ID: {profile['profile_id']}")
                print(f"   Instead of model ID: {profile['model_id']}")
            else:
                print(f"\n❌ Profile call failed")
        else:
            print(f"\n⚠️  No Nova Pro profiles found")
    else:
        print(f"\n❌ No Nova profiles found")
    
    print(f"\n🌐 Test completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
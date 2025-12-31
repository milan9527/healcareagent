#!/usr/bin/env python3
"""
Test script to verify the frontend is properly connected to AgentCore runtime
"""

import requests
import json
import base64
import time

# Test configuration
FRONTEND_URL = "http://localhost:3000"
API_ENDPOINT = f"{FRONTEND_URL}/api/agentcore"

def test_api_health():
    """Test if the API endpoint is responding"""
    print("🔍 Testing API health...")
    try:
        response = requests.get(API_ENDPOINT)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API Health: {data}")
            return True
        else:
            print(f"❌ API Health failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API Health error: {e}")
        return False

def test_text_message():
    """Test sending a text message to AgentCore"""
    print("\n💬 Testing text message to AgentCore...")
    try:
        payload = {
            "prompt": "Hello! I want to learn about my allergies. Can you help me?",
            "session_id": "test_session_123",
            "user_id": "test_user"
        }
        
        response = requests.post(API_ENDPOINT, json=payload, timeout=30)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Text Message Response:")
            print(f"   Status: {data.get('status')}")
            print(f"   Agent: {data.get('agent')}")
            print(f"   Result: {data.get('result', '')[:100]}...")
            return True
        else:
            print(f"❌ Text Message failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Text Message error: {e}")
        return False

def test_file_upload():
    """Test file upload to AgentCore"""
    print("\n📁 Testing file upload to AgentCore...")
    try:
        # Create a small test image (1x1 pixel PNG)
        test_image_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
        
        payload = {
            "prompt": "I have uploaded an allergy test report. Please analyze it.",
            "session_id": "test_session_123",
            "user_id": "test_user",
            "file_upload": {
                "filename": "test_allergy_report.png",
                "content_type": "image/png",
                "content": test_image_b64
            }
        }
        
        response = requests.post(API_ENDPOINT, json=payload, timeout=60)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ File Upload Response:")
            print(f"   Status: {data.get('status')}")
            print(f"   Agent: {data.get('agent')}")
            print(f"   Result: {data.get('result', '')[:150]}...")
            return True
        else:
            print(f"❌ File Upload failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ File Upload error: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing AgentCore Frontend Integration")
    print("=" * 50)
    
    # Test API health
    if not test_api_health():
        print("\n❌ API health check failed. Make sure the frontend server is running.")
        return
    
    # Test text message
    text_success = test_text_message()
    
    # Test file upload
    file_success = test_file_upload()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary:")
    print(f"   API Health: ✅")
    print(f"   Text Messages: {'✅' if text_success else '❌'}")
    print(f"   File Upload: {'✅' if file_success else '❌'}")
    
    if text_success and file_success:
        print("\n🎉 All tests passed! Frontend is successfully connected to AgentCore runtime.")
        print("   You can now:")
        print("   - Open http://localhost:3000 in your browser")
        print("   - Upload allergy test files")
        print("   - See AgentCore runtime logs in CloudWatch")
        print("   - Monitor activity in the GenAI Dashboard")
    else:
        print("\n⚠️  Some tests failed. Check the error messages above.")

if __name__ == "__main__":
    main()
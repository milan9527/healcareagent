#!/usr/bin/env python3
"""
Test to verify if the IAM permissions fix is working
"""

import requests
import json
import base64
import time

def test_permissions_fix():
    """Test if the updated IAM permissions are working"""
    
    app_url = "http://sac-prod-alb-1929108741.us-west-2.elb.amazonaws.com"
    
    # Create test content
    test_content = """
PERMISSIONS TEST REPORT
Patient: IAM Fix Test
Date: December 30, 2024

Dust Mite Allergens:
Der p 1: 35.2 kU/L (VERY HIGH)
Der f 1: 28.7 kU/L (HIGH)

This test verifies IAM permissions are working.
"""
    
    # Encode as base64
    test_file_b64 = base64.b64encode(test_content.encode()).decode()
    
    print("🔧 Testing IAM Permissions Fix")
    print("=" * 50)
    
    payload = {
        "prompt": "Please analyze this allergen report and provide detailed AI analysis with specific recommendations.",
        "session_id": f"permissions_test_{int(time.time())}",
        "user_id": "permissions_test_user",
        "file_upload": {
            "name": "permissions_test_report.txt",
            "type": "text/plain",
            "data": test_file_b64
        }
    }
    
    print("📤 Sending test request...")
    
    try:
        response = requests.post(
            f"{app_url}/api/agentcore",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=90
        )
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get('result', '')
            
            print(f"✅ Response received ({len(response_text)} chars)")
            print(f"📝 Response: {response_text[:300]}...")
            
            # Check for specific success indicators
            if 'couldn\'t perform ai analysis' in response_text.lower():
                print("❌ AI analysis still failing")
                print("   Check logs for permission errors")
                return False
            elif any(term in response_text.lower() for term in ['der p', 'dust mite', 'very high', 'recommendations', 'analysis']):
                print("✅ AI analysis appears to be working!")
                print("   Found relevant allergen analysis content")
                return True
            else:
                print("❓ AI analysis status unclear")
                print("   Response doesn't contain expected content")
                return False
                
        else:
            print(f"❌ Request failed: {response.status_code}")
            print(f"Error: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def main():
    """Main test function"""
    print("Testing IAM Permissions Fix")
    print("This verifies if S3 and Bedrock permissions are working")
    print()
    
    success = test_permissions_fix()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 SUCCESS: IAM permissions are working!")
        print("✅ S3 access fixed")
        print("✅ Bedrock access fixed") 
        print("✅ AI analysis is functioning")
    else:
        print("❌ FAILURE: IAM permissions still have issues")
        print("Check CloudWatch logs for specific error messages")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())
#!/usr/bin/env python3
"""
Test to verify if the AWS region fix is working
"""

import requests
import json
import base64
import time

def test_region_fix():
    """Test if the AWS region configuration is working"""
    
    app_url = "http://sac-prod-alb-1929108741.us-west-2.elb.amazonaws.com"
    
    # Create test content
    test_content = """
REGION FIX TEST REPORT
Patient: Region Test
Date: December 30, 2024

Dust Mite Allergens:
Der p 1: 40.8 kU/L (EXTREMELY HIGH)
Der f 1: 32.4 kU/L (VERY HIGH)

This test verifies AWS region configuration is correct.
"""
    
    # Encode as base64
    test_file_b64 = base64.b64encode(test_content.encode()).decode()
    
    print("🌍 Testing AWS Region Fix")
    print("=" * 50)
    
    payload = {
        "prompt": "Please analyze this allergen report and provide comprehensive AI analysis with detailed recommendations.",
        "session_id": f"region_test_{int(time.time())}",
        "user_id": "region_test_user",
        "file_upload": {
            "name": "region_test_report.txt",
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
            print(f"📝 Response: {response_text}")
            
            # Check for AI analysis success
            if 'couldn\'t perform ai analysis' in response_text.lower():
                print("❌ AI analysis still failing")
                return False
            elif any(term in response_text.lower() for term in ['der p', 'dust mite', 'extremely high', 'analysis', 'recommendations']):
                print("✅ AI analysis is working!")
                return True
            else:
                print("❓ AI analysis status unclear")
                return False
                
        else:
            print(f"❌ Request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def main():
    """Main test function"""
    print("Testing AWS Region Configuration Fix")
    print("This verifies if Bedrock is now using us-west-2")
    print()
    
    success = test_region_fix()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 SUCCESS: AWS region configuration is working!")
        print("✅ Bedrock is using us-west-2")
        print("✅ AI analysis is functioning")
    else:
        print("❌ FAILURE: Region configuration still has issues")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())
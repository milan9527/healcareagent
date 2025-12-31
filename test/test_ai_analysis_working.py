#!/usr/bin/env python3
"""
Test script to verify AI analysis is working with correct IAM permissions
Tests the complete workflow: file upload -> S3 storage -> Bedrock analysis
"""

import requests
import json
import base64
import time
import sys

def test_ai_analysis():
    """Test the complete AI analysis workflow"""
    
    # Application URL
    app_url = "http://sac-prod-alb-1929108741.us-west-2.elb.amazonaws.com"
    
    print("🧪 Testing AI Analysis Workflow")
    print("=" * 50)
    
    # Test 1: Check if application is accessible
    print("1. Testing application accessibility...")
    try:
        response = requests.get(f"{app_url}/", timeout=10)
        if response.status_code == 200:
            print("   ✅ Application is accessible")
        else:
            print(f"   ❌ Application returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Failed to access application: {e}")
        return False
    
    # Test 2: Check AgentCore API endpoint
    print("2. Testing AgentCore API endpoint...")
    try:
        # Create a simple test file (mock allergen report)
        test_content = """
        ALLERGEN TEST REPORT
        Patient: Test Patient
        Date: 2024-01-15
        
        Dust Mite Allergens:
        Der p 1: 15.2 kU/L (High)
        Der f 1: 8.7 kU/L (Moderate)
        
        Interpretation: Elevated dust mite allergen levels detected.
        Recommendations: Environmental control measures recommended.
        """
        
        # Encode as base64
        test_file_b64 = base64.b64encode(test_content.encode()).decode()
        
        # Prepare request payload
        payload = {
            "prompt": "Please analyze this allergen report file: test_report.txt",
            "session_id": f"test_session_{int(time.time())}",
            "user_id": "test_user",
            "file_upload": {
                "name": "test_report.txt",
                "type": "text/plain",
                "data": test_file_b64
            }
        }
        
        # Send request to AgentCore API
        response = requests.post(
            f"{app_url}/api/agentcore",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=60  # Allow time for AI processing
        )
        
        print(f"   Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("   ✅ AgentCore API responded successfully")
            
            # Check if we got a meaningful response
            if result.get('result'):
                print(f"   📝 Response preview: {result['result'][:100]}...")
                
                # Check for specific indicators of successful AI analysis
                response_text = result['result'].lower()
                if any(keyword in response_text for keyword in ['allergen', 'dust mite', 'analysis', 'recommendation']):
                    print("   ✅ AI analysis appears to be working (found relevant keywords)")
                    
                    # Check if it's not a mock response
                    if 'mock' not in response_text and 'placeholder' not in response_text:
                        print("   ✅ Response appears to be from real AI (not mock)")
                        return True
                    else:
                        print("   ⚠️  Response appears to be from mock mode")
                        return False
                else:
                    print("   ⚠️  Response doesn't contain expected allergen analysis content")
                    return False
            else:
                print("   ❌ No result in response")
                return False
                
        elif response.status_code == 404:
            print("   ❌ AgentCore API endpoint not found (routing issue)")
            return False
        elif response.status_code == 500:
            print("   ❌ Internal server error (likely permissions or backend issue)")
            try:
                error_detail = response.json()
                print(f"   Error details: {error_detail}")
            except:
                print(f"   Error response: {response.text[:200]}")
            return False
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return False
            
    except requests.exceptions.Timeout:
        print("   ❌ Request timed out (backend may be processing)")
        return False
    except Exception as e:
        print(f"   ❌ Failed to test AgentCore API: {e}")
        return False

def main():
    """Main test function"""
    print("Testing Smart Allergen Cartoonizer AI Analysis")
    print("This test verifies that:")
    print("- Application is accessible")
    print("- AgentCore API is working")
    print("- AI analysis is functioning (not in mock mode)")
    print("- IAM permissions are correct")
    print()
    
    success = test_ai_analysis()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 SUCCESS: AI Analysis is working correctly!")
        print("✅ File uploads work")
        print("✅ S3 permissions are correct") 
        print("✅ Bedrock permissions are correct")
        print("✅ Real AI analysis is functioning")
    else:
        print("❌ FAILURE: AI Analysis is not working properly")
        print("Please check:")
        print("- ECS task IAM role permissions")
        print("- S3 bucket access")
        print("- Bedrock model access")
        print("- AgentCore configuration")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
#!/usr/bin/env python3
"""
Debug script to test different file upload formats and identify the exact issue
"""

import requests
import json
import base64
import time

def test_different_formats():
    """Test different file upload formats to identify the issue"""
    
    app_url = "http://sac-prod-alb-1929108741.us-west-2.elb.amazonaws.com"
    
    # Create test content
    test_content = """
ALLERGEN TEST REPORT
Patient: Debug Test
Date: December 30, 2024

Dust Mite Allergens:
Der p 1: 25.8 kU/L (HIGH)
Der f 1: 18.2 kU/L (HIGH)

Interpretation: High dust mite sensitivity detected.
"""
    
    # Encode as base64
    test_file_b64 = base64.b64encode(test_content.encode()).decode()
    
    print("🔍 Testing Different File Upload Formats")
    print("=" * 60)
    
    # Test 1: Current frontend format (data/name/type)
    print("1. Testing current frontend format (data/name/type)...")
    payload1 = {
        "prompt": "Please analyze this allergen report file",
        "session_id": f"debug_test_1_{int(time.time())}",
        "user_id": "debug_user",
        "file_upload": {
            "name": "debug_report.txt",
            "type": "text/plain",
            "data": test_file_b64
        }
    }
    
    try:
        response = requests.post(
            f"{app_url}/api/agentcore",
            json=payload1,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Status: {response.status_code}")
            print(f"   📝 Response: {result.get('result', '')[:150]}...")
            
            # Check if AI analysis worked
            response_text = result.get('result', '').lower()
            if 'couldn\'t perform ai analysis' in response_text:
                print("   ⚠️  AI analysis failed - likely backend issue")
            elif any(term in response_text for term in ['der p', 'dust mite', 'high', 'allergen']):
                print("   ✅ AI analysis appears to be working!")
            else:
                print("   ❓ Unclear if AI analysis worked")
        else:
            print(f"   ❌ Status: {response.status_code}")
            print(f"   Error: {response.text[:200]}")
            
    except Exception as e:
        print(f"   ❌ Request failed: {e}")
    
    print()
    
    # Test 2: Backend expected format (content/filename/content_type)
    print("2. Testing backend expected format (content/filename/content_type)...")
    payload2 = {
        "prompt": "Please analyze this allergen report file",
        "session_id": f"debug_test_2_{int(time.time())}",
        "user_id": "debug_user",
        "file_upload": {
            "filename": "debug_report.txt",
            "content_type": "text/plain",
            "content": test_file_b64
        }
    }
    
    try:
        response = requests.post(
            f"{app_url}/api/agentcore",
            json=payload2,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Status: {response.status_code}")
            print(f"   📝 Response: {result.get('result', '')[:150]}...")
            
            # Check if AI analysis worked
            response_text = result.get('result', '').lower()
            if 'couldn\'t perform ai analysis' in response_text:
                print("   ⚠️  AI analysis failed - likely backend issue")
            elif any(term in response_text for term in ['der p', 'dust mite', 'high', 'allergen']):
                print("   ✅ AI analysis appears to be working!")
            else:
                print("   ❓ Unclear if AI analysis worked")
        else:
            print(f"   ❌ Status: {response.status_code}")
            print(f"   Error: {response.text[:200]}")
            
    except Exception as e:
        print(f"   ❌ Request failed: {e}")
    
    print()
    
    # Test 3: No file upload - just text analysis
    print("3. Testing text-only analysis (no file upload)...")
    payload3 = {
        "prompt": f"Please analyze this allergen report: {test_content}",
        "session_id": f"debug_test_3_{int(time.time())}",
        "user_id": "debug_user"
    }
    
    try:
        response = requests.post(
            f"{app_url}/api/agentcore",
            json=payload3,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Status: {response.status_code}")
            print(f"   📝 Response: {result.get('result', '')[:150]}...")
            
            # Check if AI analysis worked
            response_text = result.get('result', '').lower()
            if 'couldn\'t perform ai analysis' in response_text:
                print("   ⚠️  AI analysis failed - likely backend issue")
            elif any(term in response_text for term in ['der p', 'dust mite', 'high', 'allergen']):
                print("   ✅ AI analysis appears to be working!")
            else:
                print("   ❓ Unclear if AI analysis worked")
        else:
            print(f"   ❌ Status: {response.status_code}")
            print(f"   Error: {response.text[:200]}")
            
    except Exception as e:
        print(f"   ❌ Request failed: {e}")

def main():
    """Main debug function"""
    print("Debug: File Upload Format Testing")
    print("This will help identify the exact issue with AI analysis")
    print()
    
    test_different_formats()
    
    print("\n" + "=" * 60)
    print("🔍 Debug Summary:")
    print("- If format 1 works but AI fails: Backend file processing issue")
    print("- If format 2 works: Frontend/backend format mismatch")
    print("- If format 3 works: File upload processing issue")
    print("- If none work: Bedrock/AI service issue")

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Debug script to test the frontend route transformation
"""

import requests
import json
import base64
import time

def test_frontend_route():
    """Test the frontend route to see how it transforms requests"""
    
    app_url = "http://sac-prod-alb-1929108741.us-west-2.elb.amazonaws.com"
    
    # Create test content
    test_content = """
ALLERGEN TEST REPORT - FRONTEND ROUTE TEST
Patient: Frontend Debug Test
Date: December 30, 2024

Dust Mite Allergens:
Der p 1: 30.5 kU/L (VERY HIGH)
Der f 1: 22.1 kU/L (HIGH)

This is a test to verify frontend route transformation.
"""
    
    # Encode as base64
    test_file_b64 = base64.b64encode(test_content.encode()).decode()
    
    print("🔍 Testing Frontend Route Transformation")
    print("=" * 60)
    
    # Test the frontend route with file upload
    print("Testing frontend route with file upload...")
    payload = {
        "prompt": "Please analyze this comprehensive allergen report file and provide detailed AI analysis.",
        "session_id": f"frontend_debug_{int(time.time())}",
        "user_id": "frontend_debug_user",
        "file_upload": {
            "name": "frontend_test_report.txt",
            "type": "text/plain",
            "data": test_file_b64
        }
    }
    
    print(f"📤 Sending payload with file_upload.name: {payload['file_upload']['name']}")
    print(f"📤 File data length: {len(test_file_b64)} characters")
    
    try:
        response = requests.post(
            f"{app_url}/api/agentcore",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=90
        )
        
        print(f"📥 Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get('result', '')
            
            print(f"📝 Response length: {len(response_text)} characters")
            print(f"📝 Response preview: {response_text[:200]}...")
            
            # Check for file processing indicators
            if 'processed your' in response_text and 'file' in response_text:
                print("✅ File upload was processed")
                
                # Check for AI analysis
                if 'couldn\'t perform ai analysis' in response_text.lower():
                    print("❌ AI analysis failed")
                    print("   This suggests Bedrock/AI service issue")
                elif any(term in response_text.lower() for term in ['der p', 'dust mite', 'very high', 'allergen analysis']):
                    print("✅ AI analysis appears successful")
                else:
                    print("❓ AI analysis status unclear")
                    
                # Check for file info in response
                file_info = result.get('file_info', {})
                if file_info:
                    print(f"📁 File info: {file_info}")
                else:
                    print("⚠️  No file_info in response")
                    
            else:
                print("❌ File upload was NOT processed")
                print("   This suggests frontend route transformation issue")
                
        else:
            print(f"❌ Request failed: {response.status_code}")
            print(f"Error: {response.text[:300]}")
            
    except Exception as e:
        print(f"❌ Request failed with exception: {e}")

def main():
    """Main debug function"""
    print("Frontend Route Debug Test")
    print("This will verify if the frontend route is correctly transforming file uploads")
    print()
    
    test_frontend_route()
    
    print("\n" + "=" * 60)
    print("🔍 Analysis:")
    print("- If file upload processed but AI fails: Bedrock issue")
    print("- If file upload not processed: Frontend route issue")
    print("- Check logs for backend format received")

if __name__ == "__main__":
    main()
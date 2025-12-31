#!/usr/bin/env python3
"""
Test the complete file upload and analysis workflow.
"""

import requests
import json
import base64
import os

def test_file_upload_workflow():
    """Test file upload and analysis through the frontend API."""
    print("Testing File Upload Workflow")
    print("=" * 50)
    
    # Create a simple test file
    test_content = """
    ALLERGY TEST RESULTS
    
    Patient: Test Patient
    Date: 2025-12-28
    
    Dust Mite Allergens:
    - Der p 1: 15.2 kU/L (Elevated)
    - Der f 1: 8.3 kU/L (Moderate)
    
    Overall Severity: Moderate to High
    Recommendations: Environmental control measures
    """
    
    # Write test file
    test_file_path = "test_allergy_report.txt"
    with open(test_file_path, 'w') as f:
        f.write(test_content)
    
    try:
        # Read and encode file
        with open(test_file_path, 'rb') as f:
            file_data = f.read()
            file_base64 = base64.b64encode(file_data).decode('utf-8')
        
        # Test payload with file upload
        payload = {
            "prompt": "Please analyze this allergy test report",
            "session_id": "file_upload_test_session",
            "user_id": "test_user",
            "file_upload": {
                "name": "test_allergy_report.txt",
                "type": "text/plain",
                "data": file_base64
            }
        }
        
        print("🔧 Sending file upload request to frontend API...")
        print(f"File size: {len(file_data)} bytes")
        print(f"Base64 size: {len(file_base64)} characters")
        
        # Send request to frontend API
        response = requests.post(
            "http://localhost:3000/api/agentcore",
            json=payload,
            timeout=60  # Longer timeout for file processing
        )
        
        print(f"\n📤 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Success! File analysis response received:")
            print(f"Result: {data.get('result', 'No result')[:300]}...")
            print(f"Status: {data.get('status', 'No status')}")
            print(f"Agent: {data.get('agent', 'No agent')}")
            
            # Check for analysis data
            analysis_data = data.get('data', {})
            if analysis_data:
                print(f"\n📊 Analysis Data Found:")
                print(f"- Analysis: {bool(analysis_data.get('analysis'))}")
                print(f"- Cartoon: {bool(analysis_data.get('cartoon'))}")
                print(f"- Solution: {bool(analysis_data.get('solution'))}")
            
            if data.get('error'):
                print(f"⚠️  Error in response: {data['error']}")
            else:
                print("🎉 File upload and analysis completed successfully!")
                
        else:
            print(f"❌ Request failed with status {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out")
    except requests.exceptions.ConnectionError:
        print("❌ Connection error - is the frontend server running on port 3000?")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        # Clean up test file
        if os.path.exists(test_file_path):
            os.remove(test_file_path)
            print(f"\n🧹 Cleaned up test file: {test_file_path}")

if __name__ == "__main__":
    test_file_upload_workflow()
#!/usr/bin/env python3
"""
Debug the AgentCore response structure to understand the data format.
"""

import requests
import json
import base64

def debug_agentcore_response():
    """Debug the exact structure of AgentCore responses."""
    print("Debugging AgentCore Response Structure")
    print("=" * 50)
    
    # Create a test file
    test_content = """
    ALLERGY TEST RESULTS
    
    Patient: Debug User
    Date: December 28, 2025
    
    DUST MITE ALLERGENS:
    - Der p 1: 20.5 kU/L (VERY HIGH)
    - Der f 1: 15.3 kU/L (HIGH)
    
    OVERALL ASSESSMENT:
    - Severity: HIGH
    - Total IgE: 450 kU/L
    - Recommendations: Environmental control, HEPA filters
    """
    
    test_file_path = "debug_response_structure.txt"
    with open(test_file_path, 'w') as f:
        f.write(test_content)
    
    try:
        with open(test_file_path, 'rb') as f:
            file_data = f.read()
            file_base64 = base64.b64encode(file_data).decode('utf-8')
        
        payload = {
            "prompt": "Please analyze this allergy test report and provide structured analysis data",
            "session_id": "debug_structure_session",
            "user_id": "debug_user",
            "file_upload": {
                "name": "debug_response_structure.txt",
                "type": "text/plain",
                "data": file_base64
            }
        }
        
        print("🔧 Sending request to AgentCore API...")
        response = requests.post(
            "http://localhost:3000/api/agentcore",
            json=payload,
            timeout=60
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            print("\n📋 Full Response Structure:")
            print(json.dumps(data, indent=2, default=str))
            
            print(f"\n🔍 Detailed Analysis:")
            print(f"Top-level keys: {list(data.keys())}")
            
            # Check the data section specifically
            data_section = data.get('data', {})
            print(f"\nData section keys: {list(data_section.keys())}")
            
            for key, value in data_section.items():
                print(f"\n{key}:")
                print(f"  Type: {type(value)}")
                print(f"  Value: {repr(value)[:200]}...")
                
                if isinstance(value, dict):
                    print(f"  Dict keys: {list(value.keys())}")
                elif isinstance(value, str):
                    print(f"  String length: {len(value)}")
                    # Try to parse as JSON if it looks like JSON
                    if value.strip().startswith('{'):
                        try:
                            parsed = json.loads(value)
                            print(f"  ✅ Can parse as JSON: {list(parsed.keys())}")
                        except json.JSONDecodeError:
                            print(f"  ❌ Cannot parse as JSON")
            
            # Check the result field for structured data
            result = data.get('result', '')
            print(f"\nResult field:")
            print(f"  Type: {type(result)}")
            print(f"  Length: {len(result)}")
            print(f"  Preview: {result[:300]}...")
            
        else:
            print(f"❌ Request failed: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        import os
        if os.path.exists(test_file_path):
            os.remove(test_file_path)

if __name__ == "__main__":
    debug_agentcore_response()
#!/usr/bin/env python3
"""
Test the fixed AgentCore frontend API route.
"""

import requests
import json
import time

def test_agentcore_api():
    """Test the AgentCore API route with the parsing fix."""
    print("Testing Fixed AgentCore API Route")
    print("=" * 50)
    
    # Test payload
    payload = {
        "prompt": "Hello, this is a test message from the frontend API",
        "session_id": "frontend_test_session",
        "user_id": "test_user"
    }
    
    try:
        print("🔧 Sending request to frontend API...")
        print(f"Payload: {json.dumps(payload, indent=2)}")
        
        # Send request to frontend API
        response = requests.post(
            "http://localhost:3000/api/agentcore",
            json=payload,
            timeout=45
        )
        
        print(f"\n📤 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Success! Response received:")
            print(f"Result: {data.get('result', 'No result')[:200]}...")
            print(f"Status: {data.get('status', 'No status')}")
            print(f"Agent: {data.get('agent', 'No agent')}")
            print(f"Session ID: {data.get('session_data', {}).get('session_id', 'No session')}")
            
            if data.get('error'):
                print(f"⚠️  Error in response: {data['error']}")
            else:
                print("🎉 No errors detected!")
                
        else:
            print(f"❌ Request failed with status {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out")
    except requests.exceptions.ConnectionError:
        print("❌ Connection error - is the frontend server running on port 3000?")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_agentcore_api()
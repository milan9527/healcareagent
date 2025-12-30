#!/usr/bin/env python3
"""
Debug whether AgentCore is actually being invoked or if requests are being cached/mocked.
"""

import requests
import json
import base64
import time

def debug_agentcore_invocation():
    """Debug if AgentCore is actually being called."""
    print("Debugging AgentCore Invocation")
    print("=" * 50)
    
    # Create a unique test file with timestamp
    timestamp = int(time.time())
    test_content = f"""
    UNIQUE ALLERGY TEST - {timestamp}
    
    Patient: Debug User {timestamp}
    Date: December 28, 2025
    Unique ID: {timestamp}
    
    This is a unique test file created at {timestamp} to verify AgentCore invocation.
    
    DUST MITE ALLERGENS:
    - Der p 1: 25.{timestamp % 100} kU/L (HIGH)
    - Der f 1: 18.{timestamp % 100} kU/L (MODERATE)
    
    UNIQUE MARKER: TEST_{timestamp}_MARKER
    """
    
    test_file_path = f"debug_invocation_{timestamp}.txt"
    with open(test_file_path, 'w') as f:
        f.write(test_content)
    
    try:
        with open(test_file_path, 'rb') as f:
            file_data = f.read()
            file_base64 = base64.b64encode(file_data).decode('utf-8')
        
        payload = {
            "prompt": f"Please analyze this unique allergy test report with timestamp {timestamp}. Make sure to mention the unique marker TEST_{timestamp}_MARKER in your response.",
            "session_id": f"debug_invocation_{timestamp}",
            "user_id": f"debug_user_{timestamp}",
            "file_upload": {
                "name": f"debug_invocation_{timestamp}.txt",
                "type": "text/plain",
                "data": file_base64
            }
        }
        
        print(f"🔧 Test Details:")
        print(f"   Timestamp: {timestamp}")
        print(f"   Unique Marker: TEST_{timestamp}_MARKER")
        print(f"   File Size: {len(file_data)} bytes")
        
        print(f"\n⏱️  Sending request at {time.strftime('%H:%M:%S')}...")
        start_time = time.time()
        
        response = requests.post(
            "http://localhost:3000/api/agentcore",
            json=payload,
            timeout=90
        )
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        print(f"⏱️  Response received at {time.strftime('%H:%M:%S')}")
        print(f"📊 Processing Time: {processing_time:.2f} seconds")
        
        # Analyze response timing
        if processing_time < 2:
            print(f"🚨 WARNING: Response too fast ({processing_time:.2f}s) - likely not calling AgentCore!")
        elif processing_time < 5:
            print(f"⚠️  SUSPICIOUS: Response faster than expected ({processing_time:.2f}s)")
        else:
            print(f"✅ NORMAL: Response time indicates real AgentCore processing ({processing_time:.2f}s)")
        
        if response.status_code == 200:
            data = response.json()
            
            print(f"\n📋 Response Analysis:")
            print(f"   Status: {response.status_code}")
            print(f"   Result Length: {len(data.get('result', ''))}")
            print(f"   Agent: {data.get('agent', 'Unknown')}")
            print(f"   Timestamp: {data.get('timestamp', 'Unknown')}")
            
            result_text = data.get('result', '')
            
            # Check if the response contains our unique markers
            unique_checks = {
                f'Timestamp {timestamp}': str(timestamp) in result_text,
                f'Unique Marker': f'TEST_{timestamp}_MARKER' in result_text,
                f'File Name': f'debug_invocation_{timestamp}' in result_text,
                'Generic Response': any(phrase in result_text.lower() for phrase in [
                    'pollen', 'dust mites', 'pet dander', 'mold spores'
                ])
            }
            
            print(f"\n🔍 Uniqueness Check:")
            for check, found in unique_checks.items():
                print(f"   - {check}: {'✅' if found else '❌'}")
            
            # If no unique markers found, it's likely a cached/generic response
            unique_markers_found = sum(1 for k, v in unique_checks.items() if v and k != 'Generic Response')
            
            if unique_markers_found == 0:
                print(f"\n🚨 PROBLEM DETECTED:")
                print(f"   ❌ No unique markers found in response")
                print(f"   ❌ Response appears to be generic/cached")
                print(f"   ❌ AgentCore is likely NOT being invoked")
                
                print(f"\n📄 Response Preview:")
                print(f"   {result_text[:300]}...")
                
                return False
            else:
                print(f"\n✅ AGENTCORE INVOCATION CONFIRMED:")
                print(f"   ✅ {unique_markers_found} unique markers found")
                print(f"   ✅ Response is specific to this request")
                print(f"   ✅ AgentCore is being properly invoked")
                
                return True
        else:
            print(f"\n❌ Request Failed:")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text[:500]}...")
            return False
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        import os
        if os.path.exists(test_file_path):
            os.remove(test_file_path)

if __name__ == "__main__":
    print("This test will determine if AgentCore is actually being invoked or if responses are cached/mocked.")
    print()
    
    success = debug_agentcore_invocation()
    
    print(f"\n{'='*50}")
    if success:
        print("✅ RESULT: AgentCore is being properly invoked")
        print("The fast responses might be due to efficient processing or simple content.")
    else:
        print("❌ RESULT: AgentCore is NOT being invoked")
        print("The system is returning cached/generic responses instead of calling AgentCore.")
        print("\nPossible causes:")
        print("- Frontend is using mock mode")
        print("- API route is not calling AgentCore CLI")
        print("- AgentCore path is incorrect")
        print("- Environment variables are misconfigured")
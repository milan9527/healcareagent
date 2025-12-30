#!/usr/bin/env python3
"""
Debug AgentCore CLI directly to see if file uploads are working.
"""

import subprocess
import json
import base64
import time

def debug_agentcore_cli_direct():
    """Test AgentCore CLI directly with file upload."""
    print("Debugging AgentCore CLI Direct File Upload")
    print("=" * 50)
    
    # Create a unique test file
    timestamp = int(time.time())
    test_content = f"""
    DIRECT CLI TEST - {timestamp}
    
    Patient: CLI Test User
    Date: December 28, 2025
    Unique Marker: CLI_TEST_{timestamp}
    
    DUST MITE ALLERGENS:
    - Der p 1: 30.5 kU/L (VERY HIGH)
    - Der f 1: 22.3 kU/L (HIGH)
    
    This file should be processed by AgentCore and the unique marker should appear in the response.
    """
    
    test_file_path = f"cli_test_{timestamp}.txt"
    with open(test_file_path, 'w') as f:
        f.write(test_content)
    
    try:
        # Read and encode file
        with open(test_file_path, 'rb') as f:
            file_data = f.read()
            file_base64 = base64.b64encode(file_data).decode('utf-8')
        
        # Test 1: Simple message without file
        print("🔧 Test 1: Simple message (no file)")
        simple_payload = {
            "prompt": f"Hello, this is a test message at timestamp {timestamp}. Please mention this timestamp in your response.",
            "session_id": f"cli_test_{timestamp}",
            "user_id": "cli_test_user"
        }
        
        result1 = test_agentcore_command(simple_payload, "Simple message")
        
        # Test 2: Message with file upload
        print(f"\n🔧 Test 2: Message with file upload")
        file_payload = {
            "prompt": f"Please analyze this test file and mention the unique marker CLI_TEST_{timestamp} that should be in the file content.",
            "session_id": f"cli_test_file_{timestamp}",
            "user_id": "cli_test_user",
            "file_upload": {
                "name": f"cli_test_{timestamp}.txt",
                "type": "text/plain",
                "data": file_base64
            }
        }
        
        result2 = test_agentcore_command(file_payload, "File upload")
        
        # Analysis
        print(f"\n📊 Results Analysis:")
        print(f"   Simple message worked: {'✅' if result1 else '❌'}")
        print(f"   File upload worked: {'✅' if result2 else '❌'}")
        
        if result1 and not result2:
            print(f"\n🚨 ISSUE IDENTIFIED:")
            print(f"   ✅ AgentCore CLI works for simple messages")
            print(f"   ❌ AgentCore CLI fails with file uploads")
            print(f"   🔧 Problem is likely in file upload handling")
        elif not result1 and not result2:
            print(f"\n🚨 ISSUE IDENTIFIED:")
            print(f"   ❌ AgentCore CLI not working at all")
            print(f"   🔧 Problem is with AgentCore setup or path")
        elif result1 and result2:
            print(f"\n✅ AgentCore CLI working correctly")
            print(f"   🔧 Problem might be in frontend API route")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        import os
        if os.path.exists(test_file_path):
            os.remove(test_file_path)

def test_agentcore_command(payload, test_name):
    """Test a specific AgentCore command."""
    try:
        agent_dir = "/Users/pingaws/Documents/Kiro/HealthcareAgent/smart-allergen-cartoonizer/agents/patient-agent"
        payload_json = json.dumps(payload)
        
        print(f"   Payload size: {len(payload_json)} characters")
        
        # Use a more robust command execution
        command = ["agentcore", "invoke", payload_json]
        
        print(f"   Executing command in {agent_dir}...")
        start_time = time.time()
        
        result = subprocess.run(
            command,
            cwd=agent_dir,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        processing_time = time.time() - start_time
        print(f"   Processing time: {processing_time:.2f} seconds")
        print(f"   Return code: {result.returncode}")
        
        if result.returncode == 0:
            print(f"   ✅ {test_name} succeeded")
            
            # Check for unique markers in the response
            if 'file_upload' in payload:
                # Look for file-specific content
                timestamp = payload['session_id'].split('_')[-1]
                unique_marker = f"CLI_TEST_{timestamp}"
                
                if unique_marker in result.stdout:
                    print(f"   ✅ Unique marker found in response")
                    return True
                else:
                    print(f"   ❌ Unique marker NOT found in response")
                    print(f"   Response preview: {result.stdout[:200]}...")
                    return False
            else:
                # For simple messages, just check if we got a response
                if len(result.stdout.strip()) > 50:
                    print(f"   ✅ Got substantial response")
                    return True
                else:
                    print(f"   ❌ Response too short or empty")
                    return False
        else:
            print(f"   ❌ {test_name} failed")
            print(f"   STDOUT: {result.stdout[:200]}...")
            print(f"   STDERR: {result.stderr[:200]}...")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"   ❌ {test_name} timed out")
        return False
    except Exception as e:
        print(f"   ❌ {test_name} error: {e}")
        return False

if __name__ == "__main__":
    debug_agentcore_cli_direct()
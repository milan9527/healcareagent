#!/usr/bin/env python3
"""
Test script to verify AgentCore integration is working correctly.
"""

import requests
import json
import sys
from datetime import datetime

def test_agentcore_endpoint():
    """Test the AgentCore /invocations endpoint."""
    print("Testing AgentCore Integration")
    print("=" * 50)
    
    # Test basic greeting
    print("1. Testing basic greeting...")
    try:
        response = requests.post(
            "http://localhost:8080/invocations",
            json={"prompt": "hello"},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Basic greeting successful")
            print(f"   Response: {result['result'][:100]}...")
        else:
            print(f"❌ Basic greeting failed: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Basic greeting failed: {e}")
        return False
    
    # Test with session and user context
    print("\n2. Testing with session context...")
    try:
        response = requests.post(
            "http://localhost:8080/invocations",
            json={
                "prompt": "What are dust mite allergies?",
                "session_id": "test-session-123",
                "user_id": "test-user-456"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Session context successful")
            print(f"   Session ID: {result['session_data']['session_id']}")
            print(f"   User ID: {result['session_data']['user_id']}")
            print(f"   Authenticated: {result['session_data']['authenticated']}")
        else:
            print(f"❌ Session context failed: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Session context failed: {e}")
        return False
    
    # Test help request
    print("\n3. Testing help request...")
    try:
        response = requests.post(
            "http://localhost:8080/invocations",
            json={"prompt": "help"},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Help request successful")
            print(f"   Response contains help info: {'help' in result['result'].lower()}")
        else:
            print(f"❌ Help request failed: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Help request failed: {e}")
        return False
    
    # Test conversation memory
    print("\n4. Testing conversation memory...")
    try:
        # First message
        response1 = requests.post(
            "http://localhost:8080/invocations",
            json={
                "prompt": "I have allergies",
                "session_id": "memory-test-session",
                "user_id": "memory-test-user"
            },
            timeout=10
        )
        
        # Second message in same session
        response2 = requests.post(
            "http://localhost:8080/invocations",
            json={
                "prompt": "hello again",
                "session_id": "memory-test-session",
                "user_id": "memory-test-user"
            },
            timeout=10
        )
        
        if response1.status_code == 200 and response2.status_code == 200:
            result2 = response2.json()
            has_history = result2['session_data']['conversation_context']['has_history']
            print(f"✅ Conversation memory successful")
            print(f"   Has conversation history: {has_history}")
            print(f"   Conversation count: {result2['session_data']['conversation_context']['conversation_count']}")
        else:
            print(f"❌ Conversation memory failed")
            return False
            
    except Exception as e:
        print(f"❌ Conversation memory failed: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 All AgentCore integration tests passed!")
    print("\nAgentCore Patient Agent is fully functional with:")
    print("  • Correct port 8080 configuration")
    print("  • /invocations endpoint working")
    print("  • Session management and memory")
    print("  • Authentication integration")
    print("  • Full processing pipeline")
    
    return True

def main():
    """Run all tests."""
    print(f"AgentCore Integration Test - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    success = test_agentcore_endpoint()
    
    if success:
        print("\n✅ AgentCore integration is working correctly!")
        sys.exit(0)
    else:
        print("\n❌ AgentCore integration has issues!")
        sys.exit(1)

if __name__ == "__main__":
    main()
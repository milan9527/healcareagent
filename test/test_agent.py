"""
Test script for the patient agent functionality.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import json
from datetime import datetime


def test_agent_basic_functionality():
    """Test basic agent functionality without AgentCore runtime."""
    print("Testing Patient Agent Basic Functionality...")
    print("=" * 50)
    
    try:
        # Import the agent main module
        sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'agents', 'patient-agent', 'src'))
        import main
        
        # Test basic payload processing
        test_payloads = [
            {
                "prompt": "hello",
                "session_id": "test_session_123",
                "user_id": "test_user_123"
            },
            {
                "prompt": "help",
                "session_id": "test_session_123", 
                "user_id": "test_user_123"
            },
            {
                "prompt": "What can you do?",
                "session_id": "test_session_123",
                "user_id": "test_user_123"
            },
            {
                "prompt": "upload report",
                "session_id": "test_session_123",
                "user_id": "test_user_123",
                "file_upload": {
                    "filename": "test_report.pdf",
                    "file_type": "PDF"
                }
            }
        ]
        
        # Mock context object
        class MockContext:
            def __init__(self):
                self.session_id = "test_session_123"
        
        context = MockContext()
        
        for i, payload in enumerate(test_payloads, 1):
            print(f"\nTest {i}: {payload['prompt']}")
            
            # Call the invoke function directly
            response = main.invoke(payload, context)
            
            # Validate response structure
            assert "result" in response, "Response missing 'result' field"
            assert "session_data" in response, "Response missing 'session_data' field"
            assert isinstance(response["result"], str), "Result should be a string"
            
            print(f"✅ Response: {response['result'][:100]}...")
        
        print("\n" + "=" * 50)
        print("🎉 All agent tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Agent test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_agent_health_check():
    """Test agent health check functionality."""
    print("\nTesting Agent Health Check...")
    print("-" * 30)
    
    try:
        sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'agents', 'patient-agent', 'src'))
        import main
        
        # Test health check
        health_response = main.health_check()
        
        assert "status" in health_response, "Health check missing 'status' field"
        assert health_response["status"] == "healthy", "Health check should return 'healthy'"
        assert "service" in health_response, "Health check missing 'service' field"
        
        print("✅ Health check passed")
        return True
        
    except Exception as e:
        print(f"❌ Health check test failed: {str(e)}")
        return False


if __name__ == "__main__":
    success1 = test_agent_basic_functionality()
    success2 = test_agent_health_check()
    
    if success1 and success2:
        print("\n🎉 All agent tests completed successfully!")
    else:
        print("\n💥 Some agent tests failed!")
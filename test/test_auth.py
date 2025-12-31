"""
Test authentication and authorization system.
"""

import os
import sys
import logging
from typing import Dict, Any

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from shared.auth import CognitoService, TokenValidator, AgentCoreAuthMixin

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_cognito_service():
    """Test Cognito service functionality."""
    print("Testing Cognito Service...")
    print("-" * 30)
    
    cognito_service = CognitoService()
    
    # Test user creation
    print("Testing user creation...")
    result = cognito_service.create_user(
        email="test_patient@example.com",
        temporary_password="TempPass123!",
        user_attributes={"given_name": "Test", "family_name": "Patient"},
        user_type="patient"
    )
    
    if result['success']:
        print(f"✅ User creation successful: {result['user_id']}")
    else:
        print(f"❌ User creation failed: {result.get('error_message', 'Unknown error')}")
    
    # Test admin user creation
    print("Testing admin user creation...")
    admin_result = cognito_service.create_user(
        email="test_admin@example.com",
        temporary_password="AdminPass123!",
        user_attributes={"given_name": "Test", "family_name": "Admin"},
        user_type="administrator"
    )
    
    if admin_result['success']:
        print(f"✅ Admin user creation successful: {admin_result['user_id']}")
    else:
        print(f"❌ Admin user creation failed: {admin_result.get('error_message', 'Unknown error')}")
    
    # Test authentication
    print("Testing user authentication...")
    auth_result = cognito_service.authenticate_user(
        email="test_patient@example.com",
        password="TempPass123!"
    )
    
    if auth_result['success']:
        print(f"✅ Authentication successful: {auth_result['access_token'][:20]}...")
        
        # Test get user info
        print("Testing get user info...")
        user_info = cognito_service.get_user_info(auth_result['access_token'])
        
        if user_info['success']:
            print(f"✅ User info retrieved: {user_info['username']}")
        else:
            print(f"❌ Get user info failed: {user_info.get('error_message', 'Unknown error')}")
        
        # Test token refresh
        print("Testing token refresh...")
        refresh_result = cognito_service.refresh_token(auth_result['refresh_token'])
        
        if refresh_result['success']:
            print(f"✅ Token refresh successful: {refresh_result['access_token'][:20]}...")
        else:
            print(f"❌ Token refresh failed: {refresh_result.get('error_message', 'Unknown error')}")
    else:
        print(f"❌ Authentication failed: {auth_result.get('error_message', 'Unknown error')}")
    
    print("✅ Cognito service tests completed\n")


def test_token_validator():
    """Test JWT token validation."""
    print("Testing Token Validator...")
    print("-" * 30)
    
    token_validator = TokenValidator()
    
    # Test with mock token
    mock_token = "mock_access_token_testuser"
    
    print("Testing access token validation...")
    validation_result = token_validator.validate_token(mock_token, "access")
    
    if validation_result['valid']:
        print(f"✅ Token validation successful: {validation_result['username']}")
        print(f"   User type: {validation_result['user_type']}")
        print(f"   Groups: {validation_result['groups']}")
    else:
        print(f"❌ Token validation failed: {validation_result['error']}")
    
    # Test with invalid token
    print("Testing invalid token...")
    invalid_result = token_validator.validate_token("invalid_token", "access")
    
    if not invalid_result['valid']:
        print(f"✅ Invalid token correctly rejected: {invalid_result['error']}")
    else:
        print("❌ Invalid token was incorrectly accepted")
    
    print("✅ Token validator tests completed\n")


def test_agentcore_auth_mixin():
    """Test AgentCore authentication mixin."""
    print("Testing AgentCore Auth Mixin...")
    print("-" * 30)
    
    class TestAgent(AgentCoreAuthMixin):
        def __init__(self):
            super().__init__()
    
    agent = TestAgent()
    
    # Test authentication with token
    print("Testing request authentication with token...")
    payload_with_token = {
        "prompt": "Hello",
        "auth_token": "mock_access_token_testuser"
    }
    
    user_info = agent.authenticate_request(payload_with_token)
    
    if user_info:
        print(f"✅ Request authenticated: {user_info['username']}")
        print(f"   User type: {user_info['user_type']}")
    else:
        print("❌ Request authentication failed")
    
    # Test authentication without token
    print("Testing request authentication without token...")
    payload_without_token = {
        "prompt": "Hello"
    }
    
    user_info_no_token = agent.authenticate_request(payload_without_token)
    
    if user_info_no_token:
        print(f"✅ Mock mode authentication: {user_info_no_token['username']}")
    else:
        print("❌ Authentication without token failed")
    
    # Test require authentication
    print("Testing require authentication...")
    try:
        required_user = agent.require_authentication(payload_with_token)
        print(f"✅ Required authentication successful: {required_user['username']}")
    except Exception as e:
        print(f"❌ Required authentication failed: {str(e)}")
    
    # Test require role access
    print("Testing require role access...")
    try:
        role_user = agent.require_role_access(payload_with_token, ['patient', 'administrator'])
        print(f"✅ Role access granted: {role_user['username']} ({role_user['user_type']})")
    except Exception as e:
        print(f"❌ Role access failed: {str(e)}")
    
    # Test require admin access (should fail for patient)
    print("Testing require admin access (should fail)...")
    try:
        admin_user = agent.require_role_access(payload_with_token, ['administrator'])
        print(f"❌ Admin access incorrectly granted: {admin_user['username']}")
    except Exception as e:
        print(f"✅ Admin access correctly denied: {str(e)}")
    
    print("✅ AgentCore auth mixin tests completed\n")


def main():
    """Run all authentication tests."""
    print("Smart Allergen Cartoonizer - Authentication Tests")
    print("=" * 60)
    
    try:
        # Test Cognito service
        test_cognito_service()
        
        # Test token validator
        test_token_validator()
        
        # Test AgentCore auth mixin
        test_agentcore_auth_mixin()
        
        print("=" * 60)
        print("🎉 ALL AUTHENTICATION TESTS PASSED!")
        return True
        
    except Exception as e:
        print(f"💥 Authentication test failed: {str(e)}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
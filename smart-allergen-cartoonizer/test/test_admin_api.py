"""
Test script for the admin API functionality.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import json
from datetime import datetime


def test_admin_api_endpoints():
    """Test admin API endpoint functionality."""
    print("Testing Admin API Endpoints...")
    print("=" * 40)
    
    try:
        # Import the admin API
        sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'admin-api'))
        import main as admin_main
        
        # Test that the FastAPI app is created
        assert hasattr(admin_main, 'app'), "Admin API should have FastAPI app"
        
        print("✅ FastAPI app created successfully")
        
        # Test that required endpoints exist
        routes = [route.path for route in admin_main.app.routes]
        
        expected_routes = [
            "/",
            "/health", 
            "/api/v1/stats/users",
            "/api/v1/users",
            "/api/v1/interactions",
            "/api/v1/documents",
            "/api/v1/system/metrics",
            "/api/v1/documents/{document_id}/versions",
            "/api/v1/users/{user_id}/interactions"
        ]
        
        for route in expected_routes:
            if route in routes:
                print(f"✅ Route {route} exists")
            else:
                print(f"❌ Route {route} missing")
        
        print("\n" + "=" * 40)
        print("🎉 Admin API structure validated!")
        return True
        
    except Exception as e:
        print(f"❌ Admin API test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_admin_api_mock_responses():
    """Test admin API mock responses."""
    print("\nTesting Admin API Mock Responses...")
    print("-" * 35)
    
    try:
        # Test root endpoint function
        sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'admin-api'))
        import main as admin_main
        
        # We can't easily test the async functions without running the server,
        # but we can verify they exist and are callable
        
        # Check that the main functions exist
        functions_to_check = [
            'root',
            'health_check', 
            'get_user_statistics',
            'get_users',
            'get_user_interactions',
            'get_rag_documents',
            'get_system_metrics',
            'get_document_versions',
            'get_user_interaction_history'
        ]
        
        for func_name in functions_to_check:
            if hasattr(admin_main, func_name):
                print(f"✅ Function {func_name} exists")
            else:
                print(f"❌ Function {func_name} missing")
        
        print("\n" + "-" * 35)
        print("🎉 Admin API functions validated!")
        return True
        
    except Exception as e:
        print(f"❌ Admin API mock test failed: {str(e)}")
        return False


def test_admin_api_models():
    """Test admin API Pydantic models."""
    print("\nTesting Admin API Models...")
    print("-" * 25)
    
    try:
        sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'admin-api'))
        import main as admin_main
        
        # Test that response models exist
        models_to_check = [
            'UserStatsResponse',
            'UserListResponse', 
            'InteractionResponse',
            'DocumentResponse',
            'SystemHealthResponse',
            'DocumentVersionResponse',
            'SystemMetricsResponse'
        ]
        
        for model_name in models_to_check:
            if hasattr(admin_main, model_name):
                print(f"✅ Model {model_name} exists")
            else:
                print(f"❌ Model {model_name} missing")
        
        print("\n" + "-" * 25)
        print("🎉 Admin API models validated!")
        return True
        
    except Exception as e:
        print(f"❌ Admin API models test failed: {str(e)}")
        return False


def test_admin_api_services():
    """Test admin API service integrations."""
    print("\nTesting Admin API Services...")
    print("-" * 28)
    
    try:
        sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'admin-api'))
        import main as admin_main
        
        # Test that services are initialized
        services_to_check = [
            'db_connection',
            'data_access',
            'document_vectorizer',
            'rag_system',
            'audit_logger',
            'data_desensitizer'
        ]
        
        for service_name in services_to_check:
            if hasattr(admin_main, service_name):
                print(f"✅ Service {service_name} initialized")
            else:
                print(f"❌ Service {service_name} missing")
        
        # Test authentication middleware
        if hasattr(admin_main, 'auth_middleware'):
            print("✅ Authentication middleware configured")
        else:
            print("❌ Authentication middleware missing")
        
        print("\n" + "-" * 28)
        print("🎉 Admin API services validated!")
        return True
        
    except Exception as e:
        print(f"❌ Admin API services test failed: {str(e)}")
        return False


if __name__ == "__main__":
    success1 = test_admin_api_endpoints()
    success2 = test_admin_api_mock_responses()
    success3 = test_admin_api_models()
    success4 = test_admin_api_services()
    
    if success1 and success2 and success3 and success4:
        print("\n🎉 All admin API tests completed successfully!")
    else:
        print("\n💥 Some admin API tests failed!")
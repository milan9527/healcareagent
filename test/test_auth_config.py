#!/usr/bin/env python3

import requests
import json

def test_frontend_auth_config():
    """Test if the frontend is properly configured with authentication"""
    
    frontend_url = "http://sac-prod-alb-959894510.us-west-2.elb.amazonaws.com"
    
    print("🔍 Testing frontend authentication configuration...")
    print(f"Frontend URL: {frontend_url}")
    
    try:
        # Test if the frontend is accessible
        response = requests.get(frontend_url, timeout=10)
        print(f"✅ Frontend accessible: {response.status_code}")
        
        # Check if the page contains authentication elements
        content = response.text
        
        # Look for authentication-related content
        auth_indicators = [
            "Sign In",
            "Sign Up", 
            "NEXT_PUBLIC_COGNITO",
            "aws-amplify",
            "AuthProvider"
        ]
        
        found_indicators = []
        for indicator in auth_indicators:
            if indicator in content:
                found_indicators.append(indicator)
        
        print(f"✅ Found auth indicators: {found_indicators}")
        
        # Check for specific error messages
        error_indicators = [
            "Auth UserPool not configured",
            "Missing Cognito configuration",
            "Failed to configure Amplify"
        ]
        
        found_errors = []
        for error in error_indicators:
            if error in content:
                found_errors.append(error)
        
        if found_errors:
            print(f"❌ Found auth errors: {found_errors}")
        else:
            print("✅ No auth configuration errors found in page content")
            
        # Test the health endpoint
        health_response = requests.get(f"{frontend_url}/api/health", timeout=5)
        print(f"✅ Health endpoint: {health_response.status_code}")
        
        if health_response.status_code == 200:
            health_data = health_response.json()
            print(f"Health data: {health_data}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error accessing frontend: {e}")
        return False
    
    return True

if __name__ == "__main__":
    test_frontend_auth_config()

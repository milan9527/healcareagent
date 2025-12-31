#!/usr/bin/env python3

import requests
import json
import re

def test_frontend_env_vars():
    """Test if environment variables are properly exposed in the frontend"""
    
    frontend_url = "http://sac-prod-alb-959894510.us-west-2.elb.amazonaws.com"
    
    print("🔍 Testing frontend environment variable exposure...")
    
    try:
        # Get the main page
        response = requests.get(frontend_url, timeout=10)
        content = response.text
        
        # Look for Next.js runtime config or environment variables in the HTML
        # Check for script tags that might contain the config
        script_pattern = r'<script[^>]*>(.*?)</script>'
        scripts = re.findall(script_pattern, content, re.DOTALL)
        
        env_vars_found = []
        for script in scripts:
            if 'NEXT_PUBLIC_COGNITO' in script:
                env_vars_found.append("Found COGNITO config in script")
            if 'userPoolId' in script:
                env_vars_found.append("Found userPoolId in script")
            if 'userPoolClientId' in script:
                env_vars_found.append("Found userPoolClientId in script")
        
        if env_vars_found:
            print("✅ Environment variables found in scripts:")
            for var in env_vars_found:
                print(f"  - {var}")
        else:
            print("❌ No environment variables found in page scripts")
            
        # Check if there's a _next/static directory with build info
        try:
            build_manifest_response = requests.get(f"{frontend_url}/_next/static/chunks/webpack.js", timeout=5)
            if build_manifest_response.status_code == 200:
                print("✅ Build artifacts accessible")
            else:
                print(f"⚠️  Build artifacts not accessible: {build_manifest_response.status_code}")
        except:
            print("⚠️  Could not access build artifacts")
            
        # Try to access a page that might show environment info
        try:
            # Check if there's any debug info in the console by looking for common patterns
            if 'Mock mode enabled' in content:
                print("⚠️  Application is running in mock mode")
            elif 'Configuring Amplify' in content:
                print("✅ Amplify configuration code found")
            else:
                print("ℹ️  No obvious configuration debug info in page source")
                
        except Exception as e:
            print(f"⚠️  Error checking configuration: {e}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error accessing frontend: {e}")
        return False
    
    return True

if __name__ == "__main__":
    test_frontend_env_vars()

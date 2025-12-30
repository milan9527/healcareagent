#!/usr/bin/env python3
"""
Test script to verify CORS fix for frontend-backend connection
"""

import requests
import json
import sys
import time

def test_cors_connection():
    """Test that AgentCore accepts requests with CORS headers from frontend."""
    
    print("🧪 Testing CORS Fix for Frontend Connection")
    print("=" * 60)
    
    base_url = "http://localhost:8080"
    frontend_origin = "http://localhost:3000"
    
    # Test 1: OPTIONS preflight request
    print("\n1️⃣ Testing OPTIONS preflight request...")
    try:
        response = requests.options(
            f"{base_url}/invocations",
            headers={
                "Origin": frontend_origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type"
            }
        )
        
        print(f"   Status: {response.status_code}")
        print(f"   CORS Origin: {response.headers.get('access-control-allow-origin', 'NOT SET')}")
        print(f"   CORS Methods: {response.headers.get('access-control-allow-methods', 'NOT SET')}")
        print(f"   CORS Headers: {response.headers.get('access-control-allow-headers', 'NOT SET')}")
        print(f"   CORS Credentials: {response.headers.get('access-control-allow-credentials', 'NOT SET')}")
        
        if response.status_code == 200 and response.headers.get('access-control-allow-origin') == frontend_origin:
            print("   ✅ OPTIONS preflight request successful")
        else:
            print("   ❌ OPTIONS preflight request failed")
            return False
            
    except Exception as e:
        print(f"   ❌ OPTIONS request failed: {str(e)}")
        return False
    
    # Test 2: POST request with Origin header
    print("\n2️⃣ Testing POST request with CORS headers...")
    try:
        payload = {
            "prompt": "hello from CORS test",
            "session_id": "cors_test_session",
            "user_id": "cors_test_user"
        }
        
        response = requests.post(
            f"{base_url}/invocations",
            headers={
                "Origin": frontend_origin,
                "Content-Type": "application/json"
            },
            json=payload
        )
        
        print(f"   Status: {response.status_code}")
        print(f"   CORS Origin: {response.headers.get('access-control-allow-origin', 'NOT SET')}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: {data.get('result', 'No result')[:100]}...")
            
            if response.headers.get('access-control-allow-origin') == frontend_origin:
                print("   ✅ POST request with CORS successful")
            else:
                print("   ❌ POST request missing CORS headers")
                return False
        else:
            print(f"   ❌ POST request failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ POST request failed: {str(e)}")
        return False
    
    # Test 3: Simulate file upload request
    print("\n3️⃣ Testing file upload simulation...")
    try:
        # Create a simple base64 encoded test file
        import base64
        test_content = b"Mock PDF content for testing"
        base64_content = base64.b64encode(test_content).decode('utf-8')
        
        payload = {
            "prompt": "Please analyze this test file",
            "session_id": "cors_file_test",
            "user_id": "cors_test_user",
            "file_upload": {
                "name": "test_report.pdf",
                "type": "application/pdf",
                "data": base64_content
            }
        }
        
        response = requests.post(
            f"{base_url}/invocations",
            headers={
                "Origin": frontend_origin,
                "Content-Type": "application/json"
            },
            json=payload
        )
        
        print(f"   Status: {response.status_code}")
        print(f"   CORS Origin: {response.headers.get('access-control-allow-origin', 'NOT SET')}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: {data.get('result', 'No result')[:100]}...")
            print("   ✅ File upload simulation successful")
        else:
            print(f"   ❌ File upload simulation failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ File upload simulation failed: {str(e)}")
        return False
    
    print("\n" + "=" * 60)
    print("🎉 All CORS tests passed! Frontend should now connect successfully.")
    print("\n📋 Next Steps:")
    print("   1. Open http://localhost:3000 in your browser")
    print("   2. Try uploading a file or sending a message")
    print("   3. Check browser developer console for any remaining errors")
    
    return True

def check_services():
    """Check if all required services are running."""
    
    print("🔍 Checking service availability...")
    
    services = [
        ("Patient Agent (AgentCore)", "http://localhost:8080/invocations"),
        ("Admin API", "http://localhost:8001/health"),
        ("Patient App", "http://localhost:3000"),
        ("Admin Dashboard", "http://localhost:3001")
    ]
    
    all_running = True
    
    for name, url in services:
        try:
            if "localhost:3000" in url or "localhost:3001" in url:
                # For frontend services, just check if port is open
                import socket
                port = int(url.split(':')[-1])
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex(('localhost', port))
                sock.close()
                
                if result == 0:
                    print(f"   ✅ {name}: Running")
                else:
                    print(f"   ❌ {name}: Not running")
                    all_running = False
            else:
                # For backend services, make appropriate HTTP request
                if "/invocations" in url:
                    # AgentCore endpoint only accepts POST
                    response = requests.post(url, json={"prompt": "health check"}, timeout=5)
                else:
                    response = requests.get(url, timeout=5)
                    
                if response.status_code == 200:
                    print(f"   ✅ {name}: Running")
                else:
                    print(f"   ❌ {name}: HTTP {response.status_code}")
                    all_running = False
        except Exception as e:
            print(f"   ❌ {name}: {str(e)}")
            all_running = False
    
    return all_running

if __name__ == "__main__":
    print("Smart Allergen Cartoonizer - CORS Fix Verification")
    print("=" * 60)
    
    # Check if services are running
    if not check_services():
        print("\n❌ Some services are not running. Please start them first:")
        print("   python start_local_dev.py")
        sys.exit(1)
    
    # Wait a moment for services to be ready
    print("\n⏳ Waiting for services to be ready...")
    time.sleep(2)
    
    # Run CORS tests
    if test_cors_connection():
        print("\n✅ CORS fix verification completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ CORS fix verification failed!")
        sys.exit(1)
#!/usr/bin/env python3
"""
Debug script for admin dashboard frontend connection issues.
Tests the API endpoints and provides debugging information.
"""

import requests
import json
from datetime import datetime

def test_admin_api_endpoints():
    """Test all admin API endpoints that the dashboard uses."""
    
    base_url = "http://localhost:8001"
    
    endpoints = [
        "/health",
        "/api/v1/stats/users", 
        "/api/v1/system/metrics"
    ]
    
    print("🔍 Testing Admin API Endpoints")
    print("=" * 50)
    
    for endpoint in endpoints:
        try:
            url = f"{base_url}{endpoint}"
            print(f"\n📡 Testing: {url}")
            
            response = requests.get(url, timeout=10)
            
            print(f"   Status Code: {response.status_code}")
            print(f"   Content-Type: {response.headers.get('content-type', 'N/A')}")
            print(f"   Response Size: {len(response.content)} bytes")
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"   ✅ JSON Valid: {len(data)} keys")
                    if endpoint == "/api/v1/stats/users":
                        print(f"   📊 Total Users: {data.get('total_users', 'N/A')}")
                    elif endpoint == "/health":
                        print(f"   🏥 Status: {data.get('status', 'N/A')}")
                    elif endpoint == "/api/v1/system/metrics":
                        print(f"   💻 CPU Usage: {data.get('cpu_usage', 'N/A')}%")
                except json.JSONDecodeError as e:
                    print(f"   ❌ JSON Error: {e}")
                    print(f"   Raw Response: {response.text[:200]}...")
            else:
                print(f"   ❌ HTTP Error: {response.status_code}")
                print(f"   Error Response: {response.text[:200]}...")
                
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Connection Error: {e}")
    
    print("\n" + "=" * 50)

def test_cors_headers():
    """Test CORS headers for frontend compatibility."""
    
    print("\n🌐 Testing CORS Headers")
    print("=" * 50)
    
    try:
        # Test OPTIONS request (preflight)
        response = requests.options(
            "http://localhost:8001/api/v1/stats/users",
            headers={
                "Origin": "http://localhost:3001",
                "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Headers": "Content-Type"
            },
            timeout=10
        )
        
        print(f"OPTIONS Status: {response.status_code}")
        print("CORS Headers:")
        cors_headers = {k: v for k, v in response.headers.items() if 'access-control' in k.lower()}
        for header, value in cors_headers.items():
            print(f"  {header}: {value}")
            
        if not cors_headers:
            print("  ❌ No CORS headers found!")
        else:
            print("  ✅ CORS headers present")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ CORS Test Error: {e}")

def test_frontend_api_call():
    """Simulate the exact API call the frontend makes."""
    
    print("\n🎯 Simulating Frontend API Call")
    print("=" * 50)
    
    try:
        # Simulate the exact request the frontend dashboard makes
        headers = {
            "Content-Type": "application/json",
            "Authorization": "Bearer mock-admin-token",
            "Origin": "http://localhost:3001"
        }
        
        urls = [
            "http://localhost:8001/api/v1/stats/users",
            "http://localhost:8001/health", 
            "http://localhost:8001/api/v1/system/metrics"
        ]
        
        for url in urls:
            print(f"\n📱 Frontend-style request to: {url}")
            response = requests.get(url, headers=headers, timeout=30)
            
            print(f"   Status: {response.status_code}")
            print(f"   Time: {response.elapsed.total_seconds():.2f}s")
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Success: {len(str(data))} chars")
            else:
                print(f"   ❌ Error: {response.text[:100]}...")
                
    except Exception as e:
        print(f"❌ Frontend simulation error: {e}")

def check_service_connectivity():
    """Check if all services are reachable."""
    
    print("\n🔗 Service Connectivity Check")
    print("=" * 50)
    
    services = {
        "Admin API": "http://localhost:8001",
        "Admin Dashboard": "http://localhost:3001", 
        "Patient App": "http://localhost:3000",
        "Patient Agent": "http://localhost:8080"
    }
    
    for name, url in services.items():
        try:
            response = requests.get(url, timeout=5)
            print(f"✅ {name}: {response.status_code} ({url})")
        except requests.exceptions.RequestException as e:
            print(f"❌ {name}: {e} ({url})")

if __name__ == "__main__":
    print(f"🚀 Admin Dashboard Debug Script")
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    check_service_connectivity()
    test_admin_api_endpoints()
    test_cors_headers()
    test_frontend_api_call()
    
    print("\n" + "=" * 50)
    print("🎯 Debug Summary:")
    print("1. Check if all API endpoints return valid JSON")
    print("2. Verify CORS headers are present")
    print("3. Test frontend-style requests work")
    print("4. If all pass, the issue is likely in the frontend code")
    print("5. Check browser console for JavaScript errors")
    print("=" * 50)
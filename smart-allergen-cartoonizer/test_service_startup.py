#!/usr/bin/env python3
"""
Test script to verify all services are running correctly
"""

import requests
import time
import sys

def test_service(name, url, expected_status=200):
    """Test if a service is responding"""
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == expected_status:
            print(f"✅ {name}: {url} - Status {response.status_code}")
            return True
        else:
            print(f"❌ {name}: {url} - Status {response.status_code} (expected {expected_status})")
            return False
    except Exception as e:
        print(f"❌ {name}: {url} - Error: {e}")
        return False

def test_agentcore_integration():
    """Test AgentCore integration"""
    try:
        # Test the AgentCore API endpoint
        response = requests.get("http://localhost:3000/api/agentcore", timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get('agent') == 'smart-allergen-cartoonizer':
                print("✅ AgentCore Integration: API endpoint responding correctly")
                return True
        print(f"❌ AgentCore Integration: Unexpected response - {response.status_code}")
        return False
    except Exception as e:
        print(f"❌ AgentCore Integration: Error - {e}")
        return False

def main():
    """Main test function"""
    print("🧪 Testing Smart Allergen Cartoonizer Services")
    print("=" * 50)
    
    services = [
        ("Patient Frontend (AgentCore)", "http://localhost:3000"),
        ("Admin Dashboard", "http://localhost:3001"),
    ]
    
    results = []
    
    # Test main services
    for name, url in services:
        results.append(test_service(name, url))
    
    # Test AgentCore integration
    results.append(test_agentcore_integration())
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    
    required_services = sum(results)
    total_required = len(results)
    
    if required_services == total_required:
        print(f"🎉 All {total_required} required services are working correctly!")
        print("🌐 Patient Frontend:  http://localhost:3000")
        print("🔧 Admin Dashboard:   http://localhost:3001")
        print("\n✨ The Smart Allergen Cartoonizer is ready to use!")
        print("💡 Note: Port 8080 is reserved for AgentCore local invocation testing")
        return True
    else:
        print(f"❌ Only {required_services}/{total_required} required services are working")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
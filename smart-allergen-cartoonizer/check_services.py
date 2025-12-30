#!/usr/bin/env python3
"""
Check the status of all Smart Allergen Cartoonizer services.
"""

import requests
import sys
from datetime import datetime

def check_service(name, url, expected_status=200):
    """Check if a service is responding."""
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == expected_status:
            print(f"✅ {name}: Running ({url})")
            return True
        else:
            print(f"❌ {name}: HTTP {response.status_code} ({url})")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ {name}: Not responding ({url}) - {str(e)}")
        return False

def main():
    """Check all services."""
    print("Smart Allergen Cartoonizer - Service Status Check")
    print("=" * 60)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    services = [
        ("Patient Agent (AgentCore)", "http://localhost:8080", 404),  # AgentCore returns 404 for root
        ("Admin API", "http://localhost:8001", 200),
        ("Admin API Health", "http://localhost:8001/health", 200),
        ("Patient App (Frontend)", "http://localhost:3000", 200),
        ("Admin Dashboard (Frontend)", "http://localhost:3001", 200),
    ]
    
    all_healthy = True
    
    for name, url, expected_status in services:
        if not check_service(name, url, expected_status):
            all_healthy = False
    
    print()
    if all_healthy:
        print("🎉 All services are running successfully!")
        print()
        print("Available endpoints:")
        print("  • Patient App: http://localhost:3000")
        print("  • Admin Dashboard: http://localhost:3001")
        print("  • Admin API: http://localhost:8001")
        print("  • Admin API Docs: http://localhost:8001/docs")
        print("  • Patient Agent: http://localhost:8080 (AgentCore)")
    else:
        print("⚠️  Some services are not responding properly.")
        print("Run 'python start_local_dev.py' to start backend services.")
        print("Run 'npm run dev' in frontend directories to start frontend apps.")
        sys.exit(1)

if __name__ == "__main__":
    main()
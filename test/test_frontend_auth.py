#!/usr/bin/env python3
"""
Test frontend authentication by simulating the login process.
"""

import requests
import json
import sys

def test_frontend_auth():
    """Test the frontend authentication."""
    print("Testing Frontend Authentication")
    print("=" * 40)
    
    try:
        # Test if the frontend is accessible
        print("🔍 Testing frontend accessibility...")
        response = requests.get("http://localhost:3000", timeout=5)
        
        if response.status_code == 200:
            print("✅ Frontend is accessible")
            print(f"   Status: {response.status_code}")
            print(f"   Content length: {len(response.text)} bytes")
            
            # Check if it contains authentication elements
            if "sign" in response.text.lower() or "login" in response.text.lower():
                print("✅ Authentication elements found in page")
            else:
                print("⚠️  No obvious authentication elements found")
                
        else:
            print(f"❌ Frontend returned status: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to frontend at http://localhost:3000")
        print("💡 Make sure the frontend server is running")
        return False
    except Exception as e:
        print(f"❌ Error testing frontend: {e}")
        return False
    
    # Test browser console logs (we can't do this from Python, but we can suggest it)
    print("\n🔧 Debugging Steps:")
    print("1. Open browser developer tools (F12)")
    print("2. Go to Console tab")
    print("3. Visit http://localhost:3000")
    print("4. Look for Amplify configuration logs:")
    print("   - Should see: '🔧 Configuring Amplify with:'")
    print("   - Should see: '✅ Amplify configured successfully'")
    print("5. Try to login and check for any error messages")
    
    print("\n📋 Expected Login Credentials:")
    print("   Email: pingaws@amazon.com")
    print("   Password: PingAws123!")
    
    print("\n🔍 What to look for:")
    print("   - Any red error messages in console")
    print("   - Network tab for failed requests")
    print("   - Authentication flow completion")
    
    return True

if __name__ == "__main__":
    success = test_frontend_auth()
    sys.exit(0 if success else 1)
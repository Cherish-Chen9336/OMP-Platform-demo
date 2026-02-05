#!/usr/bin/env python3
"""
Test login functionality by simulating browser requests
"""
import requests
import json

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
FRONTEND_URL = "http://localhost:5666"

def test_login():
    """Test the complete login flow"""
    print("🧪 Testing Login Flow\n")
    print("=" * 60)
    
    # Test 1: Login
    print("\n1️⃣ Testing Login API...")
    login_url = f"{BASE_URL}/auth/login-json"
    login_data = {
        "email": "admin@omp.com",
        "password": "admin123"
    }
    
    try:
        response = requests.post(
            login_url,
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print("   ✅ Login successful!")
            data = response.json()
            access_token = data.get("access_token")
            print(f"   📝 Token: {access_token[:50]}...")
        else:
            print(f"   ❌ Login failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return None
    
    # Test 2: Get User Info
    print("\n2️⃣ Testing Get User Info...")
    me_url = f"{BASE_URL}/auth/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    try:
        response = requests.get(me_url, headers=headers)
        
        if response.status_code == 200:
            print("   ✅ User info retrieved!")
            user_data = response.json()
            print(f"   👤 Email: {user_data.get('email')}")
            print(f"   👤 Username: {user_data.get('username')}")
            print(f"   👤 Full Name: {user_data.get('full_name')}")
            print(f"   👤 Role: {user_data.get('role')}")
        else:
            print(f"   ❌ Failed: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 3: Get Access Codes
    print("\n3️⃣ Testing Get Access Codes...")
    codes_url = f"{BASE_URL}/auth/codes"
    
    try:
        response = requests.get(codes_url, headers=headers)
        
        if response.status_code == 200:
            print("   ✅ Access codes retrieved!")
            codes = response.json()
            print(f"   🔑 Codes: {codes}")
        else:
            print(f"   ❌ Failed: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 4: Check Frontend Accessibility
    print("\n4️⃣ Testing Frontend Accessibility...")
    try:
        response = requests.get(FRONTEND_URL, timeout=5)
        if response.status_code == 200:
            print(f"   ✅ Frontend is accessible at {FRONTEND_URL}")
        else:
            print(f"   ⚠️  Frontend returned status: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error accessing frontend: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("✨ Login Test Complete!")
    print("\n📋 Summary:")
    print(f"   Frontend URL: {FRONTEND_URL}")
    print(f"   Backend URL: {BASE_URL}")
    print(f"   Login Credentials:")
    print(f"      Email: admin@omp.com")
    print(f"      Password: admin123")
    print("\n🌐 Open your browser and navigate to:")
    print(f"   {FRONTEND_URL}")
    print("=" * 60)

if __name__ == "__main__":
    test_login()

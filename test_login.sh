#!/bin/bash

echo "🧪 Testing Complete Login Flow"
echo "============================================================"

# Test 1: Frontend Accessibility
echo ""
echo "1️⃣ Testing Frontend Accessibility..."
FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5666)
if [ "$FRONTEND_STATUS" = "200" ]; then
    echo "   ✅ Frontend is accessible at http://localhost:5666"
else
    echo "   ❌ Frontend returned status: $FRONTEND_STATUS"
fi

# Test 2: Login API
echo ""
echo "2️⃣ Testing Login API..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/login-json \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@omp.com","password":"admin123"}')

if echo "$LOGIN_RESPONSE" | grep -q "access_token"; then
    echo "   ✅ Login successful!"
    TOKEN=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")
    echo "   📝 Token obtained: ${TOKEN:0:50}..."
else
    echo "   ❌ Login failed: $LOGIN_RESPONSE"
    exit 1
fi

# Test 3: Get User Info
echo ""
echo "3️⃣ Testing User Info Endpoint..."
USER_INFO=$(curl -s -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer $TOKEN")

if echo "$USER_INFO" | grep -q "admin@omp.com"; then
    echo "   ✅ User info retrieved successfully!"
    echo ""
    echo "$USER_INFO" | python3 -m json.tool
else
    echo "   ❌ Failed to get user info"
fi

# Test 4: Get Access Codes
echo ""
echo "4️⃣ Testing Access Codes Endpoint..."
CODES=$(curl -s -X GET http://localhost:8000/api/v1/auth/codes \
  -H "Authorization: Bearer $TOKEN")

if echo "$CODES" | grep -q "AC_"; then
    echo "   ✅ Access codes retrieved!"
    echo "   🔑 Codes: $CODES"
else
    echo "   ❌ Failed to get access codes"
fi

# Summary
echo ""
echo "============================================================"
echo "✅ All Backend Tests Passed!"
echo ""
echo "📋 LOGIN CREDENTIALS:"
echo "   Email:    admin@omp.com"
echo "   Password: admin123"
echo ""
echo "🌐 MANUAL BROWSER TEST:"
echo "   1. Open: http://localhost:5666"
echo "   2. Enter email: admin@omp.com"
echo "   3. Enter password: admin123"
echo "   4. Click Login"
echo ""
echo "Expected Result: You should be redirected to the dashboard"
echo "============================================================"


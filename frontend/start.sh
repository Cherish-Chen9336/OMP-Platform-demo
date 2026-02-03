#!/bin/bash

# OMP Frontend Startup Script
# This script helps you start the Vue Vben Admin development server

set -e

echo "🚀 Starting OMP Frontend Development Server"
echo "============================================"
echo ""

# Check if pnpm is installed
if ! command -v pnpm &> /dev/null; then
    echo "⚠️  pnpm is not installed"
    echo ""
    echo "Installing pnpm globally..."
    echo "You may need to enter your password:"
    sudo npm install -g pnpm
    echo "✅ pnpm installed successfully"
    echo ""
fi

# Show pnpm version
echo "📦 pnpm version: $(pnpm --version)"
echo ""

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies (this may take 3-5 minutes)..."
    pnpm install
    echo "✅ Dependencies installed"
    echo ""
else
    echo "✅ Dependencies already installed"
    echo ""
fi

# Check if .env.development exists
if [ ! -f ".env.development" ]; then
    echo "⚠️  .env.development not found"
    echo "Creating environment file..."
    cat > .env.development << 'EOF'
# API Configuration
VITE_GLOB_API_URL=http://localhost:8000/api/v1
VITE_GLOB_API_URL_PREFIX=/

# App Configuration
VITE_GLOB_APP_TITLE=Operation Management Platform
VITE_GLOB_APP_SHORT_NAME=OMP

# Upload Configuration  
VITE_GLOB_UPLOAD_URL=/upload

# Development Settings
VITE_USE_MOCK=false
NODE_ENV=development
EOF
    echo "✅ Environment file created"
    echo ""
fi

echo "🎨 Starting development server..."
echo "================================"
echo ""
echo "Frontend will be available at: http://localhost:5173"
echo "Backend API should be at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the development server
pnpm dev

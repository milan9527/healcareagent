#!/bin/bash

# Test script for Docker builds of frontend applications
set -e

echo "Testing Docker builds for frontend applications..."

# Test patient app Docker build
echo "Building patient app Docker image..."
cd frontend/patient-app
docker build -t smart-allergen-patient-app:test .
echo "✅ Patient app Docker build successful"

# Test admin dashboard Docker build
echo "Building admin dashboard Docker image..."
cd ../admin-dashboard
docker build -t smart-allergen-admin-dashboard:test .
echo "✅ Admin dashboard Docker build successful"

cd ../..

echo "🎉 All Docker builds completed successfully!"
echo ""
echo "To test the containers locally:"
echo "docker run -p 3000:3000 smart-allergen-patient-app:test"
echo "docker run -p 3001:3001 smart-allergen-admin-dashboard:test"
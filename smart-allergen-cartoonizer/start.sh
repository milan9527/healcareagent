#!/bin/bash

# Simple start script for Smart Allergen Cartoonizer
# Starts frontend (port 3000) and admin console (port 3001)

echo "🚀 Starting Smart Allergen Cartoonizer Services"
echo "=============================================="

# Kill any existing processes on ports 3000 and 3001
echo "🔪 Stopping existing services..."

# Multiple attempts to kill processes
for i in {1..3}; do
    echo "🔄 Cleanup attempt $i/3..."
    
    # Kill processes by port
    lsof -ti :3000 | xargs kill -9 2>/dev/null || true
    lsof -ti :3001 | xargs kill -9 2>/dev/null || true
    
    # Kill any Next.js dev processes
    pkill -f "next dev" 2>/dev/null || true
    pkill -f "npm run dev" 2>/dev/null || true
    pkill -f "smart-allergen-cartoonizer" 2>/dev/null || true
    
    # Wait for processes to die
    sleep 2
    
    # Check if ports are free
    if ! lsof -ti :3000 >/dev/null 2>&1 && ! lsof -ti :3001 >/dev/null 2>&1; then
        echo "✅ All ports are now free"
        break
    fi
    
    if [ $i -eq 3 ]; then
        echo "⚠️  Some processes may still be running, but proceeding..."
    fi
done

# Start patient frontend on port 3000
echo "🌐 Starting Patient Frontend on port 3000..."
cd frontend/patient-app
npm run dev -- --port 3000 &
FRONTEND_PID=$!

# Start admin dashboard on port 3001  
echo "🔧 Starting Admin Dashboard on port 3001..."
cd ../admin-dashboard
npm run dev -- --port 3001 &
ADMIN_PID=$!

# Go back to root directory
cd ../..

echo ""
echo "✅ Services started successfully!"
echo "📱 Patient Frontend:  http://localhost:3000"
echo "🔧 Admin Dashboard:   http://localhost:3001"
echo ""
echo "Press Ctrl+C to stop all services"

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping services..."
    kill $FRONTEND_PID 2>/dev/null || true
    kill $ADMIN_PID 2>/dev/null || true
    lsof -ti :3000 | xargs kill -9 2>/dev/null || true
    lsof -ti :3001 | xargs kill -9 2>/dev/null || true
    echo "✅ All services stopped"
    exit 0
}

# Trap Ctrl+C
trap cleanup INT

# Wait for processes
wait
#!/bin/bash

# LiveKit Scalable Streaming - Development Startup Script
# This script starts all services for local development

set -e

echo "🚀 Starting LiveKit Scalable Streaming Platform"
echo "================================================"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 22+"
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.12+"
    exit 1
fi

echo "✅ Prerequisites check passed"
echo ""

# Start infrastructure (LiveKit pods, PostgreSQL, Redis)
echo "📦 Starting infrastructure (LiveKit pods, PostgreSQL, Redis)..."
docker-compose up -d

echo "⏳ Waiting for services to be healthy..."
sleep 10

# Check if services are running
if docker-compose ps | grep -q "Up"; then
    echo "✅ Infrastructure is running"
else
    echo "❌ Failed to start infrastructure"
    exit 1
fi

echo ""
echo "Services running:"
docker-compose ps
echo ""

# Setup and start backend
echo "🐍 Setting up backend..."
cd backend

if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install -q -r requirements.txt

echo "Running database migrations..."
alembic upgrade head

echo "Starting backend server..."
uvicorn app.main:app --host 0.0.0.0 --port 3001 --reload &
BACKEND_PID=$!

cd ..

# Setup and start frontend
echo ""
echo "⚛️  Setting up frontend..."
cd frontend

if [ ! -d "node_modules" ]; then
    echo "Installing Node.js dependencies..."
    npm install
fi

echo "Starting frontend development server..."
npm run dev &
FRONTEND_PID=$!

cd ..

echo ""
echo "================================================"
echo "✨ All services started successfully!"
echo "================================================"
echo ""
echo "📍 Access Points:"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:3001"
echo "   API Docs:  http://localhost:3001/docs"
echo ""
echo "🔌 LiveKit Pods:"
echo "   Pod 1:     ws://localhost:7880"
echo "   Pod 2:     ws://localhost:7890"
echo "   Pod 3:     ws://localhost:7900"
echo ""
echo "💾 Infrastructure:"
echo "   PostgreSQL: localhost:5432"
echo "   Redis:      localhost:6379"
echo ""
echo "📊 Quick Actions:"
echo "   View logs:      docker-compose logs -f"
echo "   Stop all:       ./stop-dev.sh"
echo "   View stats:     curl http://localhost:3001/api/stats/"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for user interrupt
trap cleanup INT

cleanup() {
    echo ""
    echo "🛑 Stopping services..."
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    docker-compose down
    echo "✅ All services stopped"
    exit 0
}

# Keep script running
wait


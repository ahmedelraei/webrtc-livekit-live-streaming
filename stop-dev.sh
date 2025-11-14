#!/bin/bash

# LiveKit Scalable Streaming - Stop Development Services

echo "🛑 Stopping LiveKit Scalable Streaming Platform"
echo "================================================"
echo ""

# Stop Docker services
echo "Stopping Docker services..."
docker-compose down

# Kill any running backend processes
echo "Stopping backend processes..."
pkill -f "uvicorn app.main:app" || true

# Kill any running frontend processes
echo "Stopping frontend processes..."
pkill -f "vite" || true

echo ""
echo "✅ All services stopped successfully"


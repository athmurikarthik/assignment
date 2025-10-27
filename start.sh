#!/bin/bash

echo "🚀 Starting Object Detection Microservice"
echo "=========================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p uploads outputs

# Build and start services
echo "🔨 Building and starting services..."
docker-compose up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check service health
echo "🔍 Checking service health..."

# Check AI Backend
if curl -s http://localhost:5000/health > /dev/null; then
    echo "✅ AI Backend is running on http://localhost:5000"
else
    echo "❌ AI Backend is not responding"
fi

# Check UI Backend
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ UI Backend is running on http://localhost:8000"
else
    echo "❌ UI Backend is not responding"
fi

echo ""
echo "🌐 Access the application at: http://localhost:8000"
echo "📚 API documentation available at: http://localhost:5000/health"
echo ""
echo "To stop the services, run: docker-compose down"
echo "To view logs, run: docker-compose logs -f"
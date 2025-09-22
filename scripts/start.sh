#!/bin/bash

# Start distributed Locust testing with Docker Compose

echo "🚀 Starting Locust Distributed Load Testing Setup..."

# Create results directory if it doesn't exist
mkdir -p results

# Start all services
echo "📦 Building and starting containers..."
docker-compose up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if services are running
echo "🔍 Checking service status..."
docker-compose ps

echo ""
echo "✅ Setup complete! Services are running:"
echo "   🌐 Locust Web UI: http://localhost:8089"
echo "   📊 Grafana: http://localhost:3000 (admin/admin)"
echo "   📈 Prometheus: http://localhost:9090"
echo "   🎯 Target App: http://localhost:3000"
echo ""
echo "📋 Available commands:"
echo "   docker-compose logs -f locust-master    # View master logs"
echo "   docker-compose logs -f locust-worker-1  # View worker logs"
echo "   docker-compose down                     # Stop all services"
echo "   docker-compose scale locust-worker-1=5  # Scale workers"
echo ""
echo "🎯 To run a test:"
echo "   1. Open http://localhost:8089 in your browser"
echo "   2. Set target host to: http://target-app:80"
echo "   3. Configure users and spawn rate"
echo "   4. Start the test!"

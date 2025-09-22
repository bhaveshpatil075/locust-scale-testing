#!/bin/bash

# Stop distributed Locust testing setup

echo "🛑 Stopping Locust Distributed Load Testing Setup..."

# Stop all services
docker-compose down

echo "✅ All services stopped!"

# Optional: Clean up volumes (uncomment if needed)
# echo "🧹 Cleaning up volumes..."
# docker-compose down -v

echo "📊 Results are saved in the ./results directory"

#!/bin/bash

# FinCloud Deployment Script

set -e

echo "🚀 Deploying FinCloud..."

# Build Docker images
echo "📦 Building Docker images..."
docker build -t fincloud/backend:latest ./backend
docker build -t fincloud/frontend:latest ./frontend

# Start infrastructure
echo "🏗️  Starting infrastructure..."
docker-compose up -d postgres redis minio

# Wait for services
echo "⏳ Waiting for services to be ready..."
sleep 10

# Run database migrations
echo "🗄️  Running database migrations..."
cd backend
alembic upgrade head
cd ..

# Deploy to Kubernetes (if k8s is available)
if command -v kubectl &> /dev/null; then
    echo "☸️  Deploying to Kubernetes..."
    kubectl apply -f k8s/
else
    echo "⚠️  Kubernetes not found, skipping K8s deployment"
fi

echo "✅ Deployment complete!"
echo ""
echo "📊 Access points:"
echo "  - Frontend: http://localhost:3000"
echo "  - Backend API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/api/docs"
echo "  - MinIO Console: http://localhost:9001"
echo "  - Grafana: http://localhost:3001"


#!/bin/bash

# Local Development Setup Script

set -e

echo "🔧 Setting up FinCloud for local development..."

# Create virtual environment
echo "📦 Creating Python virtual environment..."
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cd ..

# Install frontend dependencies
echo "📦 Installing frontend dependencies..."
cd frontend
npm install
cd ..

# Start infrastructure
echo "🏗️  Starting Docker services..."
docker-compose up -d postgres redis minio prometheus grafana

# Wait for services
echo "⏳ Waiting for services..."
sleep 15

# Initialize database
echo "🗄️  Initializing database..."
cd backend
source venv/bin/activate
alembic upgrade head
cd ..

# Create .env file if it doesn't exist
if [ ! -f backend/.env ]; then
    echo "📝 Creating .env file..."
    cp backend/.env.example backend/.env
fi

echo "✅ Setup complete!"
echo ""
echo "🚀 To start development:"
echo "  Backend: cd backend && source venv/bin/activate && uvicorn app.main:app --reload"
echo "  Frontend: cd frontend && npm run dev"
echo "  Celery: cd backend && celery -A app.celery_app worker --loglevel=info"


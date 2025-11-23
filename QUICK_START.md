# FinCloud Quick Start Guide

## ⚠️ Prerequisites

1. **Start Docker Desktop** - Required for database, Redis, and storage
2. **Python 3.11+** - For backend
3. **Node.js 18+** - For frontend

## 🚀 Step-by-Step Startup

### Step 1: Start Docker Desktop
- Open Docker Desktop application
- Wait until it shows "Docker Desktop is running"

### Step 2: Start Infrastructure
```bash
cd C:\Users\adeen\OneDrive\Desktop\FinCloud
docker-compose up -d
```

This starts:
- PostgreSQL database
- Redis (for Celery)
- MinIO (S3 storage)
- Prometheus & Grafana

### Step 3: Setup Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**Note**: If `psycopg2-binary` fails, install it separately:
```bash
pip install psycopg2-binary --only-binary :all:
```

### Step 4: Initialize Database
```bash
# Still in backend directory with venv activated
alembic upgrade head
```

### Step 5: Start Backend API (Terminal 1)
```bash
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 6: Setup Frontend
```bash
cd frontend
npm install
```

### Step 7: Start Frontend (Terminal 2)
```bash
cd frontend
npm run dev
```

### Step 8: Start Celery Worker (Terminal 3)
```bash
cd backend
venv\Scripts\activate
celery -A app.celery_app worker --loglevel=info
```

## 🌐 Access Points

Once everything is running:
- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/api/docs
- **MinIO Console**: http://localhost:9001 (minioadmin/minioadmin)
- **Grafana**: http://localhost:3001 (admin/admin)

## ✅ Verify Everything is Running

1. Check Docker containers: `docker ps`
2. Check backend: Visit http://localhost:8000/health
3. Check frontend: Visit http://localhost:3000

## 🐛 Troubleshooting

### Docker not starting?
- Ensure Docker Desktop is installed and running
- Check Windows WSL2 is enabled

### Database connection errors?
- Ensure PostgreSQL container is running: `docker ps`
- Check connection string in `.env` file

### Port already in use?
- Change ports in `docker-compose.yml` or stop conflicting services

### Python package installation issues?
- Use `pip install --upgrade pip` first
- For psycopg2, try: `pip install psycopg2-binary --only-binary :all:`


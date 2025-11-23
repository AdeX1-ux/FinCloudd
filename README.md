# FinCloud - Bayesian Optimization Powered Portfolio Optimization Platform

A production-grade, cloud-native SaaS platform for quantitative portfolio optimization and research.

## Architecture

- **Backend**: FastAPI microservices
- **Frontend**: Next.js with TypeScript
- **Optimization**: Bayesian Optimization (scikit-optimize, GPyOpt)
- **Compute**: Kubernetes Jobs with Celery workers
- **Storage**: S3-compatible object storage
- **Database**: PostgreSQL with TimescaleDB extension
- **Queue**: Redis + Celery
- **Monitoring**: Prometheus + Grafana

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Kubernetes (or K3s for local)
- Node.js 18+
- Python 3.11+

### Local Development

```bash
# Start infrastructure
docker-compose up -d

# Start backend
cd backend
uvicorn app.main:app --reload

# Start frontend
cd frontend
npm install
npm run dev

# Start Celery workers
celery -A app.celery_app worker --loglevel=info
```

### Kubernetes Deployment

```bash
kubectl apply -f k8s/
```

## Project Structure

```
FinCloud/
├── backend/              # FastAPI microservices
├── frontend/             # Next.js dashboard
├── k8s/                  # Kubernetes manifests
├── docker/               # Docker configurations
├── scripts/              # Deployment scripts
└── docs/                 # Documentation
```

## Features

- ✅ Bayesian Portfolio Optimization
- ✅ Distributed Backtesting
- ✅ Real-time Dashboard
- ✅ Cloud-native Architecture
- ✅ Horizontal Autoscaling
- ✅ Job Queue System
- ✅ Cloud Storage Integration

## Documentation

- [Deployment Guide](./DEPLOYMENT.md) - Detailed deployment instructions
- [Architecture](./ARCHITECTURE.md) - System architecture overview
- [Project Summary](./PROJECT_SUMMARY.md) - Complete feature list

## API Documentation

Once the backend is running, access:
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## Services

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **MinIO Console**: http://localhost:9001 (minioadmin/minioadmin)
- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090

## License

MIT License - Built for enterprise use


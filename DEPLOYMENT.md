# FinCloud Deployment Guide

## Prerequisites

- Docker & Docker Compose
- Kubernetes cluster (or K3s for local)
- kubectl configured
- Node.js 18+ (for local frontend development)
- Python 3.11+ (for local backend development)

## Quick Start (Docker Compose)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Local Development

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### Celery Worker

```bash
cd backend
source venv/bin/activate
celery -A app.celery_app worker --loglevel=info
```

## Kubernetes Deployment

### 1. Create Secrets

```bash
kubectl create namespace fincloud

# PostgreSQL secret
kubectl create secret generic postgres-secret \
  --from-literal=password=your-secure-password \
  -n fincloud

# Backend secret
kubectl create secret generic backend-secret \
  --from-literal=database-url=postgresql://fincloud:password@postgres:5432/fincloud \
  -n fincloud

# MinIO secret
kubectl create secret generic minio-secret \
  --from-literal=access-key=minioadmin \
  --from-literal=secret-key=minioadmin \
  -n fincloud
```

### 2. Build and Push Images

```bash
docker build -t your-registry/fincloud-backend:latest ./backend
docker build -t your-registry/fincloud-frontend:latest ./frontend

docker push your-registry/fincloud-backend:latest
docker push your-registry/fincloud-frontend:latest
```

### 3. Deploy

```bash
kubectl apply -f k8s/
```

### 4. Check Status

```bash
kubectl get pods -n fincloud
kubectl get services -n fincloud
```

## Production Considerations

1. **Database**: Use managed PostgreSQL (RDS, Cloud SQL, etc.)
2. **Storage**: Use production S3 (AWS, GCS, Azure Blob)
3. **Secrets**: Use Kubernetes Secrets or external secret management
4. **Monitoring**: Set up Prometheus + Grafana
5. **Logging**: Use centralized logging (ELK, Loki, etc.)
6. **SSL/TLS**: Configure ingress with certificates
7. **Backup**: Regular database and storage backups

## Scaling

- **Backend API**: HPA configured (2-10 replicas)
- **Celery Workers**: HPA configured (3-20 replicas)
- **Database**: Use read replicas for read-heavy workloads
- **Storage**: Use CDN for static assets

## Monitoring

- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3001` (admin/admin)
- Metrics endpoint: `/metrics` on backend

## Troubleshooting

### Database Connection Issues
```bash
kubectl logs -n fincloud deployment/backend
```

### Celery Worker Issues
```bash
kubectl logs -n fincloud deployment/celery-worker
```

### Storage Issues
```bash
kubectl exec -it -n fincloud deployment/minio -- mc admin info
```


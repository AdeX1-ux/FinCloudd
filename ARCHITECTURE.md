# FinCloud Architecture

## System Overview

FinCloud is a cloud-native, microservices-based platform for portfolio optimization using Bayesian Optimization.

## Architecture Components

### 1. Frontend (Next.js)
- **Technology**: Next.js 14, React, TypeScript, Tailwind CSS
- **Features**:
  - Data upload interface
  - Optimization configuration
  - Backtest configuration
  - Real-time job monitoring
  - Results visualization

### 2. Backend API (FastAPI)
- **Technology**: FastAPI, SQLAlchemy, Pydantic
- **Endpoints**:
  - `/api/v1/data/upload` - Dataset upload
  - `/api/v1/optimization/*` - Optimization jobs
  - `/api/v1/backtest/*` - Backtest jobs
  - `/api/v1/portfolio/*` - Portfolio management

### 3. Bayesian Optimization Engine
- **Library**: scikit-optimize
- **Features**:
  - Gaussian Process-based optimization
  - Multiple acquisition functions (EI, PI, LCB)
  - Custom objective functions (Sharpe, Sortino, etc.)
  - Constraint handling

### 4. Backtesting Engine
- **Features**:
  - Historical simulation
  - Multiple rebalancing frequencies
  - Transaction cost modeling
  - Risk metrics calculation

### 5. Job Queue (Celery + Redis)
- **Workers**: Distributed Celery workers
- **Tasks**:
  - Optimization jobs
  - Backtest jobs
- **Scaling**: Horizontal Pod Autoscaling

### 6. Storage (S3-compatible)
- **Technology**: MinIO (local) / AWS S3 (production)
- **Storage**:
  - Datasets (Parquet format)
  - Results and reports
  - Optimization history

### 7. Database (PostgreSQL + TimescaleDB)
- **Tables**:
  - `optimization_jobs` - Optimization job tracking
  - `optimization_results` - Optimization results
  - `backtest_jobs` - Backtest job tracking
  - `backtest_results` - Backtest results
  - `portfolios` - Portfolio definitions

### 8. Monitoring (Prometheus + Grafana)
- **Metrics**:
  - Optimization requests/duration
  - Backtest job counts
  - Active workers
  - API response times

## Data Flow

1. **Upload**: User uploads dataset → Stored in S3 → Metadata in DB
2. **Optimization**: User creates job → Celery task → Bayesian optimization → Results stored
3. **Backtest**: User creates job → Celery task → Backtest simulation → Results stored
4. **Visualization**: Frontend polls API → Displays results in real-time

## Scalability

- **Horizontal Scaling**: All services are stateless and can scale horizontally
- **Auto-scaling**: HPA configured for API and workers
- **Distributed Computing**: Celery workers can run across multiple nodes
- **Storage**: S3-compatible storage scales automatically

## Security

- **Authentication**: Ready for JWT/OAuth integration
- **Secrets**: Kubernetes secrets for sensitive data
- **Network**: Service mesh ready (Istio/Linkerd)
- **Data**: Encryption at rest and in transit

## Performance Optimizations

- **Caching**: Redis for job results
- **Database**: Connection pooling, read replicas
- **Storage**: Parquet format for efficient data storage
- **API**: Async FastAPI for high concurrency


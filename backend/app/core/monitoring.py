"""
Monitoring and Observability Setup
"""
from prometheus_client import Counter, Histogram, Gauge, start_http_server
from app.core.config import settings

# Metrics
optimization_requests = Counter(
    'fincloud_optimization_requests_total',
    'Total optimization requests',
    ['status']
)

optimization_duration = Histogram(
    'fincloud_optimization_duration_seconds',
    'Optimization duration in seconds',
    ['method']
)

backtest_jobs = Counter(
    'fincloud_backtest_jobs_total',
    'Total backtest jobs',
    ['status']
)

active_workers = Gauge(
    'fincloud_active_workers',
    'Number of active Celery workers'
)

def setup_monitoring():
    """Start Prometheus metrics server"""
    try:
        start_http_server(settings.PROMETHEUS_PORT)
    except OSError:
        # Port already in use
        pass


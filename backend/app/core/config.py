"""
Application Configuration
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # App
    APP_NAME: str = "FinCloud"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000"
    ]
    
    # Database
    DATABASE_URL: str = "postgresql://fincloud:fincloud_dev@localhost:5432/fincloud"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    
    # S3/MinIO
    S3_ENDPOINT: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = "minioadmin"
    S3_SECRET_KEY: str = "minioadmin"
    S3_BUCKET: str = "fincloud-data"
    S3_USE_SSL: bool = False
    
    # Celery
    CELERY_TASK_SERIALIZER: str = "json"
    CELERY_RESULT_SERIALIZER: str = "json"
    CELERY_ACCEPT_CONTENT: List[str] = ["json"]
    CELERY_TIMEZONE: str = "UTC"
    
    # Optimization
    MAX_OPTIMIZATION_ITERATIONS: int = 100
    DEFAULT_N_INITIAL_POINTS: int = 10
    DEFAULT_ACQUISITION_FUNC: str = "EI"  # Expected Improvement
    
    # Backtesting
    DEFAULT_LOOKBACK_DAYS: int = 252
    DEFAULT_REBALANCE_FREQ: str = "monthly"
    
    # Monitoring
    PROMETHEUS_PORT: int = 9090
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()


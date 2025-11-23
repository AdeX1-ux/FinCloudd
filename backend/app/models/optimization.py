"""
Optimization Models
"""
from sqlalchemy import Column, Integer, String, Float, JSON, DateTime, Enum
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class OptimizationStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class OptimizationJob(Base):
    __tablename__ = "optimization_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    job_name = Column(String, nullable=False)
    status = Column(Enum(OptimizationStatus), default=OptimizationStatus.PENDING)
    
    # Search space definition
    search_space = Column(JSON)  # Parameter bounds
    
    # Objective function config
    objective_type = Column(String)  # sharpe, sortino, return, etc.
    constraints = Column(JSON)  # Risk constraints
    
    # Optimization config
    n_iterations = Column(Integer, default=100)
    n_initial_points = Column(Integer, default=10)
    acquisition_func = Column(String, default="EI")
    
    # Data reference
    dataset_id = Column(String)
    dataset_path = Column(String)
    
    # Results
    best_params = Column(JSON)
    best_score = Column(Float)
    optimization_history = Column(JSON)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Celery task ID
    task_id = Column(String, index=True)


class OptimizationResult(Base):
    __tablename__ = "optimization_results"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, index=True)
    
    # Portfolio weights
    weights = Column(JSON)  # {symbol: weight}
    
    # Performance metrics
    sharpe_ratio = Column(Float)
    sortino_ratio = Column(Float)
    max_drawdown = Column(Float)
    volatility = Column(Float)
    annual_return = Column(Float)
    
    # Risk metrics
    var_95 = Column(Float)  # Value at Risk 95%
    cvar_95 = Column(Float)  # Conditional VaR
    
    # Additional metrics
    metrics = Column(JSON)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


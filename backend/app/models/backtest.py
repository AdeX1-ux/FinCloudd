"""
Backtest Models
"""
from sqlalchemy import Column, Integer, String, Float, JSON, DateTime, Enum
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class BacktestStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class BacktestJob(Base):
    __tablename__ = "backtest_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    job_name = Column(String, nullable=False)
    status = Column(Enum(BacktestStatus), default=BacktestStatus.PENDING)
    
    # Portfolio configuration
    portfolio_weights = Column(JSON)  # {symbol: weight}
    
    # Backtest parameters
    start_date = Column(String)
    end_date = Column(String)
    initial_capital = Column(Float, default=100000.0)
    rebalance_frequency = Column(String, default="monthly")
    transaction_cost = Column(Float, default=0.001)
    
    # Data reference
    dataset_id = Column(String)
    dataset_path = Column(String)
    
    # Results reference
    result_id = Column(Integer)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Celery task ID
    task_id = Column(String, index=True)


class BacktestResult(Base):
    __tablename__ = "backtest_results"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, index=True)
    
    # Time series data
    equity_curve = Column(JSON)  # [{date, value}]
    returns_series = Column(JSON)
    drawdown_series = Column(JSON)
    
    # Performance metrics
    total_return = Column(Float)
    annualized_return = Column(Float)
    sharpe_ratio = Column(Float)
    sortino_ratio = Column(Float)
    max_drawdown = Column(Float)
    volatility = Column(Float)
    
    # Trade statistics
    total_trades = Column(Integer)
    win_rate = Column(Float)
    avg_win = Column(Float)
    avg_loss = Column(Float)
    
    # Risk metrics
    var_95 = Column(Float)
    cvar_95 = Column(Float)
    
    # Additional metrics
    metrics = Column(JSON)
    
    # Report path in S3
    report_path = Column(String)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


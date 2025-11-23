"""
Backtest API Routes
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from app.core.database import get_db
from app.models.backtest import BacktestJob, BacktestResult, BacktestStatus
from app.tasks.backtest import run_backtest

router = APIRouter()


class BacktestRequest(BaseModel):
    job_name: str
    user_id: str = "default"
    dataset_path: str
    portfolio_weights: dict  # {symbol: weight}
    start_date: str = None
    end_date: str = None
    initial_capital: float = 100000.0
    rebalance_frequency: str = "monthly"
    transaction_cost: float = 0.001


class BacktestResponse(BaseModel):
    job_id: int
    job_name: str
    status: str
    result_id: int = None
    task_id: str = None
    
    class Config:
        from_attributes = True


@router.post("/create", response_model=BacktestResponse)
async def create_backtest(
    request: BacktestRequest,
    db: Session = Depends(get_db)
):
    """Create new backtest job"""
    # Validate dataset exists
    from app.services.storage import StorageService
    storage = StorageService()
    try:
        storage.load_dataframe(request.dataset_path)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Dataset not found: {e}")
    
    # Create job
    job = BacktestJob(
        user_id=request.user_id,
        job_name=request.job_name,
        status=BacktestStatus.PENDING,
        portfolio_weights=request.portfolio_weights,
        start_date=request.start_date,
        end_date=request.end_date,
        initial_capital=request.initial_capital,
        rebalance_frequency=request.rebalance_frequency,
        transaction_cost=request.transaction_cost,
        dataset_path=request.dataset_path
    )
    
    db.add(job)
    db.commit()
    db.refresh(job)
    
    # Start backtest task
    task = run_backtest.delay(job.id)
    job.task_id = task.id
    db.commit()
    
    return BacktestResponse(
        job_id=job.id,
        job_name=job.job_name,
        status=job.status.value,
        task_id=job.task_id
    )


@router.get("/{job_id}", response_model=dict)
async def get_backtest(
    job_id: int,
    db: Session = Depends(get_db)
):
    """Get backtest job status and results"""
    job = db.query(BacktestJob).filter_by(id=job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    result = None
    if job.result_id:
        result = db.query(BacktestResult).filter_by(id=job.result_id).first()
    
    response = {
        "job_id": job.id,
        "job_name": job.job_name,
        "status": job.status.value,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "completed_at": job.completed_at.isoformat() if job.completed_at else None
    }
    
    if result:
        response["result"] = {
            "equity_curve": result.equity_curve,
            "returns_series": result.returns_series,
            "drawdown_series": result.drawdown_series,
            "total_return": result.total_return,
            "annualized_return": result.annualized_return,
            "sharpe_ratio": result.sharpe_ratio,
            "sortino_ratio": result.sortino_ratio,
            "max_drawdown": result.max_drawdown,
            "volatility": result.volatility,
            "var_95": result.var_95,
            "cvar_95": result.cvar_95,
            "metrics": result.metrics
        }
    
    return response


@router.get("/", response_model=List[BacktestResponse])
async def list_backtests(
    user_id: str = "default",
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List backtest jobs"""
    jobs = db.query(BacktestJob).filter_by(user_id=user_id).limit(limit).all()
    return [
        BacktestResponse(
            job_id=job.id,
            job_name=job.job_name,
            status=job.status.value,
            result_id=job.result_id,
            task_id=job.task_id
        )
        for job in jobs
    ]


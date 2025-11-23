"""
Optimization API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from app.core.database import get_db
from app.models.optimization import OptimizationJob, OptimizationStatus
from app.tasks.optimization import run_optimization
from app.services.storage import StorageService
import pandas as pd
import uuid

router = APIRouter()


class OptimizationRequest(BaseModel):
    job_name: str
    user_id: str = "default"
    dataset_path: str
    objective_type: str = "sharpe"  # sharpe, sortino, return, min_volatility
    n_iterations: int = 100
    n_initial_points: int = 10
    acquisition_func: str = "EI"  # EI, PI, LCB
    constraints: dict = None


class OptimizationResponse(BaseModel):
    job_id: int
    job_name: str
    status: str
    task_id: str = None
    
    class Config:
        from_attributes = True


@router.post("/create", response_model=OptimizationResponse)
async def create_optimization(
    request: OptimizationRequest,
    db: Session = Depends(get_db)
):
    """Create new optimization job"""
    # Validate dataset exists
    storage = StorageService()
    try:
        data = storage.load_dataframe(request.dataset_path)
        symbols = data.columns.tolist()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Dataset not found: {e}")
    
    # Build search space
    search_space = {}
    for symbol in symbols:
        search_space[symbol] = {
            "type": "real",
            "low": 0.0,
            "high": 1.0
        }
    
    # Create job
    job = OptimizationJob(
        user_id=request.user_id,
        job_name=request.job_name,
        status=OptimizationStatus.PENDING,
        search_space=search_space,
        objective_type=request.objective_type,
        constraints=request.constraints or {},
        n_iterations=request.n_iterations,
        n_initial_points=request.n_initial_points,
        acquisition_func=request.acquisition_func,
        dataset_path=request.dataset_path
    )
    
    db.add(job)
    db.commit()
    db.refresh(job)
    
    # Start optimization task
    task = run_optimization.delay(job.id)
    job.task_id = task.id
    db.commit()
    
    return OptimizationResponse(
        job_id=job.id,
        job_name=job.job_name,
        status=job.status.value,
        task_id=job.task_id
    )


@router.get("/{job_id}", response_model=dict)
async def get_optimization(
    job_id: int,
    db: Session = Depends(get_db)
):
    """Get optimization job status and results"""
    job = db.query(OptimizationJob).filter_by(id=job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return {
        "job_id": job.id,
        "job_name": job.job_name,
        "status": job.status.value,
        "best_params": job.best_params,
        "best_score": job.best_score,
        "optimization_history": job.optimization_history,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "completed_at": job.completed_at.isoformat() if job.completed_at else None
    }


@router.get("/", response_model=List[OptimizationResponse])
async def list_optimizations(
    user_id: str = "default",
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List optimization jobs"""
    jobs = db.query(OptimizationJob).filter_by(user_id=user_id).limit(limit).all()
    return [
        OptimizationResponse(
            job_id=job.id,
            job_name=job.job_name,
            status=job.status.value,
            task_id=job.task_id
        )
        for job in jobs
    ]


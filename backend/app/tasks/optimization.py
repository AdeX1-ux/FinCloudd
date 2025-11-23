"""
Optimization Celery Tasks
"""
import pandas as pd
import logging
from celery import Task
from app.celery_app import celery_app
from app.services.bayesian_optimizer import BayesianOptimizer, PortfolioObjective
from app.services.storage import StorageService
from app.models.optimization import OptimizationJob, OptimizationStatus
from app.core.database import SessionLocal
from app.core.monitoring import optimization_requests, optimization_duration
import time

logger = logging.getLogger(__name__)


class OptimizationTask(Task):
    """Base optimization task with error handling"""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Handle task failure"""
        db = SessionLocal()
        try:
            job = db.query(OptimizationJob).filter_by(task_id=task_id).first()
            if job:
                job.status = OptimizationStatus.FAILED
                db.commit()
        finally:
            db.close()
        logger.error(f"Optimization task {task_id} failed: {exc}")


@celery_app.task(bind=True, base=OptimizationTask)
def run_optimization(self, job_id: int):
    """
    Run Bayesian optimization for portfolio
    
    Args:
        job_id: Optimization job ID
    """
    start_time = time.time()
    db = SessionLocal()
    
    try:
        # Get job
        job = db.query(OptimizationJob).filter_by(id=job_id).first()
        if not job:
            raise ValueError(f"Job {job_id} not found")
        
        job.status = OptimizationStatus.RUNNING
        db.commit()
        
        logger.info(f"Starting optimization for job {job_id}")
        
        # Load data from storage
        storage = StorageService()
        returns_data = storage.load_dataframe(job.dataset_path)
        
        # Build search space for portfolio weights
        symbols = returns_data.columns.tolist()
        search_space = {}
        for symbol in symbols:
            search_space[symbol] = {
                "type": "real",
                "low": 0.0,
                "high": 1.0
            }
        
        # Create objective function
        objective = PortfolioObjective(
            returns_data=returns_data,
            objective_type=job.objective_type,
            constraints=job.constraints or {}
        )
        
        # Create optimizer
        optimizer = BayesianOptimizer(
            objective_func=objective,
            search_space=search_space,
            n_iterations=job.n_iterations,
            n_initial_points=job.n_initial_points,
            acquisition_func=job.acquisition_func
        )
        
        # Run optimization
        result = optimizer.optimize()
        
        # Update job with results
        job.best_params = result["best_params"]
        job.best_score = -result["best_score"]  # Negate because we minimized
        job.optimization_history = result["optimization_history"]
        job.status = OptimizationStatus.COMPLETED
        job.completed_at = pd.Timestamp.now()
        
        db.commit()
        
        # Update metrics
        duration = time.time() - start_time
        optimization_duration.labels(method="bayesian").observe(duration)
        optimization_requests.labels(status="completed").inc()
        
        logger.info(f"Optimization completed for job {job_id} in {duration:.2f}s")
        
        return {
            "job_id": job_id,
            "status": "completed",
            "best_score": job.best_score,
            "best_params": job.best_params
        }
        
    except Exception as e:
        logger.error(f"Optimization failed for job {job_id}: {e}", exc_info=True)
        optimization_requests.labels(status="failed").inc()
        
        if job:
            job.status = OptimizationStatus.FAILED
            db.commit()
        
        raise
    
    finally:
        db.close()


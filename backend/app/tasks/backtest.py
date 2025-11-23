"""
Backtest Celery Tasks
"""
import pandas as pd
import logging
from celery import Task
from app.celery_app import celery_app
from app.services.backtester import Backtester
from app.services.storage import StorageService
from app.models.backtest import BacktestJob, BacktestResult, BacktestStatus
from app.core.database import SessionLocal
from app.core.monitoring import backtest_jobs
import time

logger = logging.getLogger(__name__)


class BacktestTask(Task):
    """Base backtest task with error handling"""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Handle task failure"""
        db = SessionLocal()
        try:
            job = db.query(BacktestJob).filter_by(task_id=task_id).first()
            if job:
                job.status = BacktestStatus.FAILED
                db.commit()
        finally:
            db.close()
        logger.error(f"Backtest task {task_id} failed: {exc}")


@celery_app.task(bind=True, base=BacktestTask)
def run_backtest(self, job_id: int):
    """
    Run backtest for portfolio
    
    Args:
        job_id: Backtest job ID
    """
    db = SessionLocal()
    
    try:
        # Get job
        job = db.query(BacktestJob).filter_by(id=job_id).first()
        if not job:
            raise ValueError(f"Job {job_id} not found")
        
        job.status = BacktestStatus.RUNNING
        db.commit()
        
        logger.info(f"Starting backtest for job {job_id}")
        
        # Load data from storage
        storage = StorageService()
        prices_data = storage.load_dataframe(job.dataset_path)
        
        # Filter by date range if specified
        if job.start_date:
            prices_data = prices_data[prices_data.index >= pd.to_datetime(job.start_date)]
        if job.end_date:
            prices_data = prices_data[prices_data.index <= pd.to_datetime(job.end_date)]
        
        # Create backtester
        backtester = Backtester(
            prices_data=prices_data,
            initial_capital=job.initial_capital,
            transaction_cost=job.transaction_cost,
            rebalance_frequency=job.rebalance_frequency
        )
        
        # Run backtest
        result = backtester.run_backtest(job.portfolio_weights)
        
        # Save result
        backtest_result = BacktestResult(
            job_id=job_id,
            equity_curve=result["equity_curve"],
            returns_series=result["returns_series"],
            drawdown_series=result["drawdown_series"],
            total_return=result["total_return"],
            annualized_return=result["annualized_return"],
            sharpe_ratio=result["sharpe_ratio"],
            sortino_ratio=result["sortino_ratio"],
            max_drawdown=result["max_drawdown"],
            volatility=result["volatility"],
            var_95=result["var_95"],
            cvar_95=result["cvar_95"],
            metrics={
                "final_value": result["final_value"],
                "initial_capital": result["initial_capital"]
            }
        )
        
        db.add(backtest_result)
        db.flush()
        
        # Update job
        job.result_id = backtest_result.id
        job.status = BacktestStatus.COMPLETED
        job.completed_at = pd.Timestamp.now()
        
        db.commit()
        
        # Update metrics
        backtest_jobs.labels(status="completed").inc()
        
        logger.info(f"Backtest completed for job {job_id}")
        
        return {
            "job_id": job_id,
            "result_id": backtest_result.id,
            "status": "completed"
        }
        
    except Exception as e:
        logger.error(f"Backtest failed for job {job_id}: {e}", exc_info=True)
        backtest_jobs.labels(status="failed").inc()
        
        if job:
            job.status = BacktestStatus.FAILED
            db.commit()
        
        raise
    
    finally:
        db.close()


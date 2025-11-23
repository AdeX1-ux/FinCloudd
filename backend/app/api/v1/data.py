"""
Data Upload API Routes
"""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from app.core.database import get_db
from app.services.storage import StorageService
import pandas as pd
import uuid
import io

router = APIRouter()


class DataUploadResponse(BaseModel):
    dataset_id: str
    dataset_path: str
    symbols: List[str]
    rows: int
    columns: int


@router.post("/upload", response_model=DataUploadResponse)
async def upload_dataset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload dataset (CSV or Parquet)"""
    # Generate unique ID
    dataset_id = str(uuid.uuid4())
    dataset_path = f"datasets/{dataset_id}.parquet"
    
    # Read file
    contents = await file.read()
    
    # Parse based on file type
    if file.filename.endswith('.csv'):
        df = pd.read_csv(io.BytesIO(contents), index_col=0, parse_dates=True)
    elif file.filename.endswith('.parquet'):
        df = pd.read_parquet(io.BytesIO(contents))
    else:
        raise HTTPException(status_code=400, detail="Unsupported file type. Use CSV or Parquet")
    
    # Validate data
    if df.empty:
        raise HTTPException(status_code=400, detail="Dataset is empty")
    
    # Ensure index is datetime
    if not isinstance(df.index, pd.DatetimeIndex):
        raise HTTPException(status_code=400, detail="Dataset index must be datetime")
    
    # Upload to storage
    storage = StorageService()
    storage.upload_dataframe(df, dataset_path)
    
    return DataUploadResponse(
        dataset_id=dataset_id,
        dataset_path=dataset_path,
        symbols=df.columns.tolist(),
        rows=len(df),
        columns=len(df.columns)
    )


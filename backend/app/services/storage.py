"""
Cloud Storage Service (S3-compatible)
"""
import pandas as pd
import pickle
import io
from typing import Optional
from minio import Minio
from minio.error import S3Error
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class StorageService:
    """
    S3-compatible storage service for datasets and results
    """
    
    def __init__(self):
        """Initialize storage client"""
        self.client = Minio(
            settings.S3_ENDPOINT.replace("http://", "").replace("https://", ""),
            access_key=settings.S3_ACCESS_KEY,
            secret_key=settings.S3_SECRET_KEY,
            secure=settings.S3_USE_SSL
        )
        self.bucket = settings.S3_BUCKET
        self._ensure_bucket()
    
    def _ensure_bucket(self):
        """Ensure bucket exists"""
        try:
            if not self.client.bucket_exists(self.bucket):
                self.client.make_bucket(self.bucket)
                logger.info(f"Created bucket: {self.bucket}")
        except S3Error as e:
            logger.error(f"Error ensuring bucket: {e}")
    
    def upload_dataframe(self, df: pd.DataFrame, object_name: str) -> str:
        """
        Upload DataFrame to storage
        
        Args:
            df: DataFrame to upload
            object_name: Object name/path
            
        Returns:
            Object path
        """
        try:
            # Convert to parquet
            buffer = io.BytesIO()
            df.to_parquet(buffer, index=True)
            buffer.seek(0)
            
            # Upload
            self.client.put_object(
                self.bucket,
                object_name,
                buffer,
                length=buffer.getbuffer().nbytes,
                content_type="application/octet-stream"
            )
            
            logger.info(f"Uploaded DataFrame to {object_name}")
            return object_name
            
        except S3Error as e:
            logger.error(f"Error uploading DataFrame: {e}")
            raise
    
    def load_dataframe(self, object_name: str) -> pd.DataFrame:
        """
        Load DataFrame from storage
        
        Args:
            object_name: Object name/path
            
        Returns:
            DataFrame
        """
        try:
            response = self.client.get_object(self.bucket, object_name)
            df = pd.read_parquet(io.BytesIO(response.read()))
            response.close()
            response.release_conn()
            
            logger.info(f"Loaded DataFrame from {object_name}")
            return df
            
        except S3Error as e:
            logger.error(f"Error loading DataFrame: {e}")
            raise
    
    def upload_file(self, file_path: str, object_name: str) -> str:
        """Upload file to storage"""
        try:
            self.client.fput_object(self.bucket, object_name, file_path)
            logger.info(f"Uploaded file to {object_name}")
            return object_name
        except S3Error as e:
            logger.error(f"Error uploading file: {e}")
            raise
    
    def download_file(self, object_name: str, file_path: str):
        """Download file from storage"""
        try:
            self.client.fget_object(self.bucket, object_name, file_path)
            logger.info(f"Downloaded file from {object_name}")
        except S3Error as e:
            logger.error(f"Error downloading file: {e}")
            raise
    
    def delete_object(self, object_name: str):
        """Delete object from storage"""
        try:
            self.client.remove_object(self.bucket, object_name)
            logger.info(f"Deleted object {object_name}")
        except S3Error as e:
            logger.error(f"Error deleting object: {e}")
            raise


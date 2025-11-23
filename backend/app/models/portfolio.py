"""
Portfolio Models
"""
from sqlalchemy import Column, Integer, String, JSON, DateTime, Float
from sqlalchemy.sql import func
from app.core.database import Base


class Portfolio(Base):
    __tablename__ = "portfolios"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    name = Column(String, nullable=False)
    
    # Portfolio composition
    symbols = Column(JSON)  # List of symbols
    weights = Column(JSON)  # {symbol: weight}
    
    # Metadata
    description = Column(String)
    tags = Column(JSON)
    
    # Performance snapshot (cached)
    last_sharpe = Column(Float)
    last_return = Column(Float)
    last_updated = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


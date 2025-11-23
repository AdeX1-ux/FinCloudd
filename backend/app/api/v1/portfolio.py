"""
Portfolio API Routes
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from app.core.database import get_db
from app.models.portfolio import Portfolio

router = APIRouter()


class PortfolioCreate(BaseModel):
    name: str
    user_id: str = "default"
    symbols: List[str]
    weights: dict
    description: str = None
    tags: List[str] = None


class PortfolioResponse(BaseModel):
    id: int
    name: str
    symbols: List[str]
    weights: dict
    
    class Config:
        from_attributes = True


@router.post("/create", response_model=PortfolioResponse)
async def create_portfolio(
    request: PortfolioCreate,
    db: Session = Depends(get_db)
):
    """Create new portfolio"""
    portfolio = Portfolio(
        user_id=request.user_id,
        name=request.name,
        symbols=request.symbols,
        weights=request.weights,
        description=request.description,
        tags=request.tags or []
    )
    
    db.add(portfolio)
    db.commit()
    db.refresh(portfolio)
    
    return PortfolioResponse(
        id=portfolio.id,
        name=portfolio.name,
        symbols=portfolio.symbols,
        weights=portfolio.weights
    )


@router.get("/{portfolio_id}", response_model=PortfolioResponse)
async def get_portfolio(
    portfolio_id: int,
    db: Session = Depends(get_db)
):
    """Get portfolio"""
    portfolio = db.query(Portfolio).filter_by(id=portfolio_id).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    return PortfolioResponse(
        id=portfolio.id,
        name=portfolio.name,
        symbols=portfolio.symbols,
        weights=portfolio.weights
    )


@router.get("/", response_model=List[PortfolioResponse])
async def list_portfolios(
    user_id: str = "default",
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List portfolios"""
    portfolios = db.query(Portfolio).filter_by(user_id=user_id).limit(limit).all()
    return [
        PortfolioResponse(
            id=p.id,
            name=p.name,
            symbols=p.symbols,
            weights=p.weights
        )
        for p in portfolios
    ]


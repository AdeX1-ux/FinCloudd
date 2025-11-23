from fastapi import APIRouter
from app.api.v1 import optimization, backtest, portfolio, data

api_router = APIRouter()

api_router.include_router(optimization.router, prefix="/optimization", tags=["optimization"])
api_router.include_router(backtest.router, prefix="/backtest", tags=["backtest"])
api_router.include_router(portfolio.router, prefix="/portfolio", tags=["portfolio"])
api_router.include_router(data.router, prefix="/data", tags=["data"])


# ============================================
# FILE: app/api/routes.py
# ============================================
"""FastAPI route definitions"""

from fastapi import APIRouter, HTTPException
from app.services.forecast_service import ForecastService

router = APIRouter(prefix="/api", tags=["forecasting"])
forecast_service = ForecastService()

@router.get("/")
def root():
    """Root endpoint"""
    return {"message": "Restaurant Forecasting API", "status": "active"}

@router.get("/forecast/{days}")
def get_forecast(days: int = 7):
    """Get sales forecast"""
    try:
        return forecast_service.get_sales_forecast(days)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recommendations/{days}")
def get_recommendations(days: int = 7):
    """Get purchase recommendations"""
    try:
        return forecast_service.get_purchase_recommendations(days)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summary/{days}")
def get_summary(days: int = 7):
    """Get forecast summary"""
    try:
        return forecast_service.get_forecast_summary(days)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
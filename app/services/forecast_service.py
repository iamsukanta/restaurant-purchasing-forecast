# ============================================
# FILE: app/services/forecast_service.py
# ============================================
"""Forecasting business logic service"""

from typing import Dict, Any
import pandas as pd
from app.models.forecasting import ForecastModel

class ForecastService:
    """Business logic for forecasting operations"""
    
    def __init__(self):
        self.model = ForecastModel()
    
    def get_forecast_summary(self, days: int = 7) -> Dict[str, Any]:
        """Get comprehensive forecast summary"""
        # Sales forecast
        forecast_df, historical_df = self.model.forecast_sales(days)
        
        # Ingredient forecast
        ingredient_forecast = self.model.forecast_ingredients(days)
        recommendations = self.model.calculate_purchase_recommendations(
            ingredient_forecast
        )
        
        # Calculate summary metrics
        historical_last_7 = historical_df.tail(7)
        forecast_next_7 = forecast_df.tail(days)
        
        summary = {
            'avg_historical_sales': historical_last_7['y'].mean(),
            'sales_trend': 'increasing' if historical_last_7['y'].is_monotonic_increasing else 'stable/decreasing',
            'avg_forecast_sales': forecast_next_7['yhat'].mean(),
            'forecast_lower': forecast_next_7['yhat_lower'].mean(),
            'forecast_upper': forecast_next_7['yhat_upper'].mean(),
            'top_ingredients': recommendations.nlargest(5, 'estimated_cost').to_string(index=False),
            'total_cost': recommendations['estimated_cost'].sum()
        }
        
        return summary
    
    def get_sales_forecast(self, days: int = 7) -> Dict[str, Any]:
        """Get sales forecast data"""
        forecast_df, historical_df = self.model.forecast_sales(days)
        
        return {
            "forecast": forecast_df.tail(days).to_dict(orient="records"),
            "historical": historical_df.tail(30).to_dict(orient="records")
        }
    
    def get_purchase_recommendations(self, days: int = 7) -> Dict[str, Any]:
        """Get purchase recommendations"""
        ingredient_forecast = self.model.forecast_ingredients(days)
        recommendations = self.model.calculate_purchase_recommendations(
            ingredient_forecast
        )
        
        return {
            "recommendations": recommendations.to_dict(orient="records"),
            "total_cost": float(recommendations['estimated_cost'].sum())
        }
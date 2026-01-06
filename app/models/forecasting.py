# ============================================
# FILE: app/models/forecasting.py
# ============================================
"""Forecasting models and algorithms"""

import pandas as pd
from prophet import Prophet
from typing import Tuple
from app.database.queries import DatabaseQueries

class ForecastModel:
    """Prophet-based forecasting model"""
    
    def __init__(self):
        self.db = DatabaseQueries()
    
    def forecast_sales(self, days_ahead: int = 7) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Generate sales forecast using Prophet"""
        # Get historical data
        df = self.db.get_historical_sales()
        
        # Ensure ds column is datetime
        df['ds'] = pd.to_datetime(df['ds'])
        
        # Initialize and train Prophet model
        model = Prophet(
            daily_seasonality=False,
            weekly_seasonality=True,
            yearly_seasonality=False,
            changepoint_prior_scale=0.05
        )
        
        # Add custom seasonality for weekends
        model.add_seasonality(name='weekend', period=7, fourier_order=3)
        
        model.fit(df[['ds', 'y']])
        
        # Make future dataframe
        future = model.make_future_dataframe(periods=days_ahead)
        forecast = model.predict(future)
        
        # Ensure consistent datetime format
        forecast['ds'] = pd.to_datetime(forecast['ds'])
        
        return forecast, df
    
    def forecast_ingredients(self, days_ahead: int = 7) -> pd.DataFrame:
        """Forecast ingredient requirements"""
        consumption_df = self.db.get_ingredient_consumption()
        forecasts = []
        
        for ingredient in consumption_df['ingredient_name'].unique():
            ing_data = consumption_df[
                consumption_df['ingredient_name'] == ingredient
            ].copy()
            ing_data = ing_data.rename(columns={'sale_date': 'ds', 'consumed': 'y'})
            
            # Ensure ds is datetime
            ing_data['ds'] = pd.to_datetime(ing_data['ds'])
            
            if len(ing_data) < 10:
                continue
            
            model = Prophet(
                daily_seasonality=False,
                weekly_seasonality=True,
                yearly_seasonality=False
            )
            
            model.fit(ing_data[['ds', 'y']])
            future = model.make_future_dataframe(periods=days_ahead)
            forecast = model.predict(future)
            
            # Ensure forecast ds is datetime
            forecast['ds'] = pd.to_datetime(forecast['ds'])
            
            # Get the max date from historical data as datetime
            max_historical_date = ing_data['ds'].max()
            
            # Get future dates only - compare datetime to datetime
            future_forecast = forecast[forecast['ds'] > max_historical_date]
            
            for _, row in future_forecast.iterrows():
                forecasts.append({
                    'ingredient': ingredient,
                    'date': row['ds'],
                    'predicted_consumption': max(0, row['yhat']),
                    'lower_bound': max(0, row['yhat_lower']),
                    'upper_bound': max(0, row['yhat_upper'])
                })
        
        return pd.DataFrame(forecasts)
    
    def calculate_purchase_recommendations(
        self, 
        forecast_df: pd.DataFrame
    ) -> pd.DataFrame:
        """Calculate purchase recommendations based on forecast"""
        ingredients = self.db.get_ingredients()
        
        # Group by ingredient and sum total needed
        total_needed = forecast_df.groupby('ingredient').agg({
            'predicted_consumption': 'sum',
            'upper_bound': 'sum'
        }).reset_index()
        
        # Merge with ingredient data
        recommendations = total_needed.merge(
            ingredients[['ingredient_name', 'unit', 'unit_cost', 'min_stock_level']], 
            left_on='ingredient', 
            right_on='ingredient_name'
        )
        
        # Calculate recommended order
        recommendations['recommended_order'] = (
            recommendations['upper_bound'] + 
            recommendations['min_stock_level']
        ).round(2)
        
        recommendations['estimated_cost'] = (
            recommendations['recommended_order'] * 
            recommendations['unit_cost']
        ).round(2)
        
        return recommendations[[
            'ingredient', 'unit', 'recommended_order', 'estimated_cost'
        ]]
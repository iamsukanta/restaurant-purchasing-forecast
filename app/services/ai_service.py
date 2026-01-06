# ============================================
# FILE: app/services/ai_service.py
# ============================================
"""Claude AI integration service"""

import anthropic
from openai import OpenAI
from typing import List, Tuple
from app.config import get_settings
from app.services.forecast_service import ForecastService

settings = get_settings()

class AIService:
    """Claude AI service for conversational insights"""
    
    def __init__(self):
        self.client = None
        if settings.openai_api_key:
            self.client = OpenAI(
                api_key=settings.openai_api_key
            )
        self.forecast_service = ForecastService()
    
    def get_forecast_context(self) -> str:
        """Get current forecast data as context for AI"""
        forecast_summary = self.forecast_service.get_forecast_summary(7)
        
        context = f"""
            Current Restaurant Forecasting Data Summary:

            Historical Sales (Last 7 days):
            - Average daily sales: {forecast_summary['avg_historical_sales']:.0f} items
            - Sales trend: {forecast_summary['sales_trend']}

            7-Day Forecast:
            - Predicted average daily sales: {forecast_summary['avg_forecast_sales']:.0f} items
            - Expected range: {forecast_summary['forecast_lower']:.0f} to {forecast_summary['forecast_upper']:.0f}

            Top 5 Ingredient Requirements (Next 7 days):
            {forecast_summary['top_ingredients']}

            Total Estimated Purchase Cost: ${forecast_summary['total_cost']:.2f}
            """
        return context
    
    def chat(self, message: str, history: List[Tuple[str, str]]) -> str:
        """Chat with OPEN API for forecasting insights"""
        if not self.client:
            return (
                "AI features are not available. "
                "Please set openai_api_key in your .env file."
            )
        
        try:
            # Get current forecast context
            context = self.get_forecast_context()

            print("Context for AI:", context, 'Content data startted')

            print("Context for AI:", context , 'Content data')
            
            # Build conversation history (Gradio messages mode compatible)
            messages = []

            # 1️⃣ System prompt FIRST (once)
            messages.append({
                "role": "system",
                "content": self._get_system_prompt()
            })

            # 2️⃣ Copy chat history directly (NO unpacking)
            for msg in history:
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })

            # 3️⃣ Add current user message
            messages.append({
                "role": "user",
                "content": message if not context else f"{context}\n\n{message}"
            })

            
            # Call Open API
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            return f"Error communicating with AI: {str(e)}"
    
    @staticmethod
    def _get_system_prompt() -> str:
        """Get system prompt for OpenAI chat"""
        return """You are an expert restaurant operations and demand forecasting assistant. 
You help restaurant managers understand their sales forecasts, optimize purchasing decisions, 
and manage inventory effectively. Provide practical, actionable insights based on the data provided.
Be concise but helpful. Use the forecast data to answer questions about expected demand, 
purchasing needs, and inventory management."""
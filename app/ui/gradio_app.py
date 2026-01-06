# ============================================
# FILE: app/ui/gradio_app.py
# ============================================
"""Gradio user interface"""
import pandas as pd
import gradio as gr
import plotly.graph_objects as go
from app.services.ai_service import AIService
from app.services.forecast_service import ForecastService
from app.models.forecasting import ForecastModel

class GradioInterface:
    """Gradio interface manager"""
    
    def __init__(self):
        self.ai_service = AIService()
        self.forecast_service = ForecastService()
        self.forecast_model = ForecastModel()
    
    def create_forecast_plot(self, days_ahead: int = 7) -> go.Figure:
        """Create interactive forecast visualization"""
        forecast_df, historical_df = self.forecast_model.forecast_sales(days_ahead)
        
        # Ensure datetime types
        forecast_df['ds'] = pd.to_datetime(forecast_df['ds'])
        historical_df['ds'] = pd.to_datetime(historical_df['ds'])
        
        fig = go.Figure()
        
        # Historical data
        fig.add_trace(go.Scatter(
            x=historical_df['ds'],
            y=historical_df['y'],
            mode='markers',
            name='Historical Sales',
            marker=dict(color='blue', size=6)
        ))
        
        # Get max historical date for comparison
        max_historical_date = historical_df['ds'].max()
        
        # Forecast - filter for future dates only
        forecast_future = forecast_df[forecast_df['ds'] > max_historical_date]
        
        fig.add_trace(go.Scatter(
            x=forecast_future['ds'],
            y=forecast_future['yhat'],
            mode='lines+markers',
            name='Forecast',
            line=dict(color='red', width=2)
        ))
        
        # Confidence interval
        fig.add_trace(go.Scatter(
            x=forecast_future['ds'].tolist() + forecast_future['ds'].tolist()[::-1],
            y=forecast_future['yhat_upper'].tolist() + forecast_future['yhat_lower'].tolist()[::-1],
            fill='toself',
            fillcolor='rgba(255,0,0,0.2)',
            line=dict(color='rgba(255,255,255,0)'),
            name='Confidence Interval',
            showlegend=True
        ))
        
        fig.update_layout(
            title=f'{days_ahead}-Day Sales Forecast',
            xaxis_title='Date',
            yaxis_title='Items Sold',
            hovermode='x unified',
            height=500
        )
        
        return fig
    
    def get_recommendations_table(self, days: int = 7):
        """Get purchase recommendations as table"""
        ingredient_forecast = self.forecast_model.forecast_ingredients(days)
        recommendations = self.forecast_model.calculate_purchase_recommendations(
            ingredient_forecast
        )
        total = f"${recommendations['estimated_cost'].sum():.2f}"
        return recommendations, total
    
    # def respond_to_chat(self, message: str, chat_history):
    #     """Handle chat response"""
    #     bot_message = self.ai_service.chat(message, chat_history)
    #     chat_history.append((message, bot_message))

    #     print(f"User: {message}\nAI: {bot_message}\n---");
    #     return "", chat_history
    
    def respond_to_chat(self, message: str, chat_history):
        if chat_history is None:
            chat_history = []

        # Call AI (must return STRING)
        bot_message = str(self.ai_service.chat(message, chat_history))

        # Append USER message
        chat_history.append({
            "role": "user",
            "content": message
        })

        # Append ASSISTANT message
        chat_history.append({
            "role": "assistant",
            "content": bot_message
        })

        print(f"User: {message}\nAI: {bot_message}\n---")

        return "", chat_history

    def respond_to_chat(self, message: str, chat_history):
        if chat_history is None:
            chat_history = []

        # Call AI (must return STRING)
        bot_message = str(self.ai_service.chat(message, chat_history))

        # Append USER message
        chat_history.append({
            "role": "user",
            "content": message
        })

        # Append ASSISTANT message
        chat_history.append({
            "role": "assistant",
            "content": bot_message
        })

        print(f"User: {message}\nAI: {bot_message}\n---")

        return "", chat_history


    
    def create_app(self) -> gr.Blocks:
        """Create Gradio application"""
        
        with gr.Blocks(
            title="Restaurant Demand Forecasting Assistant"
        ) as demo:
            gr.Markdown("# 🍽️ Restaurant Demand Forecasting Assistant")
            gr.Markdown(
                "Get AI-powered insights on demand forecasting and purchasing recommendations"
            )
            
            with gr.Tab("💬 Chat Assistant"):
                chatbot = gr.Chatbot(
                    height=400,
                    label="Forecast Assistant",
                )
                # chatbot = gr.Chatbot(height=400, label="Forecast Assistant")
                msg = gr.Textbox(
                    label="Ask me anything about forecasts, purchasing, or inventory",
                    placeholder="e.g., 'What should I order for next week?'"
                )

                send_btn = gr.Button("Submit", size="lg", variant="secondary", min_width=100)
                # clear = gr.Button("Clear Chat")

                
                gr.Examples(
                    examples=[
                        "What are the sales predictions for next week?",
                        "Which ingredients should I prioritize ordering?",
                        "What's the total cost for next week's purchases?",
                        "Are weekend sales higher than weekdays?",
                        "What's the most expensive ingredient to stock?"
                    ],
                    inputs=msg
                )

                

                send_btn.click(self.respond_to_chat, [msg, chatbot], [msg, chatbot])
                
                msg.submit(self.respond_to_chat, [msg, chatbot], [msg, chatbot])
                # clear.click(lambda: [], None, chatbot, queue=False)
            
            with gr.Tab("📊 Forecast Visualization"):
                days_slider = gr.Slider(
                    minimum=3,
                    maximum=30,
                    value=7,
                    step=1,
                    label="Forecast Days Ahead"
                )
                plot_button = gr.Button("Generate Forecast", variant="primary")
                forecast_plot = gr.Plot(label="Sales Forecast")
                
                plot_button.click(
                    fn=self.create_forecast_plot,
                    inputs=[days_slider],
                    outputs=[forecast_plot]
                )
                
                demo.load(
                    fn=self.create_forecast_plot,
                    inputs=[days_slider],
                    outputs=[forecast_plot]
                )
            
            with gr.Tab("🛒 Purchase Recommendations"):
                days_purchase = gr.Slider(
                    minimum=3,
                    maximum=30,
                    value=7,
                    step=1,
                    label="Purchase Planning Period (Days)"
                )
                refresh_button = gr.Button(
                    "Refresh Recommendations",
                    variant="primary"
                )
                recommendations_table = gr.Dataframe(
                    label="Ingredient Purchase Recommendations"
                )
                total_cost = gr.Textbox(label="Total Estimated Cost")
                
                refresh_button.click(
                    fn=self.get_recommendations_table,
                    inputs=[days_purchase],
                    outputs=[recommendations_table, total_cost]
                )
                
                demo.load(
                    fn=self.get_recommendations_table,
                    inputs=[days_purchase],
                    outputs=[recommendations_table, total_cost]
                )
            
            with gr.Tab("ℹ️ About"):
                gr.Markdown("""
                ## Restaurant Demand Forecasting System
                
                This application uses AI and machine learning to help you:
                
                - 📈 **Forecast Sales**: Predict customer demand
                - 🛒 **Optimize Purchasing**: Get data-driven recommendations
                - 💰 **Control Costs**: Minimize waste while ensuring stock
                - 🤖 **AI Insights**: Chat with an AI assistant
                
                ### Tech Stack:
                - FastAPI + Gradio for UI
                - PostgreSQL for data storage
                - Prophet for forecasting
                - Claude AI for intelligent insights
                - Plotly for visualizations
                """)
        
        return demo
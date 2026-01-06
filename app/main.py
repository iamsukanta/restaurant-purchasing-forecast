# ============================================
# FILE: app/main.py
# ============================================
"""FastAPI main application"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import gradio as gr
from app.api.routes import router
from app.ui.gradio_app import GradioInterface
from app.config import get_settings

settings = get_settings()

def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    
    app = FastAPI(
        title="Restaurant Forecasting API",
        description="AI-powered demand forecasting for restaurants",
        version="1.0.0"
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include API routes
    app.include_router(router)
    
    # Create and mount Gradio interface
    gradio_interface = GradioInterface()
    gradio_app = gradio_interface.create_app()
    app = gr.mount_gradio_app(app, gradio_app, path="/")
    
    return app


# Provide a module-level `app` for servers that don't use the factory form
# (e.g. if Uvicorn is invoked as `uvicorn app.main:app`). This keeps compatibility
# with both `app.main:create_app --factory` and `app.main:app` usage.
app = create_app()
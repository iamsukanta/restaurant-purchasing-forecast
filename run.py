import uvicorn
from app.main import create_app
from app.config import get_settings

if __name__ == "__main__":
    settings = get_settings()
    app = create_app()
    
    print("🚀 Starting Restaurant Forecasting Application...")
    print(f"📊 Access the app at: http://{settings.app_host}:{settings.app_port}")
    print(f"🔌 API docs at: http://{settings.app_host}:{settings.app_port}/docs")
    
    uvicorn.run(
        "app.main:create_app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug,
        factory=True  # 👈 IMPORTANT
    )
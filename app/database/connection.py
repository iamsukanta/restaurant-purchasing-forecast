# ============================================
# FILE: app/database/connection.py
# ============================================
"""Database connection management"""

from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool
from sqlalchemy.engine import Engine
from app.config import get_settings

settings = get_settings()

class Database:
    """Database connection manager"""
    
    _engine: Engine = None
    
    @classmethod
    def get_engine(cls) -> Engine:
        """Get or create database engine"""
        if cls._engine is None:
            cls._engine = create_engine(
                settings.database_url,
                poolclass=NullPool,
                echo=settings.debug
            )
        return cls._engine
    
    @classmethod
    def get_connection(cls):
        """Get database connection context manager"""
        engine = cls.get_engine()
        return engine.connect()
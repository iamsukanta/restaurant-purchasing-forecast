# ============================================
# FILE: app/database/queries.py
# ============================================
"""SQL queries for data retrieval"""

import pandas as pd
from app.database.connection import Database

class DatabaseQueries:
    """Database query operations"""
    
    @staticmethod
    def get_historical_sales(days: int = 180) -> pd.DataFrame:
        """Fetch historical sales data"""
        query = """
        SELECT 
            sale_date as ds,
            SUM(quantity_sold) as y,
            day_of_week,
            is_weekend,
            is_holiday
        FROM daily_sales
        WHERE sale_date >= CURRENT_DATE - INTERVAL '{} days'
        GROUP BY sale_date, day_of_week, is_weekend, is_holiday
        ORDER BY sale_date
        """.format(days)
        
        with Database.get_connection() as conn:
            return pd.read_sql(query, conn)
    
    @staticmethod
    def get_ingredient_consumption(days: int = 180) -> pd.DataFrame:
        """Fetch ingredient consumption data"""
        query = """
        SELECT 
            ds.sale_date,
            i.ingredient_name,
            i.unit,
            SUM(ds.quantity_sold * ri.quantity_needed) as consumed
        FROM daily_sales ds
        JOIN recipe_ingredients ri ON ds.item_id = ri.item_id
        JOIN ingredients i ON ri.ingredient_id = i.ingredient_id
        WHERE ds.sale_date >= CURRENT_DATE - INTERVAL '{} days'
        GROUP BY ds.sale_date, i.ingredient_name, i.unit
        ORDER BY ds.sale_date
        """.format(days)
        
        with Database.get_connection() as conn:
            return pd.read_sql(query, conn)
    
    @staticmethod
    def get_menu_items() -> pd.DataFrame:
        """Fetch menu items"""
        query = "SELECT * FROM menu_items"
        with Database.get_connection() as conn:
            return pd.read_sql(query, conn)
    
    @staticmethod
    def get_ingredients() -> pd.DataFrame:
        """Fetch ingredients"""
        query = "SELECT * FROM ingredients"
        with Database.get_connection() as conn:
            return pd.read_sql(query, conn)
    
    @staticmethod
    def get_external_factors(days: int = 180) -> pd.DataFrame:
        """Fetch external factors"""
        query = """
        SELECT * FROM external_factors
        WHERE factor_date >= CURRENT_DATE - INTERVAL '{} days'
        ORDER BY factor_date
        """.format(days)
        
        with Database.get_connection() as conn:
            return pd.read_sql(query, conn)
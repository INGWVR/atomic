"""
Dependencies для FastAPI endpoints сервиса каталога игр.
"""

from typing import Generator
from fastapi import Depends
from sqlalchemy.orm import Session

from database import get_db
from .service import CatalogService


def get_catalog_service(db: Session = Depends(get_db)) -> CatalogService:
    """
    Dependency для получения экземпляра CatalogService.
    
    Args:
        db: Сессия базы данных
        
    Returns:
        CatalogService: Экземпляр сервиса каталога
    """
    return CatalogService(db)


def check_database_health() -> bool:
    """
    Проверка доступности базы данных.
    
    Returns:
        bool: True если база данных доступна
    """
    try:
        from database import get_db_session
        with get_db_session() as session:
            session.execute("SELECT 1")
        return True
    except Exception as e:
        print(f"Database health check failed: {e}")
        return False


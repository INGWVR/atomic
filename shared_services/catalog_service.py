"""
Общий сервис для работы с каталогом игр.

Предоставляет функции для прямого доступа к данным каталога
без HTTP запросов между микросервисами.
"""

from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session, joinedload
from database import get_db_session
from database.models import Game, Developer, Genre, Platform


class CatalogService:
    """
    Общий сервис для работы с каталогом игр.
    
    Предоставляет функции для прямого доступа к данным каталога
    без необходимости HTTP запросов между микросервисами.
    """
    
    def __init__(self):
        """Инициализация сервиса."""
        pass
    
    def _get_db_session(self) -> Session:
        """Получение сессии базы данных."""
        return get_db_session()
    
    def get_game_by_id(self, game_id: str) -> Optional[Dict[str, Any]]:
        """
        Получение игры по ID.
        
        Args:
            game_id: ID игры
            
        Returns:
            Словарь с данными игры или None если не найдена
        """
        db = self._get_db_session()
        try:
            game = db.query(Game).options(
                joinedload(Game.developer),
                joinedload(Game.genres),
                joinedload(Game.platforms)
            ).filter(
                Game.id == game_id,
                Game.is_active == True
            ).first()
            
            if not game:
                return None
            
            # Преобразуем в словарь для совместимости с HTTP API
            return {
                "id": game.id,
                "title": game.title,
                "description": game.description,
                "price": float(game.price),
                "release_year": game.release_year,
                "publisher": game.publisher,
                "steam_app_id": game.steam_app_id,
                "metacritic_score": game.metacritic_score,
                "is_featured": game.is_featured,
                "cover_image_url": game.cover_image_url,
                "developer": {
                    "id": game.developer.id,
                    "name": game.developer.name,
                    "description": game.developer.description
                } if game.developer else None,
                "genres": [
                    {
                        "id": genre.id,
                        "name": genre.name,
                        "slug": genre.slug,
                        "description": genre.description
                    }
                    for genre in game.genres
                ],
                "platforms": [
                    {
                        "id": platform.id,
                        "name": platform.name,
                        "slug": platform.slug
                    }
                    for platform in game.platforms
                ]
            }
        finally:
            db.close()
    
    def get_games(self) -> List[Dict[str, Any]]:
        """
        Получение списка всех игр.
        
        Returns:
            Список игр в формате словарей
        """
        db = self._get_db_session()
        try:
            games = db.query(Game).options(
                joinedload(Game.developer),
                joinedload(Game.genres),
                joinedload(Game.platforms)
            ).filter(
                Game.is_active == True
            ).all()
            
            result = []
            for game in games:
                result.append({
                    "id": game.id,
                    "title": game.title,
                    "description": game.description,
                    "price": float(game.price),
                    "release_year": game.release_year,
                    "publisher": game.publisher,
                    "steam_app_id": game.steam_app_id,
                    "metacritic_score": game.metacritic_score,
                    "is_featured": game.is_featured,
                    "cover_image_url": game.cover_image_url,
                    "developer": {
                        "id": game.developer.id,
                        "name": game.developer.name,
                        "description": game.developer.description
                    } if game.developer else None,
                    "genres": [
                        {
                            "id": genre.id,
                            "name": genre.name,
                            "slug": genre.slug,
                            "description": genre.description
                        }
                        for genre in game.genres
                    ],
                    "platforms": [
                        {
                            "id": platform.id,
                            "name": platform.name,
                            "slug": platform.slug
                        }
                        for platform in game.platforms
                    ]
                })
            
            return result
        finally:
            db.close()
    
    def update_game_description(self, game_id: str, description: str) -> bool:
        """
        Обновление описания игры.
        
        Args:
            game_id: ID игры
            description: Новое описание
            
        Returns:
            True если обновление прошло успешно, False если игра не найдена
        """
        db = self._get_db_session()
        try:
            game = db.query(Game).filter(
                Game.id == game_id,
                Game.is_active == True
            ).first()
            
            if not game:
                return False
            
            game.description = description
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False
        finally:
            db.close()

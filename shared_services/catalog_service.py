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
    
    def create_game(self, game_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Создание новой игры.
        
        Args:
            game_data: Данные игры для создания
            
        Returns:
            Словарь с данными созданной игры или None если произошла ошибка
        """
        import logging
        logger = logging.getLogger(__name__)
        
        db = self._get_db_session()
        try:
            logger.info(f"🎮 Создаем игру: {game_data.get('title')}")
            
            # Создаем новую игру (только обязательные поля в __init__)
            new_game = Game(
                title=game_data.get("title"),
                developer_id=game_data.get("developer_id"),
                price=game_data.get("price", 0.0),
                description=game_data.get("description", ""),
                cover_image_url=game_data.get("cover_image_url")
            )
            
            # Добавляем дополнительные поля
            if game_data.get("release_year"):
                new_game.release_year = game_data["release_year"]
            if game_data.get("publisher"):
                new_game.publisher = game_data["publisher"]
            if game_data.get("steam_app_id"):
                new_game.steam_app_id = game_data["steam_app_id"]
            if game_data.get("metacritic_score"):
                new_game.metacritic_score = game_data["metacritic_score"]
            if "is_featured" in game_data:
                new_game.is_featured = game_data["is_featured"]
            
            db.add(new_game)
            db.flush()  # Получаем ID не коммитя
            
            # Обрабатываем жанры (genre_ids может быть список slug'ов)
            if "genre_ids" in game_data and game_data["genre_ids"]:
                logger.info(f"🏷️ Добавляем жанры: {game_data['genre_ids']}")
                genre_ids = game_data["genre_ids"]
                
                # Получаем жанры по slug или id
                genres = db.query(Genre).filter(
                    (Genre.slug.in_(genre_ids)) | (Genre.id.in_(genre_ids))
                ).all()
                
                logger.info(f"✅ Найдено жанров: {len(genres)}")
                new_game.genres = genres
            
            # Обрабатываем платформы (platform_ids может быть список slug'ов)
            if "platform_ids" in game_data and game_data["platform_ids"]:
                logger.info(f"🎮 Добавляем платформы: {game_data['platform_ids']}")
                platform_ids = game_data["platform_ids"]
                
                # Получаем платформы по slug или id
                platforms = db.query(Platform).filter(
                    (Platform.slug.in_(platform_ids)) | (Platform.id.in_(platform_ids))
                ).all()
                
                logger.info(f"✅ Найдено платформ: {len(platforms)}")
                new_game.platforms = platforms
            
            db.commit()
            db.refresh(new_game)
            
            logger.info(f"✅ Игра создана: {new_game.id}")
            
            # Возвращаем созданную игру
            return self.get_game_by_id(new_game.id)
            
        except Exception as e:
            db.rollback()
            logger.exception(f"❌ Ошибка создания игры:")
            return None
        finally:
            db.close()
    
    def update_game(self, game_id: str, game_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Обновление игры.
        
        Args:
            game_id: ID игры
            game_data: Данные для обновления
            
        Returns:
            Словарь с данными обновленной игры или None если игра не найдена
        """
        db = self._get_db_session()
        try:
            game = db.query(Game).filter(
                Game.id == game_id,
                Game.is_active == True
            ).first()
            
            if not game:
                return None
            
            # Обновляем поля игры
            if "title" in game_data:
                game.title = game_data["title"]
            if "description" in game_data:
                game.description = game_data["description"]
            if "price" in game_data:
                game.price = game_data["price"]
            if "release_year" in game_data:
                game.release_year = game_data["release_year"]
            if "publisher" in game_data:
                game.publisher = game_data["publisher"]
            if "developer_id" in game_data:
                game.developer_id = game_data["developer_id"]
            if "steam_app_id" in game_data:
                game.steam_app_id = game_data["steam_app_id"]
            if "metacritic_score" in game_data:
                game.metacritic_score = game_data["metacritic_score"]
            if "is_featured" in game_data:
                game.is_featured = game_data["is_featured"]
            if "cover_image_url" in game_data:
                game.cover_image_url = game_data["cover_image_url"]
            
            # Обрабатываем жанры
            if "genre_ids" in game_data and game_data["genre_ids"] is not None:
                genres = db.query(Genre).filter(
                    Genre.id.in_(game_data["genre_ids"])
                ).all()
                # Явно очищаем старые жанры перед установкой новых
                game.genres.clear()
                game.genres = genres
            
            # Обрабатываем платформы
            if "platform_ids" in game_data and game_data["platform_ids"] is not None:
                platforms = db.query(Platform).filter(
                    Platform.id.in_(game_data["platform_ids"])
                ).all()
                # Явно очищаем старые платформы перед установкой новых
                game.platforms.clear()
                game.platforms = platforms
            
            db.commit()
            db.refresh(game)
            
            # Возвращаем обновленную игру
            return self.get_game_by_id(game_id)
            
        except Exception as e:
            db.rollback()
            print(f"Ошибка обновления игры: {e}")
            return None
        finally:
            db.close()
    
    def delete_game(self, game_id: str) -> bool:
        """
        Удаление игры (мягкое удаление).
        
        Args:
            game_id: ID игры
            
        Returns:
            True если удаление прошло успешно, False если игра не найдена
        """
        db = self._get_db_session()
        try:
            game = db.query(Game).filter(
                Game.id == game_id,
                Game.is_active == True
            ).first()
            
            if not game:
                return False
            
            # Мягкое удаление
            game.is_active = False
            db.commit()
            return True
            
        except Exception:
            db.rollback()
            return False
        finally:
            db.close()
    
    def get_all_developers(self) -> List[Dict[str, Any]]:
        """
        Получение списка всех разработчиков.
        
        Returns:
            Список разработчиков в формате словарей
        """
        db = self._get_db_session()
        try:
            developers = db.query(Developer).all()
            
            result = []
            for dev in developers:
                result.append({
                    "id": dev.id,
                    "name": dev.name,
                    "description": dev.description
                })
            
            return result
        finally:
            db.close()
    
    def create_developer(self, developer_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Создание нового разработчика.
        
        Args:
            developer_data: Данные разработчика
            
        Returns:
            Словарь с данными созданного разработчика или None если произошла ошибка
        """
        db = self._get_db_session()
        try:
            new_developer = Developer(
                name=developer_data.get("name"),
                description=developer_data.get("description", "")
            )
            
            db.add(new_developer)
            db.commit()
            db.refresh(new_developer)
            
            return {
                "id": new_developer.id,
                "name": new_developer.name,
                "description": new_developer.description
            }
            
        except Exception as e:
            db.rollback()
            print(f"Ошибка создания разработчика: {e}")
            return None
        finally:
            db.close()
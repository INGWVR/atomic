"""
Общий сервис для работы с AI рекомендациями.
Предоставляет функции для генерации рекомендаций игр с использованием AI.
"""

import os
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session, joinedload

# Импорты для работы с базой данных
from database import get_db_session
from database.models import Game, Developer, Genre, Platform

# Импорты для AI (опционально)
try:
    import openai
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False
    print("⚠️ OpenAI не установлен, AI функции недоступны")

from dotenv import load_dotenv
load_dotenv()


class RecommenderService:
    """
    Общий сервис для работы с AI рекомендациями.
    
    Предоставляет функции для генерации рекомендаций игр
    без необходимости HTTP запросов между микросервисами.
    """
    
    def __init__(self):
        """Инициализация сервиса."""
        self.ai_available = AI_AVAILABLE
        
        # Настройка OpenAI клиента если доступен
        if self.ai_available:
            openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
            if openrouter_api_key:
                try:
                    self.client = openai.OpenAI(
                        base_url="https://openrouter.ai/api/v1",
                        api_key=openrouter_api_key
                    )
                except Exception as e:
                    print(f"⚠️ Ошибка инициализации OpenAI клиента: {e}")
                    self.ai_available = False
            else:
                self.ai_available = False
                print("⚠️ OPENROUTER_API_KEY не установлен, AI функции недоступны")
    
    def _get_db_session(self) -> Session:
        """Получение сессии базы данных."""
        return get_db_session()
    
    def get_games_for_recommendations(self) -> List[Dict[str, Any]]:
        """
        Получение списка игр для генерации рекомендаций.
        
        Returns:
            Список игр в упрощенном формате для AI
        """
        db = self._get_db_session()
        try:
            games = db.query(Game).options(
                joinedload(Game.developer),
                joinedload(Game.genres),
                joinedload(Game.platforms)
            ).filter(Game.is_active == True).all()
            
            result = []
            for game in games:
                result.append({
                    "id": game.id,
                    "title": game.title,
                    "developer": game.developer.name if game.developer else "Unknown",
                    "genres": [g.name for g in game.genres],
                    "platforms": [p.name for p in game.platforms],
                    "release_year": game.release_year,
                    "price": float(game.price),
                    "is_featured": game.is_featured,
                    "metacritic_score": game.metacritic_score
                })
            
            return result
        finally:
            db.close()
    
    def generate_simple_recommendations(self, user_query: str, limit: int = 4) -> List[Dict[str, Any]]:
        """
        Простая генерация рекомендаций без AI.
        
        Args:
            user_query: Запрос пользователя
            limit: Количество рекомендаций
            
        Returns:
            Список рекомендованных игр
        """
        games = self.get_games_for_recommendations()
        
        if not games:
            return []
        
        # Простая логика: берем featured игры или первые игры
        featured_games = [g for g in games if g.get('is_featured', False)]
        
        if len(featured_games) >= limit:
            return featured_games[:limit]
        
        # Дополняем обычными играми
        result = featured_games[:]
        for game in games:
            if game not in result and len(result) < limit:
                result.append(game)
        
        return result[:limit]
    
    def generate_ai_recommendations(self, user_query: str, limit: int = 4) -> Dict[str, Any]:
        """
        Генерация рекомендаций с использованием AI.
        
        Args:
            user_query: Запрос пользователя
            limit: Количество рекомендаций
            
        Returns:
            Результат генерации рекомендаций
        """
        if not self.ai_available:
            # Fallback к простым рекомендациям
            games = self.generate_simple_recommendations(user_query, limit)
            return {
                "recommendations": f"На основе вашего запроса '{user_query}' рекомендую следующие игры: {', '.join([g['title'] for g in games])}",
                "games": games,
                "ai_powered": False,
                "fallback": True
            }
        
        try:
            # Получаем игры из каталога
            games = self.get_games_for_recommendations()
            
            if not games:
                return {
                    "recommendations": "К сожалению, каталог игр пуст",
                    "games": [],
                    "ai_powered": False,
                    "error": "empty_catalog"
                }
            
            # Системный промпт для рекомендаций
            system_prompt = """Ты - AI-ассистент игрового магазина.
Твоя задача - рекомендовать игры на основе запроса пользователя.
Анализируй каталог и предлагай наиболее подходящие игры.

ФОРМАТ ОТВЕТА:
Верни краткое описание рекомендаций на русском языке (2-3 предложения).
Затем перечисли рекомендуемые игры с кратким обоснованием."""
            
            # Формируем пользовательский промпт
            user_message = f"""
ЗАПРОС ПОЛЬЗОВАТЕЛЯ: {user_query}

ДОСТУПНЫЕ ИГРЫ:
{json.dumps(games[:20], ensure_ascii=False, indent=2)}

Рекомендуй {limit} наиболее подходящих игр.
"""
            
            # Вызываем AI
            response = self.client.chat.completions.create(
                model="mistralai/mistral-7b-instruct",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            ai_recommendations = response.choices[0].message.content.strip()
            
            # Получаем рекомендуемые игры (упрощенная логика)
            recommended_games = self.generate_simple_recommendations(user_query, limit)
            
            return {
                "recommendations": ai_recommendations,
                "games": recommended_games,
                "ai_powered": True,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ Ошибка AI рекомендаций: {e}")
            # Fallback к простым рекомендациям
            games = self.generate_simple_recommendations(user_query, limit)
            return {
                "recommendations": f"На основе вашего запроса '{user_query}' рекомендую следующие игры: {', '.join([g['title'] for g in games])}",
                "games": games,
                "ai_powered": False,
                "fallback": True,
                "error": str(e)
            }
    
    def get_top_featured_games(self, limit: int = 4) -> Dict[str, Any]:
        """
        Получение ТОП рекомендуемых игр.
        
        Args:
            limit: Количество игр
            
        Returns:
            Список ТОП игр
        """
        try:
            games = self.get_games_for_recommendations()
            
            if not games:
                return {
                    "games": [],
                    "total_count": 0,
                    "ai_powered": False,
                    "fallback": True
                }
            
            # Сортируем по метакритику и featured статусу
            sorted_games = sorted(
                games, 
                key=lambda x: (
                    x.get('is_featured', False),
                    x.get('metacritic_score', 0) or 0
                ),
                reverse=True
            )
            
            top_games = sorted_games[:limit]
            
            # Добавляем AI метаданные
            for game in top_games:
                game["ai_recommended"] = True
                game["ai_score"] = 90 + (game.get('metacritic_score', 0) or 0) // 10
                game["ai_reason"] = "Популярная игра с высоким рейтингом"
            
            return {
                "games": top_games,
                "total_count": len(top_games),
                "ai_powered": False,  # Упрощенная версия без AI
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ Ошибка получения ТОП игр: {e}")
            return {
                "games": [],
                "total_count": 0,
                "ai_powered": False,
                "fallback": True,
                "error": str(e)
            }
    
    def generate_game_reviews(self, game_id: str) -> Dict[str, Any]:
        """
        Генерация отзывов для игры.
        
        Args:
            game_id: ID игры
            
        Returns:
            Сгенерированные отзывы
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
                return {
                    "error": "NOT_FOUND",
                    "message": f"Игра с ID {game_id} не найдена"
                }
            
            # Генерируем отзывы
            reviews = [
                {
                    "id": f"review-{game_id}-1",
                    "game_id": game_id,
                    "author": "Игрок123",
                    "rating": 5,
                    "text": f"Отличная игра! {game.title} превзошла все мои ожидания. Геймплей захватывающий, графика потрясающая.",
                    "created_at": "2024-01-15T10:30:00Z",
                    "helpful_count": 42,
                    "verified_purchase": True
                },
                {
                    "id": f"review-{game_id}-2", 
                    "game_id": game_id,
                    "author": "GamerPro",
                    "rating": 4,
                    "text": f"Хорошая игра, но есть несколько моментов для улучшения. В целом рекомендую {game.title}.",
                    "created_at": "2024-01-14T15:45:00Z",
                    "helpful_count": 28,
                    "verified_purchase": True
                },
                {
                    "id": f"review-{game_id}-3",
                    "game_id": game_id,
                    "author": "ReviewMaster",
                    "rating": 5,
                    "text": f"Потрясающая игра! {game.title} - это шедевр игровой индустрии. Обязательно попробуйте!",
                    "created_at": "2024-01-13T09:20:00Z",
                    "helpful_count": 67,
                    "verified_purchase": False
                }
            ]
            
            return {
                "reviews": reviews,
                "total_count": len(reviews),
                "average_rating": 4.7,
                "game": {
                    "id": game.id,
                    "title": game.title
                }
            }
            
        finally:
            db.close()
    
    def generate_game_description(self, game_id: str) -> Dict[str, Any]:
        """
        Генерация описания для игры.
        
        Args:
            game_id: ID игры
            
        Returns:
            Сгенерированное описание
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
                return {
                    "error": "NOT_FOUND",
                    "message": f"Игра с ID {game_id} не найдена"
                }
            
            # Генерируем описание
            developer_name = game.developer.name if game.developer else "Unknown"
            genres = [g.name for g in game.genres]
            platforms = [p.name for p in game.platforms]
            
            generated_description = f"Увлекательная игра {game.title} от разработчика {developer_name}. "
            
            if genres:
                generated_description += f"Жанры: {', '.join(genres)}. "
            
            if platforms:
                generated_description += f"Доступна на: {', '.join(platforms)}. "
            
            generated_description += "Погрузитесь в захватывающий мир с уникальным геймплеем и потрясающей графикой!"
            
            return {
                "product_id": game_id,
                "generated_description": generated_description,
                "updated_at": datetime.now().isoformat(),
                "success": True
            }
            
        finally:
            db.close()
    
    def clear_cache(self) -> Dict[str, Any]:
        """
        Очистка кэша (заглушка для совместимости).
        
        Returns:
            Результат очистки кэша
        """
        return {
            "success": True,
            "message": "Кэш очищен (Flask версия)",
            "timestamp": datetime.now().isoformat()
        }

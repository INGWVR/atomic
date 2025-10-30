"""
Общий сервис для работы с AI рекомендациями.
Предоставляет функции для генерации рекомендаций игр с использованием AI.
"""

import os
import json
import logging
import traceback
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session, joinedload

# Настройка логирования
logger = logging.getLogger(__name__)

# Импорты для работы с базой данных
from database import get_db_session
from database.models import Game, Developer, Genre, Platform

# Импорты для AI (опционально)
try:
    import openai
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False
    logger.warning("⚠️ OpenAI не установлен, AI функции недоступны")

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
        
        # Инициализируем PromptsService для получения промптов из БД
        from shared_services.prompts_service import PromptsService
        self.prompts_service = PromptsService()
        
        # Настройка OpenAI клиента если доступен
        if self.ai_available:
            openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
            if openrouter_api_key:
                try:
                    logger.info(f"🔧 DEBUG: Инициализация OpenAI клиента...")
                    logger.info(f"🔧 DEBUG: OpenAI version: {openai.__version__}")
                    logger.info(f"🔧 DEBUG: API key prefix: {openrouter_api_key[:15]}...")
                    
                    self.client = openai.OpenAI(
                        base_url="https://openrouter.ai/api/v1",
                        api_key=openrouter_api_key
                    )
                    
                    logger.info("✅ OpenAI клиент успешно инициализирован!")
                except Exception as e:
                    logger.error(f"⚠️ Ошибка инициализации OpenAI клиента: {e}")
                    logger.error(f"🔧 DEBUG: Exception type: {type(e).__name__}")
                    logger.error(f"🔧 DEBUG: OpenAI file location: {openai.__file__}")
                    logger.debug(f"🔧 DEBUG: Full traceback:")
                    logger.debug(traceback.format_exc())
                    self.ai_available = False
            else:
                self.ai_available = False
                logger.warning("⚠️ OPENROUTER_API_KEY не установлен, AI функции недоступны")
    
    def _get_db_session(self) -> Session:
        """Получение сессии базы данных."""
        return get_db_session()
    
    def get_games_for_recommendations(self) -> List[Dict[str, Any]]:
        """
        Получение списка игр для генерации рекомендаций.
        
        Returns:
            Список игр в полном формате для фронтенда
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
                    "description": game.description,
                    "cover_image_url": game.cover_image_url,
                    "developer": {
                        "id": game.developer.id if game.developer else None,
                        "name": game.developer.name if game.developer else "Unknown"
                    },
                    "genres": [{"id": g.id, "name": g.name, "slug": g.slug} for g in game.genres],
                    "platforms": [{"id": p.id, "name": p.name, "slug": p.slug} for p in game.platforms],
                    "release_year": game.release_year,
                    "price": float(game.price),
                    "formatted_price": f"{game.price} ₽",
                    "is_featured": game.is_featured,
                    "metacritic_score": game.metacritic_score,
                    "publisher": game.publisher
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
            
            # Получаем промпт из БД
            system_prompt = self.prompts_service.get_prompt_by_id("recommendation_prompt")
            
            if not system_prompt:
                # Fallback промпт если не найден в БД
                logger.warning("⚠️ Промпт 'recommendation_prompt' не найден в БД, используем fallback")
                system_prompt = """Ты - AI-ассистент игрового магазина.
Твоя задача - рекомендовать игры на основе запроса пользователя.
Анализируй каталог и предлагай наиболее подходящие игры.

ФОРМАТ ОТВЕТА:
Верни краткое описание рекомендаций на русском языке (2-3 предложения).
Затем перечисли рекомендуемые игры с кратким обоснованием."""
            else:
                logger.info("✅ Промпт 'recommendation_prompt' получен из БД")
            
            # Формируем пользовательский промпт
            user_message = f"""
ЗАПРОС ПОЛЬЗОВАТЕЛЯ: {user_query}

ДОСТУПНЫЕ ИГРЫ:
{json.dumps(games[:20], ensure_ascii=False, indent=2)}

Рекомендуй {limit} наиболее подходящих игр.
Верни результат в формате JSON.
"""
            
            # Вызываем AI
            response = self.client.chat.completions.create(
                model="openai/gpt-3.5-turbo",  # Более стабильная модель
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=1500,  # Увеличили лимит
                temperature=0.7,
                response_format={"type": "json_object"}  # Принудительный JSON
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
            logger.error(f"❌ Ошибка AI рекомендаций: {e}")
            # Fallback к простым рекомендациям
            games = self.generate_simple_recommendations(user_query, limit)
            return {
                "recommendations": f"На основе вашего запроса '{user_query}' рекомендую следующие игры: {', '.join([g['title'] for g in games])}",
                "games": games,
                "ai_powered": False,
                "fallback": True,
                "error": str(e)
            }
    
    def _generate_ai_recommendations(self, games: List[Dict[str, Any]], limit: int = 4) -> Optional[List[Dict[str, Any]]]:
        """
        Генерация рекомендаций с использованием AI (OpenRouter).
        
        Args:
            games: Список всех игр для анализа
            limit: Количество рекомендаций
            
        Returns:
            Список рекомендованных игр с AI метаданными
        """
        if not self.ai_available:
            return None
        
        try:
            # Формируем упрощенный список игр для AI (чтобы не превысить лимит токенов)
            games_for_ai = []
            for game in games[:20]:  # Берем первые 20 игр для анализа
                games_for_ai.append({
                    "id": game["id"],
                    "title": game["title"],
                    "developer": game.get("developer", {}).get("name", "Unknown"),
                    "genres": [g["name"] for g in game.get("genres", [])],
                    "platforms": [p["name"] for p in game.get("platforms", [])],
                    "price": game.get("price", 0),
                    "release_year": game.get("release_year"),
                    "metacritic_score": game.get("metacritic_score"),
                    "is_featured": game.get("is_featured", False)
                })
            
            # Получаем промпт из БД
            system_prompt = self.prompts_service.get_prompt_by_id("top_featured_prompt")
            
            if not system_prompt:
                # Fallback промпт если не найден в БД
                logger.warning("⚠️ Промпт 'top_featured_prompt' не найден в БД, используем fallback")
                system_prompt = """Ты - AI-эксперт по видеоиграм для игрового магазина "Атомная Лавка".

ТВОЯ ЗАДАЧА:
Проанализируй каталог игр и выбери ТОП-4 лучших игры для рекомендации на главной странице.

КРИТЕРИИ ОТБОРА:
1. Качество и известность разработчика
2. Популярность жанра
3. Разнообразие (разные жанры)
4. Актуальность и свежесть
5. Интерес для широкой аудитории

ФОРМАТ ОТВЕТА (строго JSON):
{
  "recommendations": [
    {
      "game_id": "1",
      "title": "Название игры",
      "ai_score": 95,
      "ai_reason": "Краткое обоснование (1-2 предложения)"
    }
  ]
}

ВАЖНО:
- Выбери ровно 4 игры
- ai_score от 85 до 100
- Краткие причины (до 100 символов)
- Только валидный JSON"""
            else:
                logger.info("✅ Промпт 'top_featured_prompt' получен из БД")

            # Пользовательский промпт с каталогом
            user_prompt = f"""КАТАЛОГ ИГР:
{json.dumps(games_for_ai, ensure_ascii=False, indent=2)}

Проанализируй эти игры и выбери ТОП-4 лучшие для рекомендации.
Верни результат в формате JSON."""

            # Вызываем OpenRouter AI
            logger.info("🔄 Отправляем запрос к OpenRouter AI...")
            response = self.client.chat.completions.create(
                model="openai/gpt-3.5-turbo",  # Более стабильная модель
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=2000,  # Увеличили лимит
                temperature=0.7,
                response_format={"type": "json_object"}  # Принудительный JSON
            )
            
            ai_response = response.choices[0].message.content
            logger.info(f"📥 Получен ответ от AI: {len(ai_response)} символов")
            logger.debug(f"🔧 DEBUG: Ответ AI: {ai_response}")
            
            # Парсим JSON ответ
            try:
                # Пробуем извлечь JSON из ответа
                json_start = ai_response.find('{')
                json_end = ai_response.rfind('}') + 1
                
                if json_start >= 0 and json_end > json_start:
                    json_str = ai_response[json_start:json_end]
                    ai_data = json.loads(json_str)
                    logger.debug(f"🔧 DEBUG: Распарсенный JSON: {ai_data}")
                    
                    # Пробуем оба варианта ключей: "recommendations" и "top_games"
                    recommendations = ai_data.get("recommendations") or ai_data.get("top_games", [])
                    
                    if not recommendations:
                        logger.warning(f"⚠️ AI не вернул рекомендации. Ключи в ответе: {list(ai_data.keys())}")
                        return None
                    
                    # Создаем словарь для быстрого поиска игр по ID
                    games_dict = {g["id"]: g for g in games}
                    
                    # Формируем результат
                    result = []
                    for rec in recommendations[:limit]:
                        game_id = rec.get("game_id")
                        game = games_dict.get(game_id)
                        
                        if game:
                            # Копируем игру и добавляем AI метаданные
                            game_copy = game.copy()
                            game_copy["ai_recommended"] = True
                            game_copy["ai_score"] = rec.get("ai_score", 90)
                            # Пробуем оба варианта: "ai_reason" и "reason"
                            game_copy["ai_reason"] = rec.get("ai_reason") or rec.get("reason", "Рекомендовано AI")
                            result.append(game_copy)
                    
                    return result if result else None
                else:
                    logger.warning("⚠️ Не удалось найти JSON в ответе AI")
                    return None
                    
            except json.JSONDecodeError as e:
                logger.error(f"⚠️ Ошибка парсинга JSON от AI: {e}")
                logger.debug(f"Ответ AI: {ai_response[:200]}...")
                return None
                
        except Exception as e:
            logger.error(f"❌ Ошибка вызова OpenRouter AI: {e}")
            logger.debug(traceback.format_exc())
            return None
    
    def get_top_featured_games(self, limit: int = 4) -> Dict[str, Any]:
        """
        Получение ТОП рекомендуемых игр с использованием AI.
        
        Args:
            limit: Количество игр
            
        Returns:
            Список ТОП игр с AI рекомендациями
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
            
            # Пробуем использовать AI для генерации рекомендаций
            if self.ai_available:
                try:
                    logger.info("🤖 Запускаем AI генерацию рекомендаций...")
                    ai_games = self._generate_ai_recommendations(games, limit)
                    
                    if ai_games:
                        logger.info(f"✅ AI сгенерировал {len(ai_games)} рекомендаций")
                        return {
                            "games": ai_games,
                            "total_count": len(ai_games),
                            "ai_powered": True,
                            "timestamp": datetime.now().isoformat()
                        }
                    else:
                        logger.warning("⚠️ AI не вернул рекомендации, используем fallback")
                        
                except Exception as e:
                    logger.warning(f"⚠️ Ошибка AI генерации: {e}, используем fallback")
            
            # Fallback: сортируем по метакритику и featured статусу
            logger.info("📊 Используем fallback сортировку")
            sorted_games = sorted(
                games, 
                key=lambda x: (
                    x.get('is_featured', False),
                    x.get('metacritic_score', 0) or 0
                ),
                reverse=True
            )
            
            top_games = sorted_games[:limit]
            
            # Добавляем метаданные
            for game in top_games:
                game["ai_recommended"] = False
                game["ai_score"] = 85 + (game.get('metacritic_score', 0) or 0) // 10
                game["ai_reason"] = "Популярная игра с высоким рейтингом"
            
            return {
                "games": top_games,
                "total_count": len(top_games),
                "ai_powered": False,  # Fallback версия
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Ошибка получения ТОП игр: {e}")
            return {
                "games": [],
                "total_count": 0,
                "ai_powered": False,
                "fallback": True,
                "error": str(e)
            }
    
    def _generate_ai_reviews(self, game) -> Optional[List[Dict[str, Any]]]:
        """
        Генерация отзывов через AI с использованием промпта из БД.
        
        Args:
            game: Объект Game из БД
            
        Returns:
            Список сгенерированных отзывов или None
        """
        if not self.ai_available:
            return None
        
        try:
            # Получаем промпт из БД
            system_prompt = self.prompts_service.get_prompt_by_id("steam_reviews_prompt")
            
            if not system_prompt:
                # Fallback промпт если не найден в БД
                logger.warning("⚠️ Промпт 'steam_reviews_prompt' не найден в БД, используем fallback")
                system_prompt = """Ты - AI-генератор отзывов в стиле Steam.

ТВОЯ ЗАДАЧА:
Сгенерируй 3 реалистичных отзыва на игру в стиле Steam.

ФОРМАТ ОТВЕТА (строго JSON):
{
  "reviews": [
    {
      "author": "Имя автора",
      "rating": "positive или negative",
      "review_text": "Текст отзыва (2-4 предложения)",
      "playtime_hours": число_часов,
      "helpful_count": число_лайков
    }
  ]
}

ВАЖНО:
- Отзывы должны быть разнообразными (положительные и отрицательные)
- Реалистичные имена авторов
- Естественный язык, как настоящие игроки
- Только валидный JSON"""
            else:
                logger.info("✅ Промпт 'steam_reviews_prompt' получен из БД")
            
            # Формируем данные об игре
            game_info = {
                "title": game.title,
                "developer": game.developer.name if game.developer else "Unknown",
                "genres": [g.name for g in game.genres],
                "platforms": [p.name for p in game.platforms],
                "description": game.description[:200] if game.description else "",
                "release_year": game.release_year,
                "metacritic_score": game.metacritic_score
            }
            
            # Пользовательский промпт
            user_prompt = f"""ИНФОРМАЦИЯ ОБ ИГРЕ:
{json.dumps(game_info, ensure_ascii=False, indent=2)}

Сгенерируй 3 реалистичных отзыва на эту игру в стиле Steam.
Верни результат в формате JSON."""
            
            # Вызываем OpenRouter AI
            logger.info("🔄 Отправляем запрос к OpenRouter AI для генерации отзывов...")
            response = self.client.chat.completions.create(
                model="openai/gpt-3.5-turbo",  # Более стабильная модель
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=2000,  # Увеличили лимит
                temperature=0.7,  # Немного снизили для стабильности
                response_format={"type": "json_object"}  # Принудительный JSON
            )
            
            # Проверяем, что ответ получен
            if not response.choices or len(response.choices) == 0:
                logger.error("❌ AI не вернул choices в ответе")
                logger.debug(f"🔧 DEBUG: Полный response: {response}")
                return None
            
            ai_response = response.choices[0].message.content
            
            # Проверяем, что content не пустой
            if not ai_response or len(ai_response.strip()) == 0:
                logger.error("❌ AI вернул пустой content")
                logger.debug(f"🔧 DEBUG: response.choices[0]: {response.choices[0]}")
                logger.debug(f"🔧 DEBUG: response.choices[0].message: {response.choices[0].message}")
                logger.debug(f"🔧 DEBUG: finish_reason: {response.choices[0].finish_reason if hasattr(response.choices[0], 'finish_reason') else 'N/A'}")
                return None
            
            logger.info(f"📥 Получен ответ от AI: {len(ai_response)} символов")
            logger.debug(f"🔧 DEBUG: Полный ответ AI для отзывов:\n{ai_response}")
            
            # Парсим JSON ответ
            try:
                # Убираем markdown форматирование если есть
                clean_response = ai_response.strip()
                if clean_response.startswith("```json"):
                    clean_response = clean_response.replace("```json", "").replace("```", "").strip()
                elif clean_response.startswith("```"):
                    clean_response = clean_response.replace("```", "").strip()
                
                # Пробуем извлечь JSON из ответа
                json_start = clean_response.find('{')
                json_end = clean_response.rfind('}') + 1
                
                if json_start >= 0 and json_end > json_start:
                    json_str = clean_response[json_start:json_end]
                    
                    # Попытка 1: Парсим как есть
                    try:
                        ai_data = json.loads(json_str)
                        logger.debug(f"✅ JSON распарсен успешно (попытка 1)")
                    except json.JSONDecodeError as e1:
                        logger.debug(f"⚠️ Попытка 1 не удалась: {e1}")
                        
                        # Попытка 2: Очищаем от буквальных \n и лишних пробелов
                        try:
                            import re
                            json_str_clean = json_str.replace('\\n', ' ')  # Заменяем \n на пробел
                            json_str_clean = re.sub(r'\s+', ' ', json_str_clean)  # Множественные пробелы -> один
                            json_str_clean = re.sub(r'"\s+,', '",', json_str_clean)  # Убираем пробелы перед запятыми
                            
                            logger.debug(f"🔧 DEBUG: Попытка 2 - очищенный JSON (первые 300 символов):\n{json_str_clean[:300]}")
                            ai_data = json.loads(json_str_clean)
                            logger.debug(f"✅ JSON распарсен успешно (попытка 2 - после очистки)")
                        except json.JSONDecodeError as e2:
                            logger.error(f"❌ Попытка 2 не удалась: {e2}")
                            raise  # Пробрасываем ошибку дальше
                    
                    logger.debug(f"🔧 DEBUG: Распарсенный JSON: {ai_data}")
                    
                    reviews = ai_data.get("reviews", [])
                    
                    if not reviews:
                        logger.warning("⚠️ AI не вернул отзывы")
                        return None
                    
                    logger.info(f"✅ AI вернул {len(reviews)} отзывов, обрабатываем...")
                    
                    # Формируем финальный список отзывов
                    result = []
                    for i, review in enumerate(reviews[:5], 1):  # До 5 отзывов
                        processed_review = {
                            "id": f"review-{game.id}-{i}",
                            "game_id": str(game.id),
                            "author": review.get("author", f"Игрок{i}"),
                            "rating": review.get("rating", "positive"),
                            "review_text": review.get("review_text", "Хорошая игра!"),
                            "date": review.get("date", f"{25-i} января 2024"),  # Используем дату от AI
                            "playtime_hours": review.get("playtime_hours", 30 + i*10),
                            "helpful_count": review.get("helpful_count", 50 + i*30),
                            "verified_purchase": True
                        }
                        logger.debug(f"🔧 DEBUG: Отзыв {i}: {processed_review}")
                        result.append(processed_review)
                    
                    logger.info(f"✅ Обработано {len(result)} отзывов для возврата")
                    return result if result else None
                else:
                    logger.warning("⚠️ Не удалось найти JSON в ответе AI")
                    return None
                    
            except json.JSONDecodeError as e:
                logger.error(f"⚠️ Ошибка парсинга JSON от AI: {e}")
                logger.debug(f"Ответ AI: {ai_response[:200]}...")
                return None
                
        except Exception as e:
            logger.error(f"❌ Ошибка вызова OpenRouter AI для отзывов: {e}")
            logger.debug(traceback.format_exc())
            return None
    
    def generate_game_reviews(self, game_id: str) -> Dict[str, Any]:
        """
        Генерация отзывов для игры с использованием AI.
        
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
            
            # Если AI доступен - генерируем через AI
            if self.ai_available:
                try:
                    logger.info(f"🤖 Генерируем отзывы для игры '{game.title}' через AI...")
                    ai_reviews = self._generate_ai_reviews(game)
                    
                    logger.debug(f"🔧 DEBUG: _generate_ai_reviews вернул: {type(ai_reviews)}, длина: {len(ai_reviews) if ai_reviews else 0}")
                    
                    if ai_reviews and len(ai_reviews) > 0:
                        logger.info(f"✅ AI сгенерировал {len(ai_reviews)} отзывов, возвращаем их")
                        response_data = {
                            "reviews": ai_reviews,
                            "total_count": len(ai_reviews),
                            "average_rating": 4.7,
                            "ai_generated": True,
                            "game": {
                                "id": str(game.id),
                                "title": game.title
                            }
                        }
                        logger.debug(f"🔧 DEBUG: Возвращаем response с {len(ai_reviews)} AI отзывами")
                        return response_data
                    else:
                        logger.warning(f"⚠️ AI вернул пустой результат (ai_reviews={ai_reviews}), используем fallback")
                        
                except Exception as e:
                    logger.error(f"⚠️ Ошибка AI генерации отзывов: {e}, используем fallback")
                    logger.debug(traceback.format_exc())
            
            # Fallback: демо-отзывы
            logger.info(f"📊 Используем fallback демо-отзывы для '{game.title}'")
            reviews = [
                {
                    "id": f"review-{game_id}-1",
                    "game_id": game_id,
                    "author": "Игрок123",
                    "rating": "positive",
                    "review_text": f"Отличная игра! {game.title} превзошла все мои ожидания. Геймплей захватывающий, графика потрясающая.",
                    "date": "15 января 2024",
                    "playtime_hours": 42,
                    "helpful_count": 156,
                    "verified_purchase": True
                },
                {
                    "id": f"review-{game_id}-2", 
                    "game_id": game_id,
                    "author": "GamerPro",
                    "rating": "positive",
                    "review_text": f"Хорошая игра, но есть несколько моментов для улучшения. В целом рекомендую {game.title}.",
                    "date": "10 января 2024",
                    "playtime_hours": 28,
                    "helpful_count": 98,
                    "verified_purchase": True
                },
                {
                    "id": f"review-{game_id}-3",
                    "game_id": game_id,
                    "author": "ReviewMaster",
                    "rating": "positive",
                    "review_text": f"Потрясающая игра! {game.title} - это шедевр игровой индустрии. Обязательно попробуйте!",
                    "date": "5 января 2024",
                    "playtime_hours": 67,
                    "helpful_count": 203,
                    "verified_purchase": False
                }
            ]
            
            return {
                "reviews": reviews,
                "total_count": len(reviews),
                "average_rating": 4.7,
                "ai_generated": False,  # Fallback демо-отзывы
                "game": {
                    "id": game.id,
                    "title": game.title
                }
            }
            
        finally:
            db.close()
    
    def generate_game_description(self, game_id: str) -> Dict[str, Any]:
        """
        Генерация описания для игры через AI с автоматическим сохранением.
        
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
            
            generated_description = None
            key_features = []
            ai_generated = False
            
            # Пробуем сгенерировать через AI
            if self.ai_available:
                ai_result = self._generate_ai_description(game)
                if ai_result:
                    generated_description = ai_result.get("generated_description")
                    key_features = ai_result.get("key_features", [])
                    ai_generated = ai_result.get("ai_generated", False)
            
            # Fallback: шаблонное описание
            if not generated_description:
                logger.info(f"📊 Используем fallback шаблон для описания игры '{game.title}'")
                
                developer_name = game.developer.name if game.developer else "Unknown"
                genres = [g.name for g in game.genres]
                platforms = [p.name for p in game.platforms]
                
                generated_description = f"Увлекательная игра {game.title} от разработчика {developer_name}. "
                
                if genres:
                    generated_description += f"Жанры: {', '.join(genres)}. "
                
                if platforms:
                    generated_description += f"Доступна на: {', '.join(platforms)}. "
                
                generated_description += "Погрузитесь в захватывающий мир с уникальным геймплеем и потрясающей графикой!"
                ai_generated = False
            
            # Сохраняем описание в БД
            try:
                game.description = generated_description
                db.commit()
                logger.info(f"💾 Описание сохранено в БД для игры '{game.title}'")
            except Exception as save_error:
                db.rollback()
                logger.error(f"❌ Ошибка сохранения описания в БД: {save_error}")
                # Не прерываем выполнение, описание все равно возвращаем
            
            return {
                "product_id": game_id,
                "generated_description": generated_description,
                "key_features": key_features,
                "ai_generated": ai_generated,
                "updated_at": datetime.now().isoformat(),
                "success": True
            }
            
        finally:
            db.close()
    
    def _generate_ai_description(self, game: Game) -> Optional[Dict[str, Any]]:
        """
        Генерация описания игры через OpenRouter AI.
        
        Args:
            game: Объект игры
            
        Returns:
            Сгенерированное описание или None при ошибке
        """
        try:
            logger.info(f"🤖 Генерируем AI описание для игры: {game.title}")
            
            # Получаем промпт из БД
            system_prompt = self.prompts_service.get_prompt_by_id("description_prompt")
            
            if not system_prompt:
                logger.warning("⚠️ Промпт description_prompt не найден, используем fallback")
                system_prompt = """Ты - профессиональный копирайтер для игрового магазина.

Верни ТОЛЬКО валидный JSON без дополнительного текста:
{
  "description": "Краткое увлекательное описание игры (2-4 предложения)",
  "key_features": ["Особенность 1", "Особенность 2", "Особенность 3"]
}

⚠️ ТОЛЬКО JSON, без markdown и пояснений!"""
            
            # Подготавливаем данные игры
            developer_name = game.developer.name if game.developer else "Unknown"
            genres = [g.name for g in game.genres]
            platforms = [p.name for p in game.platforms]
            
            game_info = f"""ИНФОРМАЦИЯ ОБ ИГРЕ:
Название: {game.title}
Разработчик: {developer_name}
Жанры: {', '.join(genres) if genres else 'не указаны'}
Платформы: {', '.join(platforms) if platforms else 'не указаны'}
Год выпуска: {game.release_year or 'не указан'}
Издатель: {game.publisher or 'не указан'}

Сгенерируй профессиональное описание для магазина.
Верни результат в формате JSON."""
            
            logger.info("🔄 Отправляем запрос к OpenRouter AI для генерации описания...")
            
            try:
                # Пробуем с JSON mode (если модель поддерживает)
                response = self.client.chat.completions.create(
                    model="openai/gpt-3.5-turbo",  # Более стабильная модель
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": game_info}
                    ],
                    max_tokens=1000,  # Увеличили лимит
                    temperature=0.7,
                    response_format={"type": "json_object"}
                )
            except Exception as json_mode_error:
                # Модель не поддерживает JSON mode, пробуем без него
                logger.debug(f"🔧 JSON mode не поддерживается, используем обычный режим: {json_mode_error}")
                response = self.client.chat.completions.create(
                    model="openai/gpt-3.5-turbo",  # Более стабильная модель
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": game_info}
                    ],
                    max_tokens=1000,  # Увеличили лимит
                    temperature=0.7
                )
            
            ai_response = response.choices[0].message.content
            logger.info(f"📥 Получен ответ от AI: {len(ai_response)} символов")
            logger.debug(f"🔧 DEBUG: Ответ AI: {ai_response}")
            
            # Парсим JSON ответ
            try:
                # Убираем markdown форматирование если есть
                clean_response = ai_response.strip()
                if clean_response.startswith("```json"):
                    clean_response = clean_response.replace("```json", "").replace("```", "").strip()
                elif clean_response.startswith("```"):
                    clean_response = clean_response.replace("```", "").strip()
                
                json_start = clean_response.find('{')
                json_end = clean_response.rfind('}') + 1
                
                if json_start >= 0 and json_end > json_start:
                    json_str = clean_response[json_start:json_end]
                    ai_data = json.loads(json_str)
                    logger.debug(f"🔧 DEBUG: Распарсенный JSON: {ai_data}")
                    
                    description = ai_data.get("description", "")
                    key_features = ai_data.get("key_features", [])
                    
                    if not description:
                        logger.warning("⚠️ AI не вернул описание в JSON")
                        return None
                    
                    logger.info(f"✅ AI успешно сгенерировал описание для '{game.title}' (JSON)")
                    
                    return {
                        "product_id": str(game.id),
                        "generated_description": description,
                        "key_features": key_features,
                        "ai_generated": True,
                        "updated_at": datetime.now().isoformat(),
                        "success": True
                    }
                else:
                    # Fallback: AI вернул текст вместо JSON
                    logger.warning("⚠️ AI вернул текст вместо JSON, используем его как описание")
                    
                    # Берем первые 3-4 предложения как описание
                    sentences = clean_response.split('. ')
                    if len(sentences) > 4:
                        description = '. '.join(sentences[:4]) + '.'
                    else:
                        description = clean_response
                    
                    # Ограничиваем длину
                    if len(description) > 500:
                        description = description[:497] + '...'
                    
                    logger.info(f"✅ AI сгенерировал описание для '{game.title}' (текст)")
                    
                    return {
                        "product_id": str(game.id),
                        "generated_description": description,
                        "key_features": [],
                        "ai_generated": True,
                        "updated_at": datetime.now().isoformat(),
                        "success": True
                    }
                    
            except json.JSONDecodeError as e:
                logger.error(f"❌ Ошибка парсинга JSON от AI: {e}")
                logger.debug(f"🔧 DEBUG: Проблемная строка: {json_str if 'json_str' in locals() else 'N/A'}")
                return None
                
        except Exception as e:
            logger.error(f"⚠️ Ошибка генерации AI описания: {e}")
            logger.debug(f"🔧 DEBUG: Full error: {traceback.format_exc()}")
            return None
    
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

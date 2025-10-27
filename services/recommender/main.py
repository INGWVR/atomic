"""
AI Recommendations Service - Core Domain для AI-рекомендаций
Ограниченный Контекст с Anti-Corruption Layer для взаимодействия с catalog service
"""

import os
import json
import httpx
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from dotenv import load_dotenv
import openai
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Загрузка переменных окружения из .env файла
load_dotenv()

# Инициализация FastAPI приложения
app = FastAPI(
    title="AI Recommendations Service",
    description="Core Domain для AI-рекомендаций игр",
    version="1.0.0"
)

# CORS настройки
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Настройка клиента OpenAI для OpenRouter
openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
if not openrouter_api_key:
    raise ValueError("OPENROUTER_API_KEY environment variable is required")

client = openai.OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=openrouter_api_key
)

# Pydantic модели
class RecommendationRequest(BaseModel):
    """Запрос на генерацию рекомендаций"""
    prompt: str = None
    query: str = None  # Альтернативное название для совместимости
    
    def get_user_query(self) -> str:
        """Возвращает пользовательский запрос из любого доступного поля"""
        return self.query or self.prompt or ""

class DescriptionGenerationResponse(BaseModel):
    """Ответ на генерацию описания"""
    product_id: str
    generated_description: str
    updated_at: datetime
    success: bool

# Системный промпт для генерации описаний
DESCRIPTION_SYSTEM_PROMPT = """
Ты - профессиональный игровой журналист, специализирующийся на создании привлекательных описаний компьютерных игр.
Твоя задача - создавать краткие, но захватывающие описания, которые заинтересуют потенциальных покупателей.

ПРИНЦИПЫ СОЗДАНИЯ ОПИСАНИЯ:
1. Краткость - описание должно быть 2-4 предложения
2. Интрига - заинтересуй читателя, но не раскрывай весь сюжет
3. Эмоциональность - используй яркие эпитеты и образы
4. Целевая аудитория - учитывай жанр и потенциальных игроков
5. Призыв к действию - мотивируй к покупке

ФОРМАТ ОТВЕТА:
Верни только текст описания без дополнительных комментариев или форматирования.
Описание должно быть готово для размещения в каталоге.

СТИЛЬ:
- Живой и увлекательный язык
- Избегай банальных фраз
- Создавай атмосферу игры
- Подчеркивай уникальность игры
"""

# URL Prompts Manager Service
PROMPTS_SERVICE_URL = "http://localhost:8006"

# ============================================================================
# Кэширование AI рекомендаций
# ============================================================================

# In-memory кэш для ТОП-игр
_top_featured_cache: Optional[Dict[str, Any]] = None
_cache_timestamp: Optional[datetime] = None

# TTL кэша - 6 часов (можно настроить через переменную окружения)
CACHE_TTL_HOURS = int(os.getenv("AI_CACHE_TTL_HOURS", "6"))

async def fetch_prompt_from_manager(prompt_id: str) -> str:
    """
    Получение промпта из Prompts Manager Service
    
    Args:
        prompt_id: ID промпта (например, 'recommendation_prompt')
    
    Returns:
        Текст шаблона промпта
    
    Raises:
        HTTPException: Если не удается получить промпт
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as http_client:
            response = await http_client.get(
                f"{PROMPTS_SERVICE_URL}/api/v1/prompts/{prompt_id}"
            )
            
            if response.status_code == 404:
                raise HTTPException(
                    status_code=503,
                    detail=f"Промпт '{prompt_id}' не найден в Prompts Manager Service"
                )
            elif response.status_code != 200:
                raise HTTPException(
                    status_code=503,
                    detail="Prompts Manager Service недоступен"
                )
            
            prompt_data = response.json()
            return prompt_data.get("template", "")
            
    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Не удается подключиться к Prompts Manager Service"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка получения промпта: {str(e)}"
        )

async def fetch_game_by_id(game_id: str) -> Dict[str, Any]:
    """
    Anti-Corruption Layer: получение конкретной игры из catalog service
    """
    try:
        async with httpx.AsyncClient(timeout=30.0) as http_client:
            response = await http_client.get(f"http://localhost:8000/api/v1/games/{game_id}")
            
            if response.status_code == 404:
                raise HTTPException(
                    status_code=404,
                    detail=f"Игра с ID {game_id} не найдена"
                )
            elif response.status_code != 200:
                raise HTTPException(
                    status_code=503,
                    detail="Catalog service недоступен"
                )
            
            return response.json()
            
    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Не удается подключиться к catalog service"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка получения данных игры: {str(e)}"
        )

async def update_game_description(game_id: str, description: str) -> bool:
    """
    Anti-Corruption Layer: обновление описания игры в catalog service
    """
    try:
        async with httpx.AsyncClient(timeout=30.0) as http_client:
            update_data = {"description": description}
            response = await http_client.put(
                f"http://localhost:8000/api/v1/games/{game_id}",
                json=update_data
            )
            
            if response.status_code == 404:
                raise HTTPException(
                    status_code=404,
                    detail=f"Игра с ID {game_id} не найдена"
                )
            elif response.status_code != 200:
                raise HTTPException(
                    status_code=503,
                    detail="Не удается обновить игру в catalog service"
                )
            
            return True
            
    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Не удается подключиться к catalog service"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка обновления описания игры: {str(e)}"
        )

async def fetch_games_from_catalog() -> List[Dict[str, Any]]:
    """
    Anti-Corruption Layer: получение списка игр из catalog service
    Защищает Core Domain от прямого доступа к чужой базе данных
    """
    try:
        async with httpx.AsyncClient(timeout=30.0) as http_client:
            response = await http_client.get("http://localhost:8000/api/v1/games")
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=503,
                    detail="Catalog service недоступен"
                )
            
            catalog_data = response.json()
            return catalog_data.get("games", [])
            
    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Не удается подключиться к catalog service"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка получения каталога: {str(e)}"
        )

def generate_description_with_llm(game_data: Dict[str, Any]) -> str:
    """
    Core Domain Logic: генерация описания игры с использованием LLM
    """
    try:
        # Формируем промпт с данными о игре
        user_message = f"""
ДАННЫЕ ИГРЫ:
Название: {game_data.get('title', 'Не указано')}
Разработчик: {game_data.get('developer', {}).get('name', 'Не указан')}
Жанры: {', '.join([genre.get('name', '') for genre in game_data.get('genres', [])])}
Платформы: {', '.join([platform.get('name', '') for platform in game_data.get('platforms', [])])}
Текущее описание: {game_data.get('description', 'Отсутствует')}
Год выпуска: {game_data.get('release_year', 'Не указан')}
Издатель: {game_data.get('publisher', 'Не указан')}

Создай привлекательное описание для этой игры.
"""
        
        # Вызываем LLM через OpenRouter
        response = client.chat.completions.create(
            model="mistralai/mistral-7b-instruct",
            messages=[
                {"role": "system", "content": DESCRIPTION_SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            max_tokens=500,
            temperature=0.8
        )
        
        # Возвращаем сгенерированное описание
        return response.choices[0].message.content.strip()
        
    except openai.AuthenticationError as e:
        # Неверный API ключ
        raise HTTPException(
            status_code=502,
            detail="Ошибка при обращении к внешнему AI сервису"
        )
    except (openai.APIError, openai.APIConnectionError, openai.RateLimitError) as e:
        # Другие ошибки OpenAI API
        raise HTTPException(
            status_code=502,
            detail="Ошибка при обращении к внешнему AI сервису"
        )
    except httpx.HTTPStatusError as e:
        # Ошибки HTTP статусов от внешнего API
        raise HTTPException(
            status_code=502,
            detail="Ошибка при обращении к внешнему AI сервису"
        )
    except (json.JSONDecodeError, ValueError) as e:
        # Ошибки парсинга JSON или невалидного формата ответа
        raise HTTPException(
            status_code=500,
            detail="Не удалось обработать ответ от AI. Попробуйте изменить промпт."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка генерации описания: {str(e)}"
        )

def generate_recommendations_with_llm(
    games: List[Dict[str, Any]], 
    user_prompt: str,
    system_prompt: str
) -> str:
    """
    Core Domain Logic: генерация рекомендаций с использованием LLM
    
    Args:
        games: Список доступных игр
        user_prompt: Запрос пользователя
        system_prompt: Системный промпт из Prompts Manager Service
    
    Returns:
        Сгенерированные рекомендации
    """
    try:
        # Формируем пользовательский промпт с каталогом
        user_message = f"""
ЗАПРОС ПОЛЬЗОВАТЕЛЯ:
{user_prompt}

ДОСТУПНЫЕ ИГРЫ (JSON):
{json.dumps(games, ensure_ascii=False, indent=2)}

Сгенерируй персонализированные рекомендации в формате JSON.
"""
        
        # Вызываем LLM через OpenRouter
        response = client.chat.completions.create(
            model="mistralai/mistral-7b-instruct",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            max_tokens=2000,
            temperature=0.7
        )
        
        # Возвращаем ответ "как есть"
        return response.choices[0].message.content
        
    except openai.AuthenticationError as e:
        # Неверный API ключ
        raise HTTPException(
            status_code=502,
            detail="Ошибка при обращении к внешнему AI сервису"
        )
    except (openai.APIError, openai.APIConnectionError, openai.RateLimitError) as e:
        # Другие ошибки OpenAI API
        raise HTTPException(
            status_code=502,
            detail="Ошибка при обращении к внешнему AI сервису"
        )
    except httpx.HTTPStatusError as e:
        # Ошибки HTTP статусов от внешнего API
        raise HTTPException(
            status_code=502,
            detail="Ошибка при обращении к внешнему AI сервису"
        )
    except (json.JSONDecodeError, ValueError) as e:
        # Ошибки парсинга JSON или невалидного формата ответа
        raise HTTPException(
            status_code=500,
            detail="Не удалось обработать ответ от AI. Попробуйте изменить промпт."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка генерации рекомендаций: {str(e)}"
        )

@app.get("/health")
async def health_check():
    """Проверка здоровья сервиса"""
    cache_info = {
        "cached": _top_featured_cache is not None,
        "cache_age_hours": None
    }
    
    if _cache_timestamp:
        cache_age = (datetime.now() - _cache_timestamp).total_seconds() / 3600
        cache_info["cache_age_hours"] = round(cache_age, 2)
        cache_info["cache_valid"] = cache_age < CACHE_TTL_HOURS
    
    return {
        "status": "healthy",
        "service": "AI Recommendations Service",
        "timestamp": datetime.now(),
        "version": "1.0.0",
        "cache": cache_info,
        "cache_ttl_hours": CACHE_TTL_HOURS
    }

@app.post("/api/v1/cache/clear")
async def clear_cache():
    """
    Очистка кэша AI рекомендаций
    Полезно для администраторов после обновления каталога
    """
    global _top_featured_cache, _cache_timestamp
    
    was_cached = _top_featured_cache is not None
    
    _top_featured_cache = None
    _cache_timestamp = None
    
    return {
        "success": True,
        "message": "Кэш очищен" if was_cached else "Кэш уже был пуст",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/reviews/generate")
async def generate_steam_reviews(game_id: str = Query(..., description="ID игры из каталога")):
    """
    Генерация популярных Steam отзывов для игры с помощью AI
    
    Args:
        game_id: ID игры из каталога (query parameter)
        
    Returns:
        Список AI-сгенерированных отзывов Steam
    """
    try:
        # Получаем информацию об игре
        game = await fetch_game_by_id(game_id)
        
        if not game:
            raise HTTPException(
                status_code=404,
                detail=f"Игра с ID {game_id} не найдена"
            )
        
        # Получаем промпт из Prompts Manager
        try:
            system_prompt = await fetch_prompt_from_manager("steam_reviews_prompt")
            print("✅ Промпт для Steam отзывов получен из Prompts Manager")
        except HTTPException as e:
            print(f"⚠️ Не удалось получить промпт из Prompts Manager: {e.detail}")
            # Fallback промпт
            system_prompt = """Ты - AI-аналитик игровых отзывов, специализирующийся на анализе Steam reviews.

Сгенерируй 3-5 реалистичных популярных отзыва Steam для указанной игры.

ФОРМАТ ОТВЕТА (строго JSON):
{
  "reviews": [
    {
      "author": "Имя пользователя Steam",
      "rating": "positive" или "negative",
      "review_text": "Текст отзыва (2-4 предложения)",
      "playtime_hours": число часов (от 5 до 200),
      "helpful_count": число (от 50 до 500),
      "date": "дата в формате DD месяц YYYY"
    }
  ]
}

70-80% отзывов должны быть положительными. Отзывы на русском языке."""
        
        # Формируем контекст об игре
        game_context = f"""
Информация об игре:
- Название: {game.get('title')}
- Разработчик: {game.get('developer', {}).get('name')}
- Жанры: {', '.join([g.get('name') for g in game.get('genres', [])])}
- Платформы: {', '.join([p.get('name') for p in game.get('platforms', [])])}
- Год выпуска: {game.get('release_year', 'Не указан')}
- Описание: {game.get('description', 'Описание отсутствует')}

Создай реалистичные отзывы Steam для этой игры.
"""
        
        # Запрос к AI
        try:
            response = client.chat.completions.create(
                model="mistralai/mistral-7b-instruct",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": game_context}
                ],
                max_tokens=1200,
                temperature=0.8,  # Больше креативности для разнообразия отзывов
            )
            
            ai_response = response.choices[0].message.content.strip()
            print(f"🤖 AI ответ получен: {len(ai_response)} символов")
            
            # Исправляем кодировку если нужно
            if ai_response and len(ai_response) > 0:
                try:
                    # Пытаемся исправить кодировку
                    ai_response = ai_response.encode('utf-8').decode('utf-8')
                except UnicodeError:
                    # Если не получается, оставляем как есть
                    pass
            
            # Парсим JSON
            try:
                print(f"🔍 Обрабатываем AI ответ...")
                print(f"📝 Начало ответа: {ai_response[:100]}")
                
                # Убираем markdown блоки если есть
                if '```json' in ai_response:
                    print("📦 Найден markdown блок ```json")
                    # Находим начало и конец JSON
                    json_start = ai_response.find('```json') + 7
                    json_end = ai_response.rfind('```')
                    if json_end > json_start:
                        ai_response = ai_response[json_start:json_end].strip()
                        print(f"✂️ Извлечен JSON: {ai_response[:100]}...")
                elif '```' in ai_response:
                    print("📦 Найден markdown блок ```")
                    # Находим начало и конец JSON
                    json_start = ai_response.find('```') + 3
                    json_end = ai_response.rfind('```')
                    if json_end > json_start:
                        ai_response = ai_response[json_start:json_end].strip()
                        print(f"✂️ Извлечен JSON: {ai_response[:100]}...")
                
                print(f"🎯 Финальный JSON для парсинга: {ai_response[:200]}...")
                reviews_data = json.loads(ai_response)
                reviews = reviews_data.get("reviews", [])
                
                if not reviews:
                    raise ValueError("AI не вернул отзывы")
                
                print(f"✅ Сгенерировано {len(reviews)} отзывов")
                
                return {
                    "game_id": game_id,
                    "game_title": game.get('title'),
                    "reviews": reviews,
                    "total_count": len(reviews),
                    "ai_generated": True,
                    "timestamp": datetime.now().isoformat()
                }
                
            except json.JSONDecodeError as e:
                print(f"❌ Ошибка парсинга JSON от AI: {e}")
                print(f"AI ответ (первые 500 символов): {ai_response[:500]}")
                print(f"AI ответ (последние 200 символов): {ai_response[-200:]}")
                
                # Возвращаем fallback отзывы
                return await generate_fallback_reviews(game)
                
        except Exception as e:
            print(f"❌ Ошибка запроса к AI: {e}")
            # Возвращаем fallback отзывы
            return await generate_fallback_reviews(game)
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Общая ошибка генерации отзывов: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка генерации отзывов: {str(e)}"
        )

async def generate_fallback_reviews(game: Dict[str, Any]) -> Dict[str, Any]:
    """
    Генерация fallback отзывов без AI
    """
    print("⚠️ Используем fallback отзывы")
    
    game_title = game.get('title', 'Эта игра')
    
    fallback_reviews = [
        {
            "author": "SteamGamer2024",
            "rating": "positive",
            "review_text": f"{game_title} превзошла все мои ожидания! Отличная атмосфера, проработанный мир и захватывающий геймплей. Графика на высшем уровне, а саундтрек просто потрясающий.",
            "playtime_hours": 45,
            "helpful_count": 178,
            "date": "15 января 2024"
        },
        {
            "author": "ProGamer",
            "rating": "positive",
            "review_text": f"Играю в {game_title} уже несколько дней и не могу оторваться. Уникальный сеттинг, отличная оптимизация и интересный сюжет. Рекомендую всем любителям качественных игр!",
            "playtime_hours": 32,
            "helpful_count": 124,
            "date": "10 января 2024"
        },
        {
            "author": "CriticPlayer",
            "rating": "negative",
            "review_text": "Игра имеет потенциал, но есть серьезные недочеты. Местами встречаются баги, а некоторые механики требуют доработки. Надеюсь, разработчики исправят это в патчах.",
            "playtime_hours": 12,
            "helpful_count": 87,
            "date": "5 января 2024"
        },
        {
            "author": "HardcoreGamer",
            "rating": "positive",
            "review_text": f"Лучшая игра в своем жанре! {game_title} затягивает на долгие часы. Визуальная составляющая потрясает, а игровой процесс продуман до мелочей. Разработчики постарались на славу!",
            "playtime_hours": 89,
            "helpful_count": 245,
            "date": "28 декабря 2023"
        }
    ]
    
    return {
        "game_id": game.get('id'),
        "game_title": game_title,
        "reviews": fallback_reviews,
        "total_count": len(fallback_reviews),
        "ai_generated": False,
        "fallback": True,
        "timestamp": datetime.now().isoformat()
    }

async def process_recommendations(request: RecommendationRequest):
    """
    Общая логика обработки рекомендаций
    """
    user_query = request.get_user_query()
    
    if not user_query or not user_query.strip():
        raise HTTPException(
            status_code=400,
            detail="Запрос пользователя не может быть пустым"
        )
    
    # 1. Получаем системный промпт из Prompts Manager Service
    try:
        system_prompt = await fetch_prompt_from_manager("recommendation_prompt")
    except HTTPException as e:
        # Если промпт не найден, используем базовый промпт
        if e.status_code == 503:
            system_prompt = """Ты - AI-ассистент игрового магазина.
Твоя задача - рекомендовать игры на основе запроса пользователя.
Анализируй каталог и предлагай наиболее подходящие игры."""
        else:
            raise
    
    # 2. Anti-Corruption Layer: получение каталога
    games = await fetch_games_from_catalog()
    
    if not games:
        raise HTTPException(
            status_code=404,
            detail="Каталог игр пуст"
        )
    
    # 3. Core Domain Logic: генерация рекомендаций
    recommendations = generate_recommendations_with_llm(
        games, 
        user_query,
        system_prompt
    )
    
    # 4. Возвращаем ответ
    return {
        "recommendations": recommendations,
        "timestamp": datetime.now(),
        "catalog_size": len(games),
        "prompt_source": "prompts-manager-service",
        "query": user_query
    }

@app.post("/api/v1/recommendations/generate")
async def generate_recommendations(request: RecommendationRequest):
    """
    Основной эндпоинт для генерации рекомендаций
    Реализует Core Domain логику с Anti-Corruption Layer
    
    Шаги выполнения:
    1. Получение системного промпта из Prompts Manager Service
    2. Получение каталога игр из Catalog Service
    3. Генерация рекомендаций с помощью LLM
    """
    try:
        return await process_recommendations(request)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Внутренняя ошибка сервиса: {str(e)}"
        )

@app.post("/api/v1/recommendations")
async def generate_recommendations_alternative(request: RecommendationRequest):
    """
    Альтернативный эндпоинт для генерации рекомендаций (короткий URL)
    Совместим с различными клиентами
    """
    try:
        return await process_recommendations(request)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Внутренняя ошибка сервиса: {str(e)}"
        )

def is_cache_valid() -> bool:
    """Проверка валидности кэша"""
    global _cache_timestamp
    
    if _cache_timestamp is None or _top_featured_cache is None:
        return False
    
    cache_age = datetime.now() - _cache_timestamp
    max_age = timedelta(hours=CACHE_TTL_HOURS)
    
    is_valid = cache_age < max_age
    
    if is_valid:
        hours = cache_age.total_seconds() / 3600
        print(f"✅ Кэш валиден (возраст: {hours:.1f} часов)")
    else:
        print(f"⏰ Кэш устарел (возраст: {cache_age.total_seconds() / 3600:.1f} часов, TTL: {CACHE_TTL_HOURS} часов)")
    
    return is_valid

def get_cached_featured_games() -> Optional[Dict[str, Any]]:
    """Получение кэшированных игр"""
    if is_cache_valid():
        print("📦 Возвращаем данные из кэша")
        return _top_featured_cache
    return None

def save_to_cache(data: Dict[str, Any]) -> None:
    """Сохранение в кэш"""
    global _top_featured_cache, _cache_timestamp
    _top_featured_cache = data
    _cache_timestamp = datetime.now()
    print(f"💾 Данные сохранены в кэш (TTL: {CACHE_TTL_HOURS} часов)")

@app.get("/api/v1/recommendations/top-featured")
async def get_top_featured_games():
    """
    Получение ТОП-4 игр, рекомендованных AI на основе анализа качества
    (имитирует анализ оценок Steam, популярности и качества игр)
    
    Возвращает:
        Список из 4 лучших игр с AI-рейтингом и обоснованием выбора
    
    Кэширование:
        Результаты кэшируются на 6 часов (настраивается через AI_CACHE_TTL_HOURS)
    """
    try:
        # Проверяем кэш
        cached_data = get_cached_featured_games()
        if cached_data:
            # Добавляем метку, что данные из кэша
            result = cached_data.copy()
            result["from_cache"] = True
            result["cache_age_hours"] = round(
                (datetime.now() - _cache_timestamp).total_seconds() / 3600, 
                2
            )
            return result
        # Получаем все игры из каталога
        games = await fetch_games_from_catalog()
        
        if not games or len(games) == 0:
            raise HTTPException(
                status_code=404,
                detail="Каталог игр пуст"
            )
        
        # Получаем системный промпт из Prompts Manager Service
        try:
            system_prompt = await fetch_prompt_from_manager("top_featured_prompt")
            print("✅ Промпт для ТОП-игр получен из Prompts Manager")
        except HTTPException as e:
            # Если промпт не найден, используем базовый промпт
            print(f"⚠️ Не удалось получить промпт из Prompts Manager: {e.detail}")
            system_prompt = """Ты - AI-эксперт по видеоиграм, который анализирует каталог и выбирает лучшие игры.

ТВОЯ ЗАДАЧА:
Проанализируй предоставленный каталог игр и выбери ТОП-4 лучших игры, которые стоит рекомендовать на главной странице магазина.

КРИТЕРИИ ОТБОРА (имитация Steam рейтингов):
1. Качество и известность разработчика
2. Популярность жанра и игры
3. Разнообразие (выбирай игры разных жанров)
4. Актуальность и свежесть
5. Потенциальный интерес для широкой аудитории

ФОРМАТ ОТВЕТА (строго JSON):
{
  "top_games": [
    {
      "game_id": "id игры из каталога",
      "ai_score": 95,
      "reason": "Краткое объяснение выбора (1-2 предложения)"
    }
  ]
}

ВАЖНО:
- Выбери РОВНО 4 игры
- Используй только game_id из предоставленного каталога
- ai_score должен быть от 85 до 98 (топовые игры)
- Выбирай игры РАЗНЫХ жанров для разнообразия
- Ответ должен быть ВАЛИДНЫМ JSON без дополнительного текста"""

        # Формируем данные для AI (упрощенная версия)
        simplified_games = [
            {
                "id": game.get("id"),
                "title": game.get("title"),
                "developer": game.get("developer", {}).get("name", "Unknown"),
                "genres": [g.get("name") for g in game.get("genres", [])],
                "release_year": game.get("release_year"),
                "price": game.get("price")
            }
            for game in games[:50]  # Ограничиваем до 50 игр для оптимизации
        ]
        
        user_message = f"""
КАТАЛОГ ИГР:
{json.dumps(simplified_games, ensure_ascii=False, indent=2)}

Выбери ТОП-4 игры для главной страницы магазина.
"""
        
        # Вызываем AI
        response = client.chat.completions.create(
            model="mistralai/mistral-7b-instruct",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            max_tokens=800,
            temperature=0.5  # Более детерминированный выбор
        )
        
        ai_response = response.choices[0].message.content.strip()
        
        # Парсим JSON ответ
        try:
            # Извлекаем JSON из ответа (на случай если есть дополнительный текст)
            json_start = ai_response.find('{')
            json_end = ai_response.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                ai_response = ai_response[json_start:json_end]
            
            ai_result = json.loads(ai_response)
            top_game_ids = [game["game_id"] for game in ai_result.get("top_games", [])]
            
        except (json.JSONDecodeError, KeyError) as e:
            # Если AI вернул невалидный JSON, берем первые 4 игры
            print(f"⚠️ AI вернул невалидный JSON: {e}")
            top_game_ids = [game["id"] for game in games[:4]]
            ai_result = {
                "top_games": [
                    {
                        "game_id": game["id"],
                        "ai_score": 90,
                        "reason": "Отобрано автоматически"
                    }
                    for game in games[:4]
                ]
            }
        
        # Получаем полные данные игр из каталога
        featured_games = []
        for game in games:
            if game["id"] in top_game_ids:
                # Добавляем AI метаданные к игре
                ai_meta = next(
                    (g for g in ai_result.get("top_games", []) if g["game_id"] == game["id"]),
                    {"ai_score": 90, "reason": "Рекомендовано AI"}
                )
                game_with_ai = game.copy()
                game_with_ai["ai_recommended"] = True
                game_with_ai["ai_score"] = ai_meta.get("ai_score", 90)
                game_with_ai["ai_reason"] = ai_meta.get("reason", "Рекомендовано AI")
                featured_games.append(game_with_ai)
        
        # Если по каким-то причинам не нашли 4 игры, дополняем
        if len(featured_games) < 4:
            for game in games[:4]:
                if game["id"] not in [g["id"] for g in featured_games]:
                    game_copy = game.copy()
                    game_copy["ai_recommended"] = True
                    game_copy["ai_score"] = 88
                    game_copy["ai_reason"] = "Популярная игра"
                    featured_games.append(game_copy)
                    if len(featured_games) >= 4:
                        break
        
        result = {
            "games": featured_games[:4],
            "total_count": len(featured_games[:4]),
            "ai_powered": True,
            "timestamp": datetime.now().isoformat(),
            "from_cache": False
        }
        
        # Сохраняем в кэш
        save_to_cache(result)
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        # В случае любой ошибки возвращаем fallback
        print(f"❌ Ошибка AI рекомендаций: {e}")
        try:
            games = await fetch_games_from_catalog()
            fallback_games = games[:4]
            for game in fallback_games:
                game["ai_recommended"] = False
            result = {
                "games": fallback_games,
                "total_count": len(fallback_games),
                "ai_powered": False,
                "fallback": True,
                "from_cache": False
            }
            
            # Сохраняем fallback в кэш (на всякий случай)
            save_to_cache(result)
            
            return result
        except:
            raise HTTPException(
                status_code=500,
                detail=f"Ошибка получения рекомендаций: {str(e)}"
            )

@app.post("/api/v1/recommendations/generate-description/{product_id}")
async def generate_description_orchestrator(product_id: str) -> DescriptionGenerationResponse:
    """
    Оркестратор для процесса AI-генерации описания игры.
    
    Шаги оркестрации:
    1. Получение данных о игре из catalog service
    2. Генерация описания с помощью LLM
    3. Обновление описания в catalog service
    4. Возврат результата клиенту
    """
    try:
        # Шаг 1: Получение данных о игре из catalog service
        game_data = await fetch_game_by_id(product_id)
        
        # Шаг 2: Генерация описания с помощью LLM
        generated_description = generate_description_with_llm(game_data)
        
        # Шаг 3: Обновление описания в catalog service
        update_success = await update_game_description(product_id, generated_description)
        
        # Шаг 4: Возврат результата
        return DescriptionGenerationResponse(
            product_id=product_id,
            generated_description=generated_description,
            updated_at=datetime.now(),
            success=update_success
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка оркестрации генерации описания: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8004,
        reload=True,
        log_level="info"
    )


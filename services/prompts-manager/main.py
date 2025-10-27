"""
FastAPI сервис управления промптами для AI-сервисов.

Предоставляет REST API для работы с шаблонами промптов,
хранящимися в базе данных.
"""

from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from database.database import get_db, init_database
from database.models import Prompt

# Попытка относительного импорта, если не работает - используем абсолютный
try:
    from .schemas import (
        PromptSchema,
        PromptUpdateSchema,
        PromptListResponseSchema,
        ErrorResponseSchema,
        HealthCheckResponseSchema
    )
except ImportError:
    from schemas import (
        PromptSchema,
        PromptUpdateSchema,
        PromptListResponseSchema,
        ErrorResponseSchema,
        HealthCheckResponseSchema
    )


# ============================================================================
# Создание FastAPI приложения
# ============================================================================

app = FastAPI(
    title="Atomic Store Prompts Manager Service",
    description="Сервис управления промптами для AI-сервисов игрового магазина",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Настройка CORS для фронтенда
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене указать конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Логика инициализации дефолтных промптов
# ============================================================================

DEFAULT_PROMPTS = [
    {
        "id": "recommendation_prompt",
        "name": "Промпт для рекомендаций игр",
        "template": """Ты - эксперт по рекомендации компьютерных игр. 
На основе предпочтений пользователя и истории его покупок, порекомендуй наиболее подходящие игры из каталога.

Контекст:
{context}

Предпочтения пользователя:
{user_preferences}

Предоставь список из 5 наиболее подходящих рекомендаций с кратким обоснованием каждой."""
    },
    {
        "id": "description_prompt",
        "name": "Промпт для генерации описаний игр",
        "template": """Ты - профессиональный копирайтер, специализирующийся на описаниях компьютерных игр.
Создай привлекательное и информативное описание для следующей игры.

Название: {title}
Разработчик: {developer}
Жанр: {genre}

Описание должно:
1. Быть привлекательным и заинтересовывать потенциальных покупателей
2. Содержать краткий обзор геймплея без спойлеров
3. Подчеркивать уникальные особенности игры
4. Быть длиной 150-250 слов
5. Быть написано профессиональным игровым журналистским языком

Создай описание:"""
    },
    {
        "id": "top_featured_prompt",
        "name": "Промпт для выбора ТОП-игр на главной странице",
        "template": """Ты - AI-эксперт по видеоиграм, который анализирует каталог и выбирает лучшие игры.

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
    },
    {
        "id": "steam_reviews_prompt",
        "name": "Промпт для анализа и генерации популярных Steam отзывов",
        "template": """Ты - AI-аналитик игровых отзывов, специализирующийся на анализе Steam reviews.

ТВОЯ ЗАДАЧА:
Сгенерируй 3-5 реалистичных популярных отзыва Steam для указанной игры, которые помогут потенциальным покупателям принять решение.

КРИТЕРИИ СОЗДАНИЯ ОТЗЫВОВ:
1. Реалистичность - отзывы должны выглядеть как настоящие от игроков
2. Разнообразие - смешай положительные (70-80%) и критические (20-30%) мнения
3. Детальность - упоминай конкретные аспекты игры (геймплей, графика, сюжет, оптимизация)
4. Полезность - отзывы должны содержать ценную информацию
5. Объективность - баланс между похвалой и конструктивной критикой

ФОРМАТ ОТВЕТА (строго JSON):
{
  "reviews": [
    {
      "author": "Имя пользователя Steam",
      "rating": "positive" или "negative",
      "review_text": "Текст отзыва (2-4 предложения)",
      "playtime_hours": число часов (от 5 до 200),
      "helpful_count": число (от 50 до 500 для популярных отзывов),
      "date": "дата в формате DD месяц YYYY"
    }
  ]
}

ВАЖНО:
- Создай от 3 до 5 отзывов
- 70-80% должны быть положительными (rating: "positive")
- 20-30% могут быть критическими (rating: "negative")
- Используй разные стили написания (энтузиаст, критик, казуальный игрок)
- Отзывы должны быть на русском языке
- Время в игре должно коррелировать с оценкой (больше времени = обычно позитивный отзыв)
- Ответ должен быть ВАЛИДНЫМ JSON без дополнительного текста"""
    }
]


def initialize_default_prompts(db: Session) -> None:
    """
    Инициализация дефолтных промптов при запуске приложения.
    
    Проверяет существование промптов 'recommendation_prompt' и 'description_prompt'.
    Если они не существуют, создает их с текстами по умолчанию.
    
    Args:
        db: Сессия базы данных
    """
    try:
        for default_prompt in DEFAULT_PROMPTS:
            # Проверяем, существует ли промпт
            existing_prompt = db.query(Prompt).filter(Prompt.id == default_prompt["id"]).first()
            
            if not existing_prompt:
                # Создаем новый промпт
                new_prompt = Prompt(
                    id=default_prompt["id"],
                    name=default_prompt["name"],
                    template=default_prompt["template"]
                )
                db.add(new_prompt)
                print(f"✅ Создан дефолтный промпт: {default_prompt['id']}")
            else:
                print(f"ℹ️  Промпт '{default_prompt['id']}' уже существует")
        
        db.commit()
        print("✅ Инициализация дефолтных промптов завершена")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Ошибка при инициализации дефолтных промптов: {e}")
        raise


# ============================================================================
# События жизненного цикла приложения
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Инициализация при запуске приложения."""
    print("🚀 Запуск Prompts Manager Service...")
    
    # Инициализация базы данных
    init_database()
    print("✅ База данных инициализирована")
    
    # Инициализация дефолтных промптов
    from database.database import get_db_session
    db = get_db_session()
    try:
        initialize_default_prompts(db)
    finally:
        db.close()
    
    print("✅ Prompts Manager Service готов к работе")


@app.on_event("shutdown")
async def shutdown_event():
    """Очистка при остановке приложения."""
    print("🛑 Остановка Prompts Manager Service...")


# ============================================================================
# API Эндпоинты
# ============================================================================

@app.get(
    "/health",
    response_model=HealthCheckResponseSchema,
    summary="Проверка здоровья сервиса",
    description="Проверяет, что сервис работает корректно"
)
async def health_check():
    """Проверка здоровья сервиса."""
    return HealthCheckResponseSchema(
        status="healthy",
        service="prompts-manager",
        timestamp=datetime.now()
    )


@app.get(
    "/api/v1/prompts",
    response_model=PromptListResponseSchema,
    summary="Получить список всех промптов",
    description="Возвращает список всех промптов, хранящихся в базе данных",
    responses={
        200: {"description": "Список промптов успешно получен"},
        500: {"model": ErrorResponseSchema, "description": "Ошибка сервера"}
    }
)
async def get_all_prompts(db: Session = Depends(get_db)):
    """
    Получение списка всех промптов.
    
    Returns:
        PromptListResponseSchema: Список всех промптов с их данными
    """
    try:
        prompts = db.query(Prompt).order_by(Prompt.created_at.desc()).all()
        
        return PromptListResponseSchema(
            prompts=[PromptSchema.model_validate(prompt) for prompt in prompts],
            total=len(prompts)
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при получении списка промптов: {str(e)}"
        )


@app.get(
    "/api/v1/prompts/{prompt_id}",
    response_model=PromptSchema,
    summary="Получить промпт по ID",
    description="Возвращает данные конкретного промпта по его идентификатору",
    responses={
        200: {"description": "Промпт успешно получен"},
        404: {"model": ErrorResponseSchema, "description": "Промпт не найден"},
        500: {"model": ErrorResponseSchema, "description": "Ошибка сервера"}
    }
)
async def get_prompt_by_id(prompt_id: str, db: Session = Depends(get_db)):
    """
    Получение промпта по ID.
    
    Args:
        prompt_id: Идентификатор промпта (например, 'recommendation_prompt')
        db: Сессия базы данных
    
    Returns:
        PromptSchema: Данные промпта
    
    Raises:
        HTTPException 404: Если промпт с указанным ID не найден
    """
    try:
        prompt = db.query(Prompt).filter(Prompt.id == prompt_id).first()
        
        if not prompt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Промпт с ID '{prompt_id}' не найден"
            )
        
        return PromptSchema.model_validate(prompt)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при получении промпта: {str(e)}"
        )


@app.put(
    "/api/v1/prompts/{prompt_id}",
    response_model=PromptSchema,
    summary="Обновить промпт",
    description="Обновляет текст шаблона промпта в базе данных",
    responses={
        200: {"description": "Промпт успешно обновлен"},
        404: {"model": ErrorResponseSchema, "description": "Промпт не найден"},
        500: {"model": ErrorResponseSchema, "description": "Ошибка сервера"}
    }
)
async def update_prompt(
    prompt_id: str,
    prompt_update: PromptUpdateSchema,
    db: Session = Depends(get_db)
):
    """
    Обновление шаблона промпта.
    
    Args:
        prompt_id: Идентификатор промпта для обновления
        prompt_update: Новые данные промпта
        db: Сессия базы данных
    
    Returns:
        PromptSchema: Обновленные данные промпта
    
    Raises:
        HTTPException 404: Если промпт с указанным ID не найден
    """
    try:
        # Находим промпт в базе данных
        prompt = db.query(Prompt).filter(Prompt.id == prompt_id).first()
        
        if not prompt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Промпт с ID '{prompt_id}' не найден"
            )
        
        # Обновляем template
        prompt.update_template(prompt_update.template)
        
        # Сохраняем изменения
        db.commit()
        db.refresh(prompt)
        
        return PromptSchema.model_validate(prompt)
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при обновлении промпта: {str(e)}"
        )


# ============================================================================
# Запуск приложения
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Запуск Prompts Manager Service на http://0.0.0.0:8006")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8006,
        reload=True,
        log_level="info"
    )


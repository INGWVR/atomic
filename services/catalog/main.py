"""
FastAPI сервис каталога игр.

Прикладной слой (Application Layer) для домена "Каталог игр".
Предоставляет REST API для работы с каталогом игр.
"""

from datetime import datetime
from typing import Optional, List
from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from database import init_database
from .schemas import (
    GameListResponseSchema,
    GameResponseSchema,
    GameCreateSchema,
    GameUpdateSchema,
    GameFilterSchema,
    DeveloperResponseSchema,
    DeveloperCreateSchema,
    PaginationSchema,
    ErrorResponseSchema,
    HealthCheckResponseSchema
)
from .service import CatalogService
from .dependencies import get_catalog_service, check_database_health

# Создаем FastAPI приложение
app = FastAPI(
    title="Atomic Store Catalog Service",
    description="Сервис каталога игр - прикладной слой для домена 'Каталог'",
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


@app.on_event("startup")
async def startup_event():
    """Инициализация при запуске сервиса."""
    try:
        init_database()
        print("[OK] Catalog Service: База данных инициализирована")
    except Exception as e:
        print(f"[ERROR] Catalog Service: Ошибка инициализации БД: {e}")


# === ОСНОВНЫЕ API ЭНДПОИНТЫ ===

@app.get(
    "/api/v1/games",
    response_model=GameListResponseSchema,
    summary="Получить список всех игр",
    description="""
    Возвращает список всех активных игр с полной связанной информацией.
    
    Включает:
    - Данные о разработчике для каждой игры
    - Список жанров для каждой игры
    - Список платформ для каждой игры
    - Пагинацию результатов
    - Возможность фильтрации
    
    Запрос оптимизирован для предотвращения проблемы N+1.
    """
)
async def get_games(
    # Параметры пагинации
    page: int = Query(1, ge=1, description="Номер страницы"),
    page_size: int = Query(50, ge=1, le=100, description="Размер страницы"),
    
    # Параметры фильтрации
    developer_id: Optional[str] = Query(None, description="Фильтр по ID разработчика"),
    genre_slug: Optional[str] = Query(None, description="Фильтр по slug жанра"),
    platform_slug: Optional[str] = Query(None, description="Фильтр по slug платформы"),
    is_featured: Optional[bool] = Query(None, description="Фильтр по рекомендуемым"),
    min_price: Optional[float] = Query(None, ge=0, description="Минимальная цена"),
    max_price: Optional[float] = Query(None, ge=0, description="Максимальная цена"),
    search: Optional[str] = Query(None, min_length=2, description="Поиск по названию, описанию или разработчику"),
    
    # Dependency injection
    catalog_service: CatalogService = Depends(get_catalog_service)
):
    """
    Главный эндпоинт для получения списка игр с полной информацией.
    
    Возвращает список игр с вложенными данными о разработчике, жанрах и платформах,
    что позволяет клиенту получить всю необходимую информацию одним запросом.
    """
    try:
        # Создаем объекты фильтров и пагинации
        filters = GameFilterSchema(
            developer_id=developer_id,
            genre_slug=genre_slug,
            platform_slug=platform_slug,
            is_featured=is_featured,
            min_price=min_price,
            max_price=max_price,
            search=search
        )
        
        pagination = PaginationSchema(
            page=page,
            page_size=page_size
        )
        
        # Получаем данные через сервисный слой
        result = catalog_service.get_all_games_with_relations(
            filters=filters,
            pagination=pagination
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@app.get(
    "/api/v1/games/featured",
    response_model=List[GameResponseSchema],
    summary="Получить рекомендуемые игры",
    description="Возвращает список рекомендуемых игр с полной информацией"
)
async def get_featured_games(
    limit: int = Query(10, ge=1, le=50, description="Максимальное количество игр"),
    catalog_service: CatalogService = Depends(get_catalog_service)
):
    """Получение рекомендуемых игр."""
    return catalog_service.get_featured_games_with_relations(limit=limit)


@app.post(
    "/api/v1/games",
    response_model=GameResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Создать новую игру",
    description="Создает новую игру в каталоге с полной информацией"
)
async def create_game(
    game_data: GameCreateSchema,
    catalog_service: CatalogService = Depends(get_catalog_service)
):
    """Создание новой игры."""
    try:
        return catalog_service.create_game(game_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get(
    "/api/v1/games/{game_id}",
    response_model=GameResponseSchema,
    summary="Получить игру по ID",
    description="Возвращает детальную информацию об игре с данными разработчика, жанров и платформ"
)
async def get_game(
    game_id: str,
    catalog_service: CatalogService = Depends(get_catalog_service)
):
    """Получение детальной информации об игре."""
    game = catalog_service.get_game_by_id_with_relations(game_id)
    
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Game with id {game_id} not found"
        )
    
    return game


@app.put(
    "/api/v1/games/{game_id}",
    response_model=GameResponseSchema,
    summary="Обновить игру",
    description="Обновляет существующую игру по ID"
)
async def update_game(
    game_id: str,
    game_data: GameUpdateSchema,
    catalog_service: CatalogService = Depends(get_catalog_service)
):
    """Обновление игры."""
    try:
        updated_game = catalog_service.update_game(game_id, game_data)
        
        if not updated_game:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Game with id {game_id} not found"
            )
        
        return updated_game
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.delete(
    "/api/v1/games/{game_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить игру",
    description="Удаляет игру по ID (мягкое удаление)"
)
async def delete_game(
    game_id: str,
    catalog_service: CatalogService = Depends(get_catalog_service)
):
    """Удаление игры."""
    deleted = catalog_service.delete_game(game_id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Game with id {game_id} not found"
        )


@app.get(
    "/api/v1/search",
    response_model=GameListResponseSchema,
    summary="Поиск игр",
    description="Полнотекстовый поиск по названию, описанию и имени разработчика"
)
async def search_games(
    q: str = Query(..., min_length=2, description="Поисковый запрос"),
    page: int = Query(1, ge=1, description="Номер страницы"),
    page_size: int = Query(20, ge=1, le=100, description="Размер страницы"),
    catalog_service: CatalogService = Depends(get_catalog_service)
):
    """Поиск игр по тексту."""
    pagination = PaginationSchema(page=page, page_size=page_size)
    
    return catalog_service.search_games_with_relations(
        search_query=q,
        pagination=pagination
    )


# === СЛУЖЕБНЫЕ ЭНДПОИНТЫ ===

@app.get("/", summary="Корневой эндпоинт")
async def root():
    """Корневой эндпоинт сервиса."""
    return {
        "message": "Atomic Store Catalog Service",
        "version": "1.0.0",
        "status": "running",
        "docs_url": "/docs"
    }


@app.get(
    "/health",
    response_model=HealthCheckResponseSchema,
    summary="Проверка состояния сервиса"
)
async def health_check(
    catalog_service: CatalogService = Depends(get_catalog_service)
):
    """Проверка состояния сервиса и базы данных."""
    try:
        # Проверяем базу данных
        db_health = check_database_health()
        
        # Получаем статистику
        stats = catalog_service.get_database_stats()
        
        return HealthCheckResponseSchema(
            status="healthy",
            version="1.0.0",
            service="catalog",
            database=f"healthy ({stats['total_games']} games)",
            timestamp=datetime.utcnow()
        )
        
    except Exception as e:
        return HealthCheckResponseSchema(
            status="unhealthy",
            version="1.0.0",
            service="catalog",
            database=f"error: {str(e)}",
            timestamp=datetime.utcnow()
        )


@app.get(
    "/api/v1/genres",
    summary="Получить список всех жанров",
    description="Возвращает список всех активных жанров"
)
async def get_genres(
    catalog_service: CatalogService = Depends(get_catalog_service)
):
    """Получить все жанры."""
    return catalog_service.get_all_genres()


@app.get(
    "/api/v1/platforms",
    summary="Получить список всех платформ",
    description="Возвращает список всех активных платформ"
)
async def get_platforms(
    catalog_service: CatalogService = Depends(get_catalog_service)
):
    """Получить все платформы."""
    return catalog_service.get_all_platforms()


@app.get(
    "/api/v1/developers",
    summary="Получить список всех разработчиков",
    description="Возвращает список всех разработчиков"
)
async def get_developers(
    catalog_service: CatalogService = Depends(get_catalog_service)
):
    """Получить всех разработчиков."""
    return catalog_service.get_all_developers()


@app.post(
    "/api/v1/developers",
    response_model=DeveloperResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Создать нового разработчика",
    description="Создает нового разработчика в каталоге"
)
async def create_developer(
    developer_data: DeveloperCreateSchema,
    catalog_service: CatalogService = Depends(get_catalog_service)
):
    """Создание нового разработчика."""
    try:
        return catalog_service.create_developer(developer_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get("/stats", summary="Статистика каталога")
async def get_catalog_stats(
    catalog_service: CatalogService = Depends(get_catalog_service)
):
    """Получение статистики каталога."""
    return catalog_service.get_database_stats()


# === ОБРАБОТКА ОШИБОК ===

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    """Обработчик HTTP ошибок."""
    error_response = ErrorResponseSchema(
        error=f"HTTP_{exc.status_code}",
        message=exc.detail,
        timestamp=datetime.utcnow()
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.model_dump(mode='json')
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Обработчик общих ошибок."""
    error_response = ErrorResponseSchema(
        error="INTERNAL_SERVER_ERROR",
        message="An unexpected error occurred",
        details={"exception": str(exc)},
        timestamp=datetime.utcnow()
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.model_dump(mode='json')
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


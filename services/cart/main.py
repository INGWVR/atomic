"""
FastAPI сервис корзины для Атомной Лавки.

Микросервис для валидации и расчета стоимости корзины игр.
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from .schemas import (
    CartCalculateRequestSchema,
    CartCalculateResponseSchema,
    ErrorResponseSchema
)
from .service import CartService, CatalogService

# Создаем FastAPI приложение
app = FastAPI(
    title="Atomic Store Cart Service",
    description="Микросервис корзины для расчета стоимости игр",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене указать конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Инициализация сервисов
catalog_service = CatalogService(catalog_base_url="http://localhost:8000")
cart_service = CartService(catalog_service=catalog_service)


@app.post(
    "/api/v1/cart/calculate",
    response_model=CartCalculateResponseSchema,
    summary="Расчет стоимости корзины",
    description="""
    Рассчитывает общую стоимость корзины игр.
    
    - Получает список игр с ID и количеством
    - Запрашивает информацию об играх из каталога
    - Игнорирует игры, не найденные в каталоге (404)
    - Возвращает детализированную корзину с общей стоимостью
    """
)
async def calculate_cart(request: CartCalculateRequestSchema):
    """
    Эндпоинт для расчета стоимости корзины.
    
    Основная бизнес-логика:
    1. Валидация входных данных
    2. Получение информации об играх из каталога
    3. Расчет стоимости для каждой позиции
    4. Подсчет общей стоимости корзины
    """
    try:
        result = await cart_service.calculate_cart(request)
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/", summary="Корневой эндпоинт")
async def root():
    """Корневой эндпоинт сервиса."""
    return {
        "message": "Atomic Store Cart Service ⚛️",
        "version": "1.0.0",
        "status": "running",
        "docs_url": "/docs"
    }


@app.get("/health", summary="Проверка состояния сервиса")
async def health_check():
    """Проверка состояния сервиса."""
    return {
        "status": "healthy",
        "service": "cart",
        "version": "1.0.0"
    }


# Обработка ошибок
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    """Обработчик HTTP ошибок."""
    error_response = ErrorResponseSchema(
        error=f"HTTP_{exc.status_code}",
        message=exc.detail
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
        details={"exception": str(exc)}
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.model_dump(mode='json')
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)


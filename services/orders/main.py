"""
FastAPI сервис заказов для Атомной Лавки.

Микросервис для создания и управления заказами игр.
"""

from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database.database import get_db
from .schemas import (
    CreateOrderRequestSchema,
    CreateOrderResponseSchema,
    OrderResponseSchema,
    ErrorResponseSchema
)
from .service import OrderService, CartIntegrationService

# Создаем FastAPI приложение
app = FastAPI(
    title="Atomic Store Orders Service",
    description="Микросервис заказов для создания и управления заказами игр",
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
cart_integration_service = CartIntegrationService(cart_service_url="http://localhost:8001")
order_service = OrderService(cart_integration_service=cart_integration_service)


@app.post(
    "/api/v1/orders",
    response_model=CreateOrderResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Создание нового заказа",
    description="""
    Создает новый заказ на основе корзины игр.
    
    Алгоритм работы:
    1. Получает "сырую" корзину (ID игр + количество)
    2. Валидирует корзину через микросервис корзины (http://localhost:8001/api/v1/cart/calculate)
    3. Получает валидированный состав и итоговую стоимость
    4. Транзакционно создает заказ и позиции заказа в базе данных
    5. Фиксирует цены на момент покупки
    6. Возвращает информацию о созданном заказе
    """
)
async def create_order(
    request: CreateOrderRequestSchema,
    db: Session = Depends(get_db)
):
    """
    Создание нового заказа.
    
    Ключевые особенности:
    - Валидация через сервис корзины
    - Транзакционное создание
    - Фиксация цен на момент покупки
    """
    try:
        result = await order_service.create_order(request, db)
        return result
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Сервис корзины недоступен: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Внутренняя ошибка сервера: {str(e)}"
        )


@app.get(
    "/api/v1/orders/{order_id}",
    response_model=OrderResponseSchema,
    summary="Получение заказа по ID",
    description="Возвращает детальную информацию о заказе по его ID."
)
async def get_order(
    order_id: str,
    db: Session = Depends(get_db)
):
    """Получение заказа по ID."""
    try:
        order = order_service.get_order_by_id(order_id, db)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Заказ с ID {order_id} не найден"
            )
        return order
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при получении заказа: {str(e)}"
        )


@app.get(
    "/api/v1/orders",
    response_model=list[OrderResponseSchema],
    summary="Получение списка заказов",
    description="Возвращает список заказов с возможностью пагинации."
)
async def get_orders(
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Получение списка заказов."""
    try:
        orders = order_service.get_orders(db, limit=limit, offset=offset)
        return orders
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при получении списка заказов: {str(e)}"
        )


@app.get("/", summary="Корневой эндпоинт")
async def root():
    """Корневой эндпоинт сервиса."""
    return {
        "message": "Atomic Store Orders Service ⚛️",
        "version": "1.0.0",
        "status": "running",
        "docs_url": "/docs"
    }


@app.get("/health", summary="Проверка состояния сервиса")
async def health_check():
    """Проверка состояния сервиса."""
    return {
        "status": "healthy",
        "service": "orders",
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
        message="Произошла неожиданная ошибка",
        details={"exception": str(exc)}
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.model_dump(mode='json')
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)


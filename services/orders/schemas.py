"""
Схемы Pydantic для API заказов - объекты передачи данных (DTO).
Атомная Лавка - Game Store
"""

from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class RawCartItemSchema(BaseModel):
    """Схема для "сырого" элемента корзины во входном запросе."""
    
    game_id: str = Field(..., description="ID игры")
    quantity: int = Field(..., description="Количество", gt=0)


class CreateOrderRequestSchema(BaseModel):
    """Схема для запроса создания заказа."""
    
    items: List[RawCartItemSchema] = Field(..., description="Список игр в корзине", min_length=1)


class OrderItemResponseSchema(BaseModel):
    """Схема для позиции заказа в ответе."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="ID позиции заказа")
    game_id: str = Field(..., description="ID игры")
    title: str = Field(..., description="Название игры на момент заказа")
    price: Decimal = Field(..., description="Цена за единицу на момент заказа")
    quantity: int = Field(..., description="Количество")
    subtotal: Decimal = Field(..., description="Стоимость позиции (цена * количество)")
    created_at: datetime = Field(..., description="Дата создания")


class OrderResponseSchema(BaseModel):
    """Схема для заказа в ответе."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="ID заказа")
    total_price: Decimal = Field(..., description="Итоговая стоимость заказа")
    status: str = Field(..., description="Статус заказа")
    items_count: int = Field(..., description="Количество позиций в заказе")
    total_items_quantity: int = Field(..., description="Общее количество игр в заказе")
    created_at: datetime = Field(..., description="Дата создания заказа")
    updated_at: datetime = Field(..., description="Дата последнего обновления")
    order_items: List[OrderItemResponseSchema] = Field(..., description="Позиции заказа")


class CreateOrderResponseSchema(BaseModel):
    """Схема для ответа при создании заказа."""
    
    order: OrderResponseSchema = Field(..., description="Информация о созданном заказе")
    message: str = Field(..., description="Сообщение о результате")


class ErrorResponseSchema(BaseModel):
    """Стандартная схема для ошибок API."""
    
    error: str = Field(..., description="Код ошибки")
    message: str = Field(..., description="Сообщение об ошибке")
    details: dict = Field(default_factory=dict, description="Дополнительные детали ошибки")


class CartValidationResultSchema(BaseModel):
    """Схема для результата валидации корзины."""
    
    game_id: str = Field(..., description="ID игры")
    title: str = Field(..., description="Название игры")
    price: Decimal = Field(..., description="Цена за единицу")
    quantity: int = Field(..., description="Количество")
    subtotal: Decimal = Field(..., description="Стоимость позиции")


class ValidatedCartSchema(BaseModel):
    """Схема для валидированной корзины."""
    
    items: List[CartValidationResultSchema] = Field(..., description="Валидированные игры")
    total_price: Decimal = Field(..., description="Итоговая стоимость")
    total_items: int = Field(..., description="Общее количество игр")


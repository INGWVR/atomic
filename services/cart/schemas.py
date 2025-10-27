"""
Схемы Pydantic для API корзины - объекты передачи данных (DTO).
Атомная Лавка - Game Store
"""

from decimal import Decimal
from typing import List
from pydantic import BaseModel, Field, ConfigDict


class CartItemRequestSchema(BaseModel):
    """Схема для элемента корзины во входном запросе."""
    
    game_id: str = Field(..., description="ID игры")
    quantity: int = Field(..., description="Количество", gt=0)


class CartCalculateRequestSchema(BaseModel):
    """Схема для запроса расчета корзины."""
    
    items: List[CartItemRequestSchema] = Field(..., description="Список игр в корзине")


class CartItemResponseSchema(BaseModel):
    """Схема для элемента корзины в ответе."""
    
    model_config = ConfigDict(from_attributes=True)
    
    game_id: str = Field(..., description="ID игры")
    title: str = Field(..., description="Название игры")
    price: Decimal = Field(..., description="Цена за единицу")
    quantity: int = Field(..., description="Количество")
    subtotal: Decimal = Field(..., description="Стоимость позиции (цена * количество)")


class CartCalculateResponseSchema(BaseModel):
    """Схема для ответа расчета корзины."""
    
    items: List[CartItemResponseSchema] = Field(..., description="Список игр с полной информацией")
    total_price: Decimal = Field(..., description="Итоговая стоимость всей корзины")
    total_items: int = Field(..., description="Общее количество игр")


class ErrorResponseSchema(BaseModel):
    """Стандартная схема для ошибок API."""
    
    error: str = Field(..., description="Код ошибки")
    message: str = Field(..., description="Сообщение об ошибке")
    details: dict = Field(default_factory=dict, description="Дополнительные детали ошибки")


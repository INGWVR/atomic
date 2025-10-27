"""
Упрощенные схемы для общих сервисов.
"""

from decimal import Decimal
from typing import List
from pydantic import BaseModel


class CartItemRequestSchema(BaseModel):
    """Схема запроса элемента корзины."""
    game_id: str
    quantity: int


class CartItemResponseSchema(BaseModel):
    """Схема ответа элемента корзины."""
    game_id: str
    title: str
    price: Decimal
    quantity: int
    subtotal: Decimal


class CartCalculateRequestSchema(BaseModel):
    """Схема запроса расчета корзины."""
    items: List[CartItemRequestSchema]


class CartCalculateResponseSchema(BaseModel):
    """Схема ответа расчета корзины."""
    items: List[CartItemResponseSchema]
    total_price: Decimal
    total_items: int

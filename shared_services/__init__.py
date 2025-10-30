"""
Общие сервисы для прямых вызовов функций между микросервисами.

Этот модуль содержит сервисы, которые могут быть использованы
различными микросервисами для прямого взаимодействия без HTTP запросов.
"""

from .catalog_service import CatalogService
from .prompts_service import PromptsService
from .cart_service import CartService
from .recommender_service import RecommenderService
from .auth_service import AuthService
from .schemas import (
    CartItemRequestSchema,
    CartItemResponseSchema,
    CartCalculateRequestSchema,
    CartCalculateResponseSchema
)

__all__ = [
    "CatalogService",
    "PromptsService", 
    "CartService",
    "RecommenderService",
    "AuthService",
    "CartItemRequestSchema",
    "CartItemResponseSchema",
    "CartCalculateRequestSchema",
    "CartCalculateResponseSchema"
]

"""
Сервисный слой для корзины.
Содержит бизнес-логику расчета стоимости корзины и взаимодействие с каталогом игр.
"""

import asyncio
from decimal import Decimal
from typing import List, Optional, Dict, Any

# Импорт общих сервисов для прямых вызовов функций
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from shared_services import CatalogService

from .schemas import (
    CartItemRequestSchema, 
    CartItemResponseSchema, 
    CartCalculateRequestSchema,
    CartCalculateResponseSchema
)


class CartService:
    """Сервис для работы с корзиной игр."""
    
    def __init__(self):
        """Инициализация сервиса."""
        self.catalog_service = CatalogService()
    
    async def calculate_cart(self, request: CartCalculateRequestSchema) -> CartCalculateResponseSchema:
        """
        Рассчитывает стоимость корзины игр.
        
        Args:
            request: Запрос с играми в корзине
            
        Returns:
            Ответ с рассчитанной корзиной
        """
        if not request.items:
            return CartCalculateResponseSchema(
                items=[],
                total_price=Decimal('0.00'),
                total_items=0
            )
        
        # Получаем уникальные ID игр
        game_ids = list(set(item.game_id for item in request.items))
        
        # Получаем информацию об играх из каталога через прямой вызов функции
        games_data = {}
        for game_id in game_ids:
            game_data = await self.catalog_service.get_game_by_id(game_id)
            if game_data:
                games_data[game_id] = game_data
        
        # Обрабатываем каждый элемент корзины
        cart_items = []
        total_items = 0
        
        for item in request.items:
            game_data = games_data.get(item.game_id)
            
            if game_data is None:
                # Игра не найдена в каталоге - игнорируем
                continue
            
            # Создаем элемент корзины с полной информацией
            price = Decimal(str(game_data['price']))
            subtotal = price * item.quantity
            
            cart_item = CartItemResponseSchema(
                game_id=item.game_id,
                title=game_data['title'],
                price=price,
                quantity=item.quantity,
                subtotal=subtotal
            )
            
            cart_items.append(cart_item)
            total_items += item.quantity
        
        # Рассчитываем общую стоимость
        total_price = sum(item.subtotal for item in cart_items)
        
        return CartCalculateResponseSchema(
            items=cart_items,
            total_price=total_price,
            total_items=total_items
        )


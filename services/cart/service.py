"""
Сервисный слой для корзины.
Содержит бизнес-логику расчета стоимости корзины и взаимодействие с каталогом игр.
"""

import asyncio
from decimal import Decimal
from typing import List, Optional, Dict, Any
import httpx
from .schemas import (
    CartItemRequestSchema, 
    CartItemResponseSchema, 
    CartCalculateRequestSchema,
    CartCalculateResponseSchema
)


class CatalogService:
    """Сервис для взаимодействия с микросервисом каталога игр."""
    
    def __init__(self, catalog_base_url: str = "http://localhost:8000"):
        self.catalog_base_url = catalog_base_url
        self.timeout = 30.0
    
    async def get_game(self, game_id: str) -> Optional[Dict[str, Any]]:
        """
        Получает информацию об игре из каталога.
        
        Args:
            game_id: ID игры
            
        Returns:
            Словарь с данными игры или None если не найдена
        """
        url = f"{self.catalog_base_url}/api/v1/games/{game_id}"
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.get(url)
                
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 404:
                    # Игра не найдена - это нормальная ситуация
                    return None
                else:
                    # Другие ошибки логируем, но не падаем
                    print(f"Unexpected response from catalog service: {response.status_code}")
                    return None
                    
            except httpx.TimeoutException:
                print(f"Timeout when requesting game {game_id} from catalog")
                return None
            except httpx.RequestError as e:
                print(f"Request error when fetching game {game_id}: {e}")
                return None
    
    async def get_games_batch(self, game_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        """
        Получает информацию о нескольких играх параллельно.
        
        Args:
            game_ids: Список ID игр
            
        Returns:
            Словарь где ключ - ID игры, значение - данные игры
        """
        # Запускаем запросы параллельно
        tasks = [self.get_game(game_id) for game_id in game_ids]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Формируем результирующий словарь
        games = {}
        for game_id, result in zip(game_ids, results):
            if isinstance(result, dict):  # Успешный результат
                games[game_id] = result
            # Игнорируем None и исключения - игры будут отфильтрованы
                
        return games


class CartService:
    """Сервис для работы с корзиной игр."""
    
    def __init__(self, catalog_service: CatalogService):
        self.catalog_service = catalog_service
    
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
        
        # Получаем информацию об играх из каталога
        games_data = await self.catalog_service.get_games_batch(game_ids)
        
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


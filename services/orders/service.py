"""
Сервисный слой для заказов.
Содержит бизнес-логику создания заказов и интеграцию с микросервисом корзины.
"""

import httpx
from decimal import Decimal
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from database.models import Order, OrderItem
from .schemas import (
    RawCartItemSchema,
    CreateOrderRequestSchema,
    OrderResponseSchema,
    CreateOrderResponseSchema,
    ValidatedCartSchema,
    CartValidationResultSchema
)


class CartIntegrationService:
    """Сервис для интеграции с микросервисом корзины."""
    
    def __init__(self, cart_service_url: str = "http://localhost:8001"):
        self.cart_service_url = cart_service_url
        self.timeout = 30.0
    
    async def validate_cart(self, items: List[RawCartItemSchema]) -> ValidatedCartSchema:
        """
        Валидирует корзину через микросервис корзины.
        
        Args:
            items: Список "сырых" элементов корзины
            
        Returns:
            ValidatedCartSchema: Валидированная корзина с ценами и итогами
            
        Raises:
            httpx.HTTPStatusError: Если сервис корзины вернул ошибку
            httpx.RequestError: Если не удалось подключиться к сервису корзины
        """
        url = f"{self.cart_service_url}/api/v1/cart/calculate"
        
        # Подготавливаем запрос для сервиса корзины
        cart_request = {
            "items": [
                {"game_id": item.game_id, "quantity": item.quantity}
                for item in items
            ]
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(url, json=cart_request)
                response.raise_for_status()
                
                cart_data = response.json()
                
                # Преобразуем ответ в схему валидированной корзины
                validated_items = [
                    CartValidationResultSchema(
                        game_id=item["game_id"],
                        title=item["title"],
                        price=Decimal(str(item["price"])),
                        quantity=item["quantity"],
                        subtotal=Decimal(str(item["subtotal"]))
                    )
                    for item in cart_data["items"]
                ]
                
                return ValidatedCartSchema(
                    items=validated_items,
                    total_price=Decimal(str(cart_data["total_price"])),
                    total_items=cart_data["total_items"]
                )
                
            except httpx.HTTPStatusError as e:
                if e.response.status_code == 400:
                    # Корзина пуста или содержит некорректные данные
                    error_details = e.response.json() if e.response.content else {}
                    raise ValueError(f"Некорректная корзина: {error_details.get('message', 'Неизвестная ошибка')}")
                else:
                    raise ValueError(f"Ошибка сервиса корзины: {e.response.status_code}")
            
            except httpx.RequestError as e:
                raise ConnectionError(f"Не удалось подключиться к сервису корзины: {e}")


class OrderService:
    """Сервис для работы с заказами игр."""
    
    def __init__(self, cart_integration_service: CartIntegrationService):
        self.cart_integration_service = cart_integration_service
    
    async def create_order(
        self, 
        request: CreateOrderRequestSchema, 
        db: Session
    ) -> CreateOrderResponseSchema:
        """
        Создает новый заказ.
        
        Алгоритм:
        1. Валидация корзины через сервис корзины
        2. Создание заказа в транзакции
        3. Создание позиций заказа
        4. Возврат информации о созданном заказе
        
        Args:
            request: Запрос на создание заказа
            db: Сессия базы данных
            
        Returns:
            CreateOrderResponseSchema: Информация о созданном заказе
            
        Raises:
            ValueError: Если корзина пуста или содержит некорректные данные
            ConnectionError: Если не удалось подключиться к сервису корзины
        """
        # Валидируем корзину через сервис корзины
        validated_cart = await self.cart_integration_service.validate_cart(request.items)
        
        # Проверяем, что корзина не пуста после валидации
        if not validated_cart.items:
            raise ValueError("Корзина пуста или не содержит доступных игр")
        
        try:
            # Создаем заказ в транзакции
            order = Order(total_price=validated_cart.total_price)
            db.add(order)
            db.flush()  # Получаем ID заказа
            
            # Создаем позиции заказа
            order_items = []
            for cart_item in validated_cart.items:
                order_item = OrderItem(
                    order_id=order.id,
                    game_id=cart_item.game_id,
                    title=cart_item.title,
                    price=cart_item.price,
                    quantity=cart_item.quantity
                )
                db.add(order_item)
                order_items.append(order_item)
            
            # Подтверждаем транзакцию
            db.commit()
            
            # Обновляем объект заказа с загруженными позициями
            db.refresh(order)
            
            # Формируем ответ
            order_response = OrderResponseSchema.model_validate(order)
            
            return CreateOrderResponseSchema(
                order=order_response,
                message=f"Заказ {order.id} успешно создан ⚡"
            )
            
        except Exception as e:
            db.rollback()
            raise ValueError(f"Ошибка при создании заказа: {str(e)}")
    
    def get_order_by_id(self, order_id: str, db: Session) -> Optional[OrderResponseSchema]:
        """
        Получает заказ по ID.
        
        Args:
            order_id: ID заказа
            db: Сессия базы данных
            
        Returns:
            OrderResponseSchema или None если заказ не найден
        """
        order = db.query(Order).filter(Order.id == order_id).first()
        if order:
            return OrderResponseSchema.model_validate(order)
        return None
    
    def get_orders(self, db: Session, limit: int = 50, offset: int = 0) -> List[OrderResponseSchema]:
        """
        Получает список заказов.
        
        Args:
            db: Сессия базы данных
            limit: Максимальное количество заказов
            offset: Смещение
            
        Returns:
            Список заказов
        """
        orders = db.query(Order).offset(offset).limit(limit).all()
        return [OrderResponseSchema.model_validate(order) for order in orders]


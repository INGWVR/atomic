"""
Сервисный слой для заказов.
Содержит бизнес-логику создания заказов и интеграцию с микросервисом корзины.
"""

from decimal import Decimal
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

# Импорт общих сервисов для прямых вызовов функций
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from shared_services import CartService, CartCalculateRequestSchema, CartItemRequestSchema

from database.models import Order, OrderItem
from .schemas import (
    RawCartItemSchema,
    CreateOrderRequestSchema,
    OrderResponseSchema,
    CreateOrderResponseSchema,
    ValidatedCartSchema,
    CartValidationResultSchema
)


class OrderService:
    """Сервис для работы с заказами игр."""
    
    def __init__(self):
        """Инициализация сервиса."""
        self.cart_service = CartService()
    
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
        # Валидируем корзину через сервис корзины через прямой вызов функции
        try:
            # Преобразуем RawCartItemSchema в CartCalculateRequestSchema
            cart_items = [
                CartItemRequestSchema(game_id=item.game_id, quantity=item.quantity)
                for item in request.items
            ]
            
            cart_request = CartCalculateRequestSchema(items=cart_items)
            validated_cart_response = await self.cart_service.calculate_cart(cart_request)
            
            # Преобразуем ответ в ValidatedCartSchema
            validated_items = [
                CartValidationResultSchema(
                    game_id=item.game_id,
                    title=item.title,
                    price=item.price,
                    quantity=item.quantity,
                    subtotal=item.subtotal
                )
                for item in validated_cart_response.items
            ]
            
            validated_cart = ValidatedCartSchema(
                items=validated_items,
                total_price=validated_cart_response.total_price,
                total_items=validated_cart_response.total_items
            )
            
        except Exception as e:
            raise ValueError(f"Ошибка валидации корзины: {str(e)}")
        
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


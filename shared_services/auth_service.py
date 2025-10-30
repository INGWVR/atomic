"""
Общий сервис для работы с аутентификацией.

Предоставляет функции для прямого доступа к логике аутентификации
без HTTP запросов между микросервисами.
"""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import logging

from database import get_db_session
from database.models import User

logger = logging.getLogger(__name__)

# Импорт security функций из микросервиса auth
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

try:
    from services.auth.security import (
        get_password_hash, 
        verify_password, 
        create_access_token, 
        verify_token,
        ACCESS_TOKEN_EXPIRE_MINUTES
    )
    SECURITY_AVAILABLE = True
except ImportError:
    SECURITY_AVAILABLE = False
    print("⚠️ Security модуль недоступен, аутентификация работать не будет")


class AuthService:
    """
    Общий сервис для работы с аутентификацией.
    
    Предоставляет функции для прямого доступа к логике аутентификации
    без необходимости HTTP запросов между микросервисами.
    """
    
    def __init__(self):
        """Инициализация сервиса."""
        self.security_available = SECURITY_AVAILABLE
    
    def _get_db_session(self) -> Session:
        """Получение сессии базы данных."""
        return get_db_session()
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """
        Получение пользователя по email.
        
        Args:
            email: Email пользователя
            
        Returns:
            Словарь с данными пользователя или None если не найден
        """
        db = self._get_db_session()
        try:
            user = db.query(User).filter(User.email == email.lower().strip()).first()
            
            if not user:
                return None
            
            return {
                "id": user.id,
                "email": user.email,
                "hashed_password": user.hashed_password,
                "created_at": user.created_at.isoformat() if user.created_at else None
            }
        finally:
            db.close()
    
    def register_user(self, email: str, password: str) -> Dict[str, Any]:
        """
        Регистрация нового пользователя.
        
        Args:
            email: Email пользователя
            password: Пароль пользователя
            
        Returns:
            Словарь с данными созданного пользователя
            
        Raises:
            ValueError: Если пользователь с таким email уже существует
            RuntimeError: Если security модуль недоступен
        """
        if not self.security_available:
            raise RuntimeError("Security модуль недоступен")
        
        # DEBUG: Проверяем что пришло в auth_service
        logger.debug(f"🔍 [DEBUG auth_service.py] Регистрация пользователя:")
        logger.debug(f"  - Email: {email}")
        logger.debug(f"  - Пароль (длина): {len(password)} символов")
        logger.debug(f"  - Пароль (байты): {len(password.encode('utf-8'))} байт")
        logger.debug(f"  - Пароль (тип): {type(password)}")
        
        db = self._get_db_session()
        try:
            # Проверяем, не существует ли уже пользователь
            existing_user = db.query(User).filter(User.email == email.lower().strip()).first()
            if existing_user:
                raise ValueError(f"Пользователь с email {email} уже существует")
            
            # Хешируем пароль
            try:
                logger.debug(f"🔐 [DEBUG auth_service.py] Вызываем get_password_hash()...")
                hashed_password = get_password_hash(password)
            except ValueError as e:
                # Ошибка валидации пароля (например, слишком длинный)
                # Пробрасываем как RuntimeError для отличия от конфликта email
                raise RuntimeError(str(e))
            
            # Создаем нового пользователя
            new_user = User(
                email=email.lower().strip(),
                hashed_password=hashed_password
            )
            
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            
            return {
                "id": new_user.id,
                "email": new_user.email,
                "created_at": new_user.created_at.isoformat() if new_user.created_at else None
            }
            
        except IntegrityError:
            db.rollback()
            raise ValueError(f"Пользователь с email {email} уже существует")
        except (ValueError, RuntimeError):
            # Пробрасываем ValueError (конфликт email) и RuntimeError (валидация пароля)
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            raise
        finally:
            db.close()
    
    def authenticate_user(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        """
        Аутентификация пользователя по email и паролю.
        
        Args:
            email: Email пользователя
            password: Пароль пользователя
            
        Returns:
            Словарь с данными пользователя или None если аутентификация не удалась
            
        Raises:
            RuntimeError: Если security модуль недоступен
        """
        if not self.security_available:
            raise RuntimeError("Security модуль недоступен")
        
        user_data = self.get_user_by_email(email)
        if not user_data:
            return None
        
        # Проверяем пароль
        if not verify_password(password, user_data["hashed_password"]):
            return None
        
        return user_data
    
    def create_access_token(self, user_data: Dict[str, Any]) -> str:
        """
        Создание токена доступа для пользователя.
        
        Args:
            user_data: Данные пользователя
            
        Returns:
            JWT токен доступа
            
        Raises:
            RuntimeError: Если security модуль недоступен
        """
        if not self.security_available:
            raise RuntimeError("Security модуль недоступен")
        
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user_data["email"], "user_id": user_data["id"]},
            expires_delta=access_token_expires
        )
        return access_token
    
    def verify_access_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Проверка токена доступа.
        
        Args:
            token: JWT токен
            
        Returns:
            Payload токена или None если токен невалидный
            
        Raises:
            RuntimeError: Если security модуль недоступен
        """
        if not self.security_available:
            raise RuntimeError("Security модуль недоступен")
        
        payload = verify_token(token)
        return payload
    
    def get_current_user(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Получение текущего пользователя по токену.
        
        Args:
            token: JWT токен
            
        Returns:
            Словарь с данными пользователя или None если токен невалидный
        """
        payload = self.verify_access_token(token)
        
        if payload is None:
            return None
        
        email = payload.get("sub")
        if email is None:
            return None
        
        return self.get_user_by_email(email)


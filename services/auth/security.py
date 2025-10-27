"""
Модуль безопасности для аутентификации - функции для работы с паролями и JWT токенами.
"""

import os
from datetime import datetime, timedelta
from typing import Optional

from dotenv import load_dotenv
import jwt
from jwt.exceptions import PyJWTError as JWTError
from passlib.context import CryptContext

# Загрузка переменных окружения из .env файла
load_dotenv()

# Настройки для хеширования паролей
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)

# Настройки для JWT токенов
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise ValueError(
        "SECRET_KEY environment variable is required!\n"
        "Generate a secure key using: python -c \"import secrets; print(secrets.token_hex(32))\"\n"
        "Set it using: $env:SECRET_KEY='your_generated_secret_key'"
    )

# Проверка минимальной длины ключа (для безопасности)
if len(SECRET_KEY) < 32:
    raise ValueError(
        "SECRET_KEY must be at least 32 characters long for security!\n"
        "Generate a secure key using: python -c \"import secrets; print(secrets.token_hex(32))\""
    )

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))


def get_password_hash(password: str) -> str:
    """
    Хеширование пароля с использованием bcrypt.
    
    Args:
        password: Исходный пароль
        
    Returns:
        str: Хешированный пароль
    """
    # Обрезаем пароль до 72 байт для совместимости с bcrypt
    if len(password.encode('utf-8')) > 72:
        password = password.encode('utf-8')[:72].decode('utf-8', errors='ignore')
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Проверка пароля с хешем.
    
    Args:
        plain_password: Исходный пароль
        hashed_password: Хешированный пароль
        
    Returns:
        bool: True если пароль совпадает, False иначе
    """
    # Обрезаем пароль до 72 байт для совместимости с bcrypt
    if len(plain_password.encode('utf-8')) > 72:
        plain_password = plain_password.encode('utf-8')[:72].decode('utf-8', errors='ignore')
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Создание JWT токена доступа.
    
    Args:
        data: Данные для включения в токен
        expires_delta: Время жизни токена (по умолчанию 30 минут)
        
    Returns:
        str: JWT токен
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    """
    Проверка JWT токена и извлечение данных.
    
    Args:
        token: JWT токен
        
    Returns:
        dict or None: Данные из токена или None если токен невалидный
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


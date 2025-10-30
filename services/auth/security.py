"""
Модуль безопасности для аутентификации - функции для работы с паролями и JWT токенами.
"""

import os
from datetime import datetime, timedelta
from typing import Optional
import logging

from dotenv import load_dotenv
import jwt
from jwt.exceptions import PyJWTError as JWTError
from passlib.context import CryptContext

logger = logging.getLogger(__name__)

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
        
    Raises:
        ValueError: Если пароль слишком длинный
    """
    # bcrypt имеет ограничение в 72 байта
    password_bytes = password.encode('utf-8')
    password_length = len(password_bytes)
    
    logger.debug(f"🔐 [DEBUG] Хеширование пароля: длина={password_length} байт")
    logger.debug(f"🔐 [DEBUG] Тип пароля: {type(password)}")
    logger.debug(f"🔐 [DEBUG] Первые 20 символов: {password[:20]!r}")
    
    if password_length > 72:
        logger.error(f"❌ [DEBUG] Пароль слишком длинный: {password_length} > 72")
        raise ValueError("Пароль не может быть длиннее 72 символов")
    
    # ВРЕМЕННЫЙ FIX: Принудительно обрезаем до 72 байт для совместимости со старым bcrypt
    if password_length > 50:  # Если длинный - обрезаем для безопасности
        logger.warning(f"⚠️ Обрезаем пароль с {password_length} до 72 байт")
        password = password_bytes[:72].decode('utf-8', errors='ignore')
    
    logger.debug(f"✅ [DEBUG] Пароль валиден, начинаем хеширование...")
    
    try:
        return pwd_context.hash(password)
    except Exception as e:
        logger.error(f"❌ ОШИБКА bcrypt: {type(e).__name__}: {e}")
        logger.error(f"   Длина пароля была: {len(password)} символов, {len(password.encode('utf-8'))} байт")
        raise


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Проверка пароля с хешем.
    
    Args:
        plain_password: Исходный пароль
        hashed_password: Хешированный пароль
        
    Returns:
        bool: True если пароль совпадает, False иначе
    """
    # bcrypt имеет ограничение в 72 байта - обрезаем если нужно для обратной совместимости
    password_bytes = plain_password.encode('utf-8')
    if len(password_bytes) > 72:
        # При проверке обрезаем для совместимости со старыми паролями
        plain_password = password_bytes[:72].decode('utf-8', errors='ignore')
    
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


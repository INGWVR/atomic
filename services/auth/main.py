"""
FastAPI микросервис аутентификации для Атомной Лавки.

Предоставляет API для регистрации пользователей и аутентификации.
"""

import sys
import os

# Добавляем корневую директорию проекта в путь Python
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from datetime import timedelta
from typing import Optional

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database.database import get_db
from database.models import User
from .security import (
    get_password_hash, 
    verify_password, 
    create_access_token, 
    verify_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

# Создание FastAPI приложения
app = FastAPI(
    title="Atomic Store Authentication Service",
    description="Микросервис аутентификации для магазина игр",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Настройка CORS для разрешения запросов с фронтенда
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],  # Разрешаем запросы с веб-сервера
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Настройка безопасности
security = HTTPBearer()


# Pydantic схемы
class UserCreate(BaseModel):
    """Схема для регистрации - создание нового пользователя."""
    
    email: str = Field(..., description="Email пользователя", pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    password: str = Field(..., min_length=6, description="Пароль (минимум 6 символов)")


class Token(BaseModel):
    """Схема для возврата токена доступа."""
    
    access_token: str = Field(..., description="JWT токен доступа")
    token_type: str = Field(default="bearer", description="Тип токена")


class UserResponse(BaseModel):
    """Схема для ответа с информацией о пользователе."""
    
    id: str = Field(..., description="ID пользователя")
    email: str = Field(..., description="Email пользователя")
    created_at: str = Field(..., description="Дата создания")


class LoginRequest(BaseModel):
    """Схема для аутентификации - проверка пароля."""
    
    email: str = Field(..., description="Email пользователя")
    password: str = Field(..., description="Пароль пользователя")


class ErrorResponse(BaseModel):
    """Стандартная схема для ошибок API."""
    
    error: str = Field(..., description="Код ошибки")
    message: str = Field(..., description="Сообщение об ошибке")
    details: dict = Field(default_factory=dict, description="Дополнительные детали ошибки")


# Вспомогательные функции
def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Получение пользователя по email."""
    return db.query(User).filter(User.email == email.lower().strip()).first()


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    """Аутентификация пользователя по email и паролю."""
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Получение текущего пользователя по токену."""
    token = credentials.credentials
    payload = verify_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    email: str = payload.get("sub")
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = get_user_by_email(db, email)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


# API эндпоинты
@app.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация нового пользователя",
    description="Создает нового пользователя в системе",
    responses={
        201: {"description": "Пользователь успешно зарегистрирован"},
        400: {"description": "Ошибка валидации данных"},
        409: {"description": "Пользователь с таким email уже существует"}
    }
)
async def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """Эндпоинт для регистрации пользователя."""
    # Проверяем, не существует ли уже пользователь с таким email
    existing_user = get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists"
        )
    
    try:
        # Создаем нового пользователя
        hashed_password = get_password_hash(user_data.password)
        new_user = User(
            email=user_data.email,
            hashed_password=hashed_password
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return UserResponse(
            id=new_user.id,
            email=new_user.email,
            created_at=new_user.created_at.isoformat()
        )
        
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create user: {str(e)}"
        )


@app.post(
    "/token",
    response_model=Token,
    summary="Аутентификация пользователя",
    description="Проверяет пароль и возвращает токен доступа",
    responses={
        200: {"description": "Успешная аутентификация"},
        401: {"description": "Неверные учетные данные"}
    }
)
async def login_for_access_token(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """Эндпоинт для аутентификации."""
    user = authenticate_user(db, login_data.email, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id},
        expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer")


@app.get(
    "/me",
    response_model=UserResponse,
    summary="Получение информации о текущем пользователе",
    description="Возвращает информацию о пользователе по токену",
    responses={
        200: {"description": "Информация о пользователе"},
        401: {"description": "Неверный или отсутствующий токен"}
    }
)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Получение информации о текущем аутентифицированном пользователе."""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        created_at=current_user.created_at.isoformat()
    )


@app.get(
    "/health",
    summary="Проверка здоровья сервиса",
    description="Проверка работоспособности микросервиса аутентификации"
)
async def health_check():
    """Проверка работоспособности сервиса."""
    return {
        "status": "healthy",
        "service": "auth",
        "version": "1.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)


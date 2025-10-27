"""
Схемы Pydantic для API - объекты передачи данных (DTO).

Определяет публичный контракт данных для REST API магазина игр.
"""

from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class DeveloperSchema(BaseModel):
    """Схема данных разработчика для API ответов."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="Уникальный идентификатор разработчика")
    name: str = Field(..., description="Имя разработчика", max_length=255)
    description: Optional[str] = Field(None, description="Описание разработчика")
    is_active: bool = Field(..., description="Статус активности разработчика")
    created_at: datetime = Field(..., description="Дата создания записи")
    updated_at: datetime = Field(..., description="Дата последнего обновления")


class GenreSchema(BaseModel):
    """Схема данных жанра для API ответов."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="Уникальный идентификатор жанра")
    name: str = Field(..., description="Название жанра", max_length=100)
    slug: str = Field(..., description="URL-дружественный идентификатор", max_length=100)
    description: Optional[str] = Field(None, description="Описание жанра")
    is_active: bool = Field(..., description="Статус активности жанра")
    sort_order: int = Field(..., description="Порядок сортировки")
    created_at: datetime = Field(..., description="Дата создания записи")
    updated_at: datetime = Field(..., description="Дата последнего обновления")


class PlatformSchema(BaseModel):
    """Схема данных платформы для API ответов."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="Уникальный идентификатор платформы")
    name: str = Field(..., description="Название платформы", max_length=100)
    slug: str = Field(..., description="URL-дружественный идентификатор", max_length=100)
    description: Optional[str] = Field(None, description="Описание платформы")
    is_active: bool = Field(..., description="Статус активности платформы")
    created_at: datetime = Field(..., description="Дата создания записи")
    updated_at: datetime = Field(..., description="Дата последнего обновления")


class GameSchema(BaseModel):
    """Схема данных игры для API ответов с полной связанной информацией."""
    
    model_config = ConfigDict(from_attributes=True)
    
    # Основные данные игры
    id: str = Field(..., description="Уникальный идентификатор игры")
    title: str = Field(..., description="Название игры", max_length=255)
    description: Optional[str] = Field(None, description="Описание игры")
    price: Decimal = Field(..., description="Цена игры", decimal_places=2)
    
    # Метаданные
    cover_image_url: Optional[str] = Field(None, description="URL обложки")
    release_year: Optional[int] = Field(None, description="Год выпуска")
    publisher: Optional[str] = Field(None, description="Издатель")
    steam_app_id: Optional[str] = Field(None, description="ID игры в Steam")
    metacritic_score: Optional[int] = Field(None, description="Оценка Metacritic")
    
    # Статусы
    is_active: bool = Field(..., description="Статус активности")
    is_featured: bool = Field(..., description="Рекомендуемая игра")
    
    # Временные метки
    created_at: datetime = Field(..., description="Дата создания записи")
    updated_at: datetime = Field(..., description="Дата последнего обновления")
    
    # Связанные данные (вложенные объекты)
    developer: DeveloperSchema = Field(..., description="Информация о разработчике")
    genres: List[GenreSchema] = Field(..., description="Список жанров игры")
    platforms: List[PlatformSchema] = Field(..., description="Список платформ игры")
    
    # Вычисляемые поля
    formatted_price: Optional[str] = Field(None, description="Форматированная цена")


class GameListResponse(BaseModel):
    """Ответ API для списка игр."""
    
    games: List[GameSchema] = Field(..., description="Список игр")
    total_count: int = Field(..., description="Общее количество игр")
    page: int = Field(1, description="Номер текущей страницы")
    page_size: int = Field(50, description="Размер страницы")
    has_next: bool = Field(False, description="Есть ли следующая страница")
    has_previous: bool = Field(False, description="Есть ли предыдущая страница")


class GameCreateRequest(BaseModel):
    """Схема для создания новой игры."""
    
    title: str = Field(..., description="Название игры", max_length=255)
    description: Optional[str] = Field(None, description="Описание игры")
    price: Decimal = Field(..., description="Цена игры", decimal_places=2, gt=0)
    developer_id: str = Field(..., description="ID разработчика")
    genre_ids: List[str] = Field(..., description="Список ID жанров")
    platform_ids: List[str] = Field(..., description="Список ID платформ")
    
    # Дополнительные поля
    cover_image_url: Optional[str] = Field(None, description="URL обложки")
    release_year: Optional[int] = Field(None, description="Год выпуска", ge=1970, le=2030)
    publisher: Optional[str] = Field(None, description="Издатель", max_length=255)
    steam_app_id: Optional[str] = Field(None, description="ID игры в Steam", max_length=50)
    metacritic_score: Optional[int] = Field(None, description="Оценка Metacritic", ge=0, le=100)


class GameUpdateRequest(BaseModel):
    """Схема для обновления игры."""
    
    title: Optional[str] = Field(None, description="Название игры", max_length=255)
    description: Optional[str] = Field(None, description="Описание игры")
    price: Optional[Decimal] = Field(None, description="Цена игры", decimal_places=2, gt=0)
    genre_ids: Optional[List[str]] = Field(None, description="Список ID жанров")
    platform_ids: Optional[List[str]] = Field(None, description="Список ID платформ")
    
    # Дополнительные поля
    cover_image_url: Optional[str] = Field(None, description="URL обложки")
    release_year: Optional[int] = Field(None, description="Год выпуска", ge=1970, le=2030)
    publisher: Optional[str] = Field(None, description="Издатель", max_length=255)
    steam_app_id: Optional[str] = Field(None, description="ID игры в Steam", max_length=50)
    metacritic_score: Optional[int] = Field(None, description="Оценка Metacritic", ge=0, le=100)
    is_featured: Optional[bool] = Field(None, description="Рекомендуемая игра")


class ErrorResponse(BaseModel):
    """Стандартная схема для ошибок API."""
    
    error: str = Field(..., description="Код ошибки")
    message: str = Field(..., description="Сообщение об ошибке")
    details: Optional[dict] = Field(None, description="Дополнительные детали ошибки")


class HealthCheckResponse(BaseModel):
    """Схема для проверки состояния сервиса."""
    
    status: str = Field(..., description="Статус сервиса")
    version: str = Field(..., description="Версия API")
    database: str = Field(..., description="Статус базы данных")
    timestamp: datetime = Field(..., description="Время проверки")


class SteamReview(BaseModel):
    """Схема для отзыва Steam."""
    
    author: str = Field(..., description="Автор отзыва")
    review_text: str = Field(..., description="Текст отзыва")
    rating: str = Field(..., description="Рейтинг (positive/negative)")
    date: str = Field(..., description="Дата отзыва")
    playtime_hours: Optional[int] = Field(None, description="Часов в игре")
    helpful_count: int = Field(0, description="Количество отметок 'Полезно'")


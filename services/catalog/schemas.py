"""
Схемы Pydantic для API каталога игр - объекты передачи данных (DTO).

Определяет публичный контракт данных для REST API.
"""

from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class DeveloperResponseSchema(BaseModel):
    """Схема данных разработчика для API ответов."""
    
    model_config = ConfigDict(from_attributes=True, json_encoders={datetime: lambda v: v.isoformat()})
    
    id: str = Field(..., description="Уникальный идентификатор разработчика")
    name: str = Field(..., description="Имя разработчика")
    description: Optional[str] = Field(None, description="Описание разработчика")
    is_active: bool = Field(..., description="Статус активности разработчика")
    created_at: datetime = Field(..., description="Дата создания записи")
    updated_at: datetime = Field(..., description="Дата последнего обновления")


class DeveloperCreateSchema(BaseModel):
    """Схема для создания нового разработчика."""
    
    name: str = Field(..., min_length=1, max_length=255, description="Имя разработчика")
    description: Optional[str] = Field(None, max_length=5000, description="Описание разработчика")


class GenreResponseSchema(BaseModel):
    """Схема данных жанра для API ответов."""
    
    model_config = ConfigDict(from_attributes=True, json_encoders={datetime: lambda v: v.isoformat()})
    
    id: str = Field(..., description="Уникальный идентификатор жанра")
    name: str = Field(..., description="Название жанра")
    slug: str = Field(..., description="URL-дружественный идентификатор")
    description: Optional[str] = Field(None, description="Описание жанра")
    is_active: bool = Field(..., description="Статус активности жанра")
    sort_order: int = Field(..., description="Порядок сортировки")
    created_at: datetime = Field(..., description="Дата создания записи")
    updated_at: datetime = Field(..., description="Дата последнего обновления")


class PlatformResponseSchema(BaseModel):
    """Схема данных платформы для API ответов."""
    
    model_config = ConfigDict(from_attributes=True, json_encoders={datetime: lambda v: v.isoformat()})
    
    id: str = Field(..., description="Уникальный идентификатор платформы")
    name: str = Field(..., description="Название платформы")
    slug: str = Field(..., description="URL-дружественный идентификатор")
    description: Optional[str] = Field(None, description="Описание платформы")
    is_active: bool = Field(..., description="Статус активности платформы")
    created_at: datetime = Field(..., description="Дата создания записи")
    updated_at: datetime = Field(..., description="Дата последнего обновления")


class GameResponseSchema(BaseModel):
    """
    Схема данных игры для API ответов с полной связанной информацией.
    
    Включает вложенные данные о разработчике, жанрах и платформах.
    """
    
    model_config = ConfigDict(from_attributes=True, json_encoders={datetime: lambda v: v.isoformat()})
    
    # Основные данные игры
    id: str = Field(..., description="Уникальный идентификатор игры")
    title: str = Field(..., description="Название игры")
    description: Optional[str] = Field(None, description="Описание игры")
    price: Decimal = Field(..., description="Цена игры")
    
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
    developer: DeveloperResponseSchema = Field(..., description="Информация о разработчике")
    genres: List[GenreResponseSchema] = Field(..., description="Список жанров игры")
    platforms: List[PlatformResponseSchema] = Field(..., description="Список платформ игры")
    
    # Вычисляемые поля
    formatted_price: Optional[str] = Field(None, description="Форматированная цена (например: '999.99 ₽')")


class GameListResponseSchema(BaseModel):
    """Ответ API для списка игр с метаданными пагинации."""
    
    games: List[GameResponseSchema] = Field(..., description="Список игр")
    total_count: int = Field(..., description="Общее количество игр")
    page: int = Field(1, description="Номер текущей страницы", ge=1)
    page_size: int = Field(50, description="Размер страницы", ge=1, le=100)
    has_next: bool = Field(False, description="Есть ли следующая страница")
    has_previous: bool = Field(False, description="Есть ли предыдущая страница")


class GameDetailResponseSchema(GameResponseSchema):
    """Расширенная схема для детальной информации об игре."""
    
    # Дополнительные поля для детального просмотра
    developer_id: str = Field(..., description="ID разработчика")
    genre_names: List[str] = Field(..., description="Названия жанров")
    platform_names: List[str] = Field(..., description="Названия платформ")


class ErrorResponseSchema(BaseModel):
    """Стандартная схема для ошибок API."""
    
    model_config = ConfigDict(json_encoders={datetime: lambda v: v.isoformat()})
    
    error: str = Field(..., description="Код ошибки")
    message: str = Field(..., description="Сообщение об ошибке")
    details: Optional[dict] = Field(None, description="Дополнительные детали ошибки")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Время возникновения ошибки")


class HealthCheckResponseSchema(BaseModel):
    """Схема для проверки состояния сервиса."""
    
    model_config = ConfigDict(json_encoders={datetime: lambda v: v.isoformat()})
    
    status: str = Field(..., description="Статус сервиса")
    version: str = Field(..., description="Версия API")
    service: str = Field(..., description="Название сервиса")
    database: str = Field(..., description="Статус базы данных")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Время проверки")


# Схемы для фильтрации и поиска

class GameFilterSchema(BaseModel):
    """Схема для фильтрации игр."""
    
    developer_id: Optional[str] = Field(None, description="Фильтр по ID разработчика")
    genre_slug: Optional[str] = Field(None, description="Фильтр по slug жанра")
    platform_slug: Optional[str] = Field(None, description="Фильтр по slug платформы")
    is_featured: Optional[bool] = Field(None, description="Фильтр по рекомендуемым")
    min_price: Optional[Decimal] = Field(None, description="Минимальная цена", ge=0)
    max_price: Optional[Decimal] = Field(None, description="Максимальная цена", ge=0)
    search: Optional[str] = Field(None, description="Поиск по названию, описанию или имени разработчика", min_length=2)


class GameCreateSchema(BaseModel):
    """Схема для создания новой игры."""
    
    title: str = Field(..., min_length=1, max_length=255, description="Название игры")
    developer_id: str = Field(..., description="ID разработчика")
    price: Decimal = Field(..., gt=0, description="Цена игры")
    description: Optional[str] = Field(None, max_length=5000, description="Описание игры")
    cover_image_url: Optional[str] = Field(None, max_length=500, description="URL обложки")
    release_year: Optional[int] = Field(None, ge=1970, le=2030, description="Год выпуска")
    publisher: Optional[str] = Field(None, max_length=255, description="Издатель")
    steam_app_id: Optional[str] = Field(None, max_length=50, description="ID игры в Steam")
    metacritic_score: Optional[int] = Field(None, ge=0, le=100, description="Оценка Metacritic")
    is_featured: bool = Field(default=False, description="Рекомендуемая игра")
    genre_ids: List[str] = Field(default=[], description="Список ID жанров")
    platform_ids: List[str] = Field(default=[], description="Список ID платформ")


class GameUpdateSchema(BaseModel):
    """Схема для обновления игры."""
    
    title: Optional[str] = Field(None, min_length=1, max_length=255, description="Название игры")
    developer_id: Optional[str] = Field(None, description="ID разработчика")
    price: Optional[Decimal] = Field(None, gt=0, description="Цена игры")
    description: Optional[str] = Field(None, max_length=5000, description="Описание игры")
    cover_image_url: Optional[str] = Field(None, max_length=500, description="URL обложки")
    release_year: Optional[int] = Field(None, ge=1970, le=2030, description="Год выпуска")
    publisher: Optional[str] = Field(None, max_length=255, description="Издатель")
    steam_app_id: Optional[str] = Field(None, max_length=50, description="ID игры в Steam")
    metacritic_score: Optional[int] = Field(None, ge=0, le=100, description="Оценка Metacritic")
    is_featured: Optional[bool] = Field(None, description="Рекомендуемая игра")
    is_active: Optional[bool] = Field(None, description="Статус активности")
    genre_ids: Optional[List[str]] = Field(None, description="Список ID жанров")
    platform_ids: Optional[List[str]] = Field(None, description="Список ID платформ")


class PaginationSchema(BaseModel):
    """Схема для пагинации."""
    
    page: int = Field(1, description="Номер страницы", ge=1)
    page_size: int = Field(50, description="Размер страницы", ge=1, le=100)


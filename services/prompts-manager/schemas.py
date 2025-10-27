"""
Pydantic схемы для API управления промптами.

Определяет контракты данных для REST API.
"""

from datetime import datetime
from typing import List
from pydantic import BaseModel, Field, ConfigDict


class PromptSchema(BaseModel):
    """Схема данных промпта для API."""
    
    model_config = ConfigDict(from_attributes=True, json_encoders={datetime: lambda v: v.isoformat()})
    
    id: str = Field(..., description="Уникальный идентификатор промпта")
    name: str = Field(..., description="Человекочитаемое название промпта")
    template: str = Field(..., description="Текст шаблона промпта")
    created_at: datetime = Field(..., description="Дата создания записи")
    updated_at: datetime = Field(..., description="Дата последнего обновления")


class PromptUpdateSchema(BaseModel):
    """Схема для обновления промпта."""
    
    template: str = Field(..., min_length=1, description="Новый текст шаблона промпта")


class PromptListResponseSchema(BaseModel):
    """Схема ответа со списком промптов."""
    
    prompts: List[PromptSchema] = Field(..., description="Список промптов")
    total: int = Field(..., description="Общее количество промптов")


class ErrorResponseSchema(BaseModel):
    """Схема ответа с ошибкой."""
    
    detail: str = Field(..., description="Описание ошибки")


class HealthCheckResponseSchema(BaseModel):
    """Схема ответа для проверки здоровья сервиса."""
    
    status: str = Field(..., description="Статус сервиса")
    service: str = Field(..., description="Название сервиса")
    timestamp: datetime = Field(..., description="Время проверки")


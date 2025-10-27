"""
Общий сервис для работы с промптами.

Предоставляет функции для прямого доступа к промптам
без HTTP запросов между микросервисами.
"""

from typing import Optional
from sqlalchemy.orm import Session
from database import get_db_session
from database.models import Prompt


class PromptsService:
    """
    Общий сервис для работы с промптами.
    
    Предоставляет функции для прямого доступа к промптам
    без необходимости HTTP запросов между микросервисами.
    """
    
    def __init__(self):
        """Инициализация сервиса."""
        pass
    
    def _get_db_session(self) -> Session:
        """Получение сессии базы данных."""
        return get_db_session()
    
    def get_prompt_by_id(self, prompt_id: str) -> Optional[str]:
        """
        Получение промпта по ID.
        
        Args:
            prompt_id: ID промпта (например, 'recommendation_prompt')
            
        Returns:
            Текст шаблона промпта или None если не найден
        """
        db = self._get_db_session()
        try:
            prompt = db.query(Prompt).filter(Prompt.id == prompt_id).first()
            
            if not prompt:
                return None
            
            return prompt.template
        finally:
            db.close()
    
    def get_prompt_template(self, prompt_id: str) -> str:
        """
        Получение шаблона промпта с fallback.
        
        Args:
            prompt_id: ID промпта
            
        Returns:
            Текст шаблона промпта или пустую строку если не найден
        """
        template = self.get_prompt_by_id(prompt_id)
        return template or ""

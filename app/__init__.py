"""
Общие схемы для приложения "Атомная Лавка".
"""

from .schemas import *

__all__ = [
    'DeveloperSchema',
    'GenreSchema',
    'PlatformSchema',
    'GameSchema',
    'GameListResponse',
    'GameCreateRequest',
    'GameUpdateRequest',
    'ErrorResponse',
    'HealthCheckResponse'
]


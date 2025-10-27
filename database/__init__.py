"""
Модуль базы данных для магазина игр "Атомная Лавка".
"""

from .database import (
    database,
    get_db_session,
    get_db,
    init_database,
    reset_database,
    get_database_info
)

from .models import (
    Base,
    User,
    Developer,
    Genre,
    Platform,
    Game,
    Order,
    OrderItem,
    Prompt,
    CatalogRepository,
    game_genres,
    game_platforms
)

__all__ = [
    'database',
    'get_db_session',
    'get_db',
    'init_database',
    'reset_database',
    'get_database_info',
    'Base',
    'User',
    'Developer',
    'Genre',
    'Platform',
    'Game',
    'Order',
    'OrderItem',
    'Prompt',
    'CatalogRepository',
    'game_genres',
    'game_platforms'
]


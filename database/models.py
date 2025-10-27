"""
Доменная модель каталога игр в соответствии с принципами DDD.

Модель включает:
- User (Пользователь) - сущность
- Developer (Разработчик) - сущность
- Genre (Жанр) - сущность  
- Platform (Платформа) - сущность
- Game (Игра) - агрегат-корень

Связи:
- Developer -> Game: один-ко-многим
- Game <-> Genre: многие-ко-многим через промежуточную таблицу
- Game <-> Platform: многие-ко-многим через промежуточную таблицу
"""

from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import uuid4

from sqlalchemy import (
    Column, String, Text, DECIMAL, DateTime, ForeignKey, 
    Table, Boolean, Integer, UniqueConstraint, Float
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, Session
from sqlalchemy.sql import func

# Базовый класс для всех моделей
Base = declarative_base()


class TimestampMixin:
    """Миксин для добавления временных меток создания и обновления."""
    
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)


class BaseEntity(Base, TimestampMixin):
    """Базовый класс для всех доменных сущностей."""
    
    __abstract__ = True
    
    # Используем STRING вместо UUID для совместимости с SQLite
    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()), nullable=False)


class User(BaseEntity):
    """
    Сущность Пользователь.
    
    Представляет зарегистрированного пользователя системы.
    """
    
    __tablename__ = 'users'
    
    # Атрибуты
    email = Column(String(255), nullable=False, unique=True, index=True)
    hashed_password = Column(String(255), nullable=False)
    
    # Ограничения
    __table_args__ = (
        UniqueConstraint('email', name='uq_user_email'),
    )
    
    def __init__(self, email: str, hashed_password: str):
        """Создание нового пользователя."""
        self.email = email.strip().lower()
        self.hashed_password = hashed_password
    
    def update_password(self, new_hashed_password: str) -> None:
        """Обновление пароля пользователя."""
        self.hashed_password = new_hashed_password
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}')>"


# Промежуточная таблица для связи многие-ко-многим между Game и Genre
game_genres = Table(
    'game_genres',
    Base.metadata,
    Column('game_id', String(36), ForeignKey('games.id'), primary_key=True),
    Column('genre_id', String(36), ForeignKey('genres.id'), primary_key=True),
    Column('created_at', DateTime, server_default=func.now(), nullable=False)
)


# Промежуточная таблица для связи многие-ко-многим между Game и Platform
game_platforms = Table(
    'game_platforms',
    Base.metadata,
    Column('game_id', String(36), ForeignKey('games.id'), primary_key=True),
    Column('platform_id', String(36), ForeignKey('platforms.id'), primary_key=True),
    Column('created_at', DateTime, server_default=func.now(), nullable=False)
)


class Developer(BaseEntity):
    """
    Сущность Разработчик.
    
    Представляет разработчика игр в системе.
    """
    
    __tablename__ = 'developers'
    
    # Атрибуты
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Связи
    games = relationship(
        "Game", 
        back_populates="developer",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )
    
    # Ограничения
    __table_args__ = (
        UniqueConstraint('name', name='uq_developer_name'),
    )
    
    def __init__(self, name: str, description: Optional[str] = None):
        """Создание нового разработчика."""
        self.name = name.strip()
        self.description = description.strip() if description else None
        self.is_active = True
    
    @property
    def games_count(self) -> int:
        """Количество активных игр разработчика."""
        return self.games.filter_by(is_active=True).count()
    
    def deactivate(self) -> None:
        """Деактивация разработчика (мягкое удаление)."""
        self.is_active = False
    
    def activate(self) -> None:
        """Активация разработчика."""
        self.is_active = True
    
    def __repr__(self) -> str:
        return f"<Developer(id={self.id}, name='{self.name}')>"


class Genre(BaseEntity):
    """
    Сущность Жанр.
    
    Представляет жанр для группировки игр.
    """
    
    __tablename__ = 'genres'
    
    # Атрибуты
    name = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=True)
    slug = Column(String(100), nullable=False, unique=True, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    sort_order = Column(Integer, default=0, nullable=False)
    
    # Связи
    games = relationship(
        "Game",
        secondary=game_genres,
        back_populates="genres",
        lazy="dynamic"
    )
    
    # Ограничения
    __table_args__ = (
        UniqueConstraint('name', name='uq_genre_name'),
        UniqueConstraint('slug', name='uq_genre_slug'),
    )
    
    def __init__(self, name: str, description: Optional[str] = None, slug: Optional[str] = None):
        """Создание нового жанра."""
        self.name = name.strip()
        self.description = description.strip() if description else None
        self.slug = slug or self._generate_slug(name)
        self.is_active = True
        self.sort_order = 0
    
    @staticmethod
    def _generate_slug(name: str) -> str:
        """Генерация slug из названия жанра."""
        import re
        slug = re.sub(r'[^\w\s-]', '', name.lower())
        slug = re.sub(r'[-\s]+', '-', slug)
        return slug.strip('-')
    
    @property
    def games_count(self) -> int:
        """Количество активных игр в жанре."""
        return self.games.filter_by(is_active=True).count()
    
    def deactivate(self) -> None:
        """Деактивация жанра (мягкое удаление)."""
        self.is_active = False
    
    def activate(self) -> None:
        """Активация жанра."""
        self.is_active = True
    
    def __repr__(self) -> str:
        return f"<Genre(id={self.id}, name='{self.name}', slug='{self.slug}')>"


class Platform(BaseEntity):
    """
    Сущность Платформа.
    
    Представляет игровую платформу (PC, XBOX, PS, Nintendo).
    """
    
    __tablename__ = 'platforms'
    
    # Атрибуты
    name = Column(String(100), nullable=False, index=True)
    slug = Column(String(100), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Связи
    games = relationship(
        "Game",
        secondary=game_platforms,
        back_populates="platforms",
        lazy="dynamic"
    )
    
    # Ограничения
    __table_args__ = (
        UniqueConstraint('name', name='uq_platform_name'),
        UniqueConstraint('slug', name='uq_platform_slug'),
    )
    
    def __init__(self, name: str, slug: Optional[str] = None, description: Optional[str] = None):
        """Создание новой платформы."""
        self.name = name.strip()
        self.slug = slug or name.lower()
        self.description = description.strip() if description else None
        self.is_active = True
    
    @property
    def games_count(self) -> int:
        """Количество активных игр на платформе."""
        return self.games.filter_by(is_active=True).count()
    
    def deactivate(self) -> None:
        """Деактивация платформы."""
        self.is_active = False
    
    def activate(self) -> None:
        """Активация платформы."""
        self.is_active = True
    
    def __repr__(self) -> str:
        return f"<Platform(id={self.id}, name='{self.name}', slug='{self.slug}')>"


class Game(BaseEntity):
    """
    Агрегат-корень Игра.
    
    Центральная сущность домена каталога игр, содержащая всю информацию
    об игре и управляющая бизнес-логикой.
    """
    
    __tablename__ = 'games'
    
    # Атрибуты
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    price = Column(DECIMAL(10, 2), nullable=False, index=True)
    cover_image_url = Column(String(500), nullable=True)
    
    # Метаданные игры
    release_year = Column(Integer, nullable=True)
    publisher = Column(String(255), nullable=True)  # Издатель
    steam_app_id = Column(String(50), nullable=True)  # ID игры в Steam для получения отзывов
    metacritic_score = Column(Integer, nullable=True)  # Оценка Metacritic
    
    # Статусы
    is_active = Column(Boolean, default=True, nullable=False)
    is_featured = Column(Boolean, default=False, nullable=False)  # Рекомендуемая
    
    # Внешние ключи
    developer_id = Column(String(36), ForeignKey('developers.id'), nullable=False, index=True)
    
    # Связи
    developer = relationship("Developer", back_populates="games")
    genres = relationship(
        "Genre",
        secondary=game_genres,
        back_populates="games",
        lazy="selectin"
    )
    platforms = relationship(
        "Platform",
        secondary=game_platforms,
        back_populates="games",
        lazy="selectin"
    )
    
    # Ограничения
    __table_args__ = (
        UniqueConstraint('title', 'developer_id', name='uq_game_title_developer'),
    )
    
    def __init__(
        self, 
        title: str, 
        developer_id: str, 
        price: Decimal, 
        description: Optional[str] = None,
        cover_image_url: Optional[str] = None
    ):
        """Создание новой игры."""
        self.title = title.strip()
        self.developer_id = developer_id
        self.price = Decimal(str(price))
        self.description = description.strip() if description else None
        self.cover_image_url = cover_image_url
        self.is_active = True
        self.is_featured = False
    
    def update_price(self, new_price: Decimal) -> None:
        """Обновление цены с валидацией."""
        if new_price <= 0:
            raise ValueError("Цена должна быть больше нуля")
        self.price = Decimal(str(new_price))
    
    def add_genre(self, genre: Genre) -> None:
        """Добавление жанра к игре."""
        if genre not in self.genres:
            self.genres.append(genre)
    
    def remove_genre(self, genre: Genre) -> None:
        """Удаление жанра из игры."""
        if genre in self.genres:
            self.genres.remove(genre)
    
    def add_platform(self, platform: Platform) -> None:
        """Добавление платформы к игре."""
        if platform not in self.platforms:
            self.platforms.append(platform)
    
    def remove_platform(self, platform: Platform) -> None:
        """Удаление платформы из игры."""
        if platform in self.platforms:
            self.platforms.remove(platform)
    
    def set_as_featured(self) -> None:
        """Пометить как рекомендуемую."""
        self.is_featured = True
    
    def unset_as_featured(self) -> None:
        """Убрать из рекомендуемых."""
        self.is_featured = False
    
    def deactivate(self) -> None:
        """Деактивация игры (мягкое удаление)."""
        self.is_active = False
    
    def activate(self) -> None:
        """Активация игры."""
        self.is_active = True
    
    def update_metadata(
        self,
        release_year: Optional[int] = None,
        publisher: Optional[str] = None,
        steam_app_id: Optional[str] = None,
        metacritic_score: Optional[int] = None
    ) -> None:
        """Обновление метаданных игры."""
        if release_year is not None:
            self.release_year = release_year
        if publisher is not None:
            self.publisher = publisher
        if steam_app_id is not None:
            self.steam_app_id = steam_app_id
        if metacritic_score is not None:
            self.metacritic_score = metacritic_score
    
    @property
    def formatted_price(self) -> str:
        """Форматированная цена для отображения."""
        return f"{self.price:.2f} ₽"
    
    @property
    def genre_names(self) -> List[str]:
        """Список названий жанров."""
        return [genre.name for genre in self.genres]
    
    @property
    def platform_names(self) -> List[str]:
        """Список названий платформ."""
        return [platform.name for platform in self.platforms]
    
    def is_in_genre(self, genre_slug: str) -> bool:
        """Проверка принадлежности к жанру по slug."""
        return any(g.slug == genre_slug for g in self.genres)
    
    def is_on_platform(self, platform_slug: str) -> bool:
        """Проверка доступности на платформе по slug."""
        return any(p.slug == platform_slug for p in self.platforms)
    
    def __repr__(self) -> str:
        return f"<Game(id={self.id}, title='{self.title}', price={self.price})>"


class Order(BaseEntity):
    """
    Сущность Заказ.
    
    Представляет заказ покупателя в системе.
    """
    
    __tablename__ = 'orders'
    
    # Атрибуты
    total_price = Column(DECIMAL(10, 2), nullable=False)
    status = Column(String(50), default='pending', nullable=False)  # pending, confirmed, cancelled, completed
    
    # Связи
    order_items = relationship(
        "OrderItem", 
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin"
    )
    
    def __init__(self, total_price: Decimal):
        """Создание нового заказа."""
        self.total_price = Decimal(str(total_price))
        self.status = 'pending'
    
    def confirm(self) -> None:
        """Подтверждение заказа."""
        self.status = 'confirmed'
    
    def cancel(self) -> None:
        """Отмена заказа."""
        self.status = 'cancelled'
    
    def complete(self) -> None:
        """Завершение заказа."""
        self.status = 'completed'
    
    @property
    def items_count(self) -> int:
        """Количество позиций в заказе."""
        return len(self.order_items)
    
    @property
    def total_items_quantity(self) -> int:
        """Общее количество товаров в заказе."""
        return sum(item.quantity for item in self.order_items)
    
    def __repr__(self) -> str:
        return f"<Order(id={self.id}, total_price={self.total_price}, status='{self.status}')>"


class OrderItem(BaseEntity):
    """
    Сущность Позиция заказа.
    
    Представляет отдельную позицию (товар) в заказе с зафиксированной ценой.
    """
    
    __tablename__ = 'order_items'
    
    # Атрибуты
    game_id = Column(String(36), nullable=False, index=True)  # ID игры на момент заказа
    title = Column(String(255), nullable=False)  # Название на момент заказа
    price = Column(DECIMAL(10, 2), nullable=False)  # Цена на момент заказа
    quantity = Column(Integer, nullable=False)
    subtotal = Column(DECIMAL(10, 2), nullable=False)  # price * quantity
    
    # Внешние ключи
    order_id = Column(String(36), ForeignKey('orders.id'), nullable=False, index=True)
    
    # Связи
    order = relationship("Order", back_populates="order_items")
    
    def __init__(
        self, 
        order_id: str,
        game_id: str, 
        title: str,
        price: Decimal, 
        quantity: int
    ):
        """Создание новой позиции заказа."""
        self.order_id = order_id
        self.game_id = game_id
        self.title = title.strip()
        self.price = Decimal(str(price))
        self.quantity = quantity
        self.subtotal = self.price * quantity
    
    def update_quantity(self, new_quantity: int) -> None:
        """Обновление количества с пересчетом subtotal."""
        if new_quantity <= 0:
            raise ValueError("Количество должно быть больше нуля")
        self.quantity = new_quantity
        self.subtotal = self.price * self.quantity
    
    def __repr__(self) -> str:
        return f"<OrderItem(id={self.id}, game_id={self.game_id}, quantity={self.quantity}, subtotal={self.subtotal})>"


class Prompt(Base, TimestampMixin):
    """
    Сущность Промпт.
    
    Представляет шаблон промпта для использования в различных сервисах AI.
    ID задается вручную (например, 'recommendation_prompt').
    """
    
    __tablename__ = 'prompts'
    
    # Атрибуты
    id = Column(String(100), primary_key=True, nullable=False)  # Ручной ID
    name = Column(String(255), nullable=False)  # Человекочитаемое название
    template = Column(Text, nullable=False)  # Текст промпта
    
    # Ограничения
    __table_args__ = (
        UniqueConstraint('name', name='uq_prompt_name'),
    )
    
    def __init__(self, id: str, name: str, template: str):
        """Создание нового промпта."""
        self.id = id.strip()
        self.name = name.strip()
        self.template = template
    
    def update_template(self, new_template: str) -> None:
        """Обновление шаблона промпта."""
        self.template = new_template
    
    def __repr__(self) -> str:
        return f"<Prompt(id='{self.id}', name='{self.name}')>"


class CatalogRepository:
    """Репозиторий для работы с каталогом игр."""
    
    def __init__(self, session: Session):
        self.session = session
    
    def get_game_by_id(self, game_id: str) -> Optional[Game]:
        """Получение игры по ID."""
        return self.session.query(Game).filter(
            Game.id == game_id,
            Game.is_active == True
        ).first()
    
    def get_games_by_developer(self, developer_id: str) -> List[Game]:
        """Получение всех игр разработчика."""
        return self.session.query(Game).filter(
            Game.developer_id == developer_id,
            Game.is_active == True
        ).all()
    
    def get_games_by_genre(self, genre_slug: str) -> List[Game]:
        """Получение игр по жанру."""
        return self.session.query(Game).join(
            game_genres
        ).join(Genre).filter(
            Genre.slug == genre_slug,
            Genre.is_active == True,
            Game.is_active == True
        ).all()
    
    def get_games_by_platform(self, platform_slug: str) -> List[Game]:
        """Получение игр по платформе."""
        return self.session.query(Game).join(
            game_platforms
        ).join(Platform).filter(
            Platform.slug == platform_slug,
            Platform.is_active == True,
            Game.is_active == True
        ).all()
    
    def get_featured_games(self, limit: int = 10) -> List[Game]:
        """Получение рекомендуемых игр."""
        return self.session.query(Game).filter(
            Game.is_featured == True,
            Game.is_active == True
        ).limit(limit).all()
    
    def search_games(self, query: str) -> List[Game]:
        """Поиск игр по названию или описанию."""
        search_filter = f"%{query.lower()}%"
        return self.session.query(Game).join(Developer).filter(
            Game.is_active == True,
            (Game.title.ilike(search_filter) | 
             Game.description.ilike(search_filter) |
             Developer.name.ilike(search_filter))
        ).all()
    
    def save_game(self, game: Game) -> Game:
        """Сохранение игры."""
        self.session.add(game)
        self.session.flush()
        return game
    
    def save_developer(self, developer: Developer) -> Developer:
        """Сохранение разработчика."""
        self.session.add(developer)
        self.session.flush()
        return developer
    
    def save_genre(self, genre: Genre) -> Genre:
        """Сохранение жанра."""
        self.session.add(genre)
        self.session.flush()
        return genre
    
    def save_platform(self, platform: Platform) -> Platform:
        """Сохранение платформы."""
        self.session.add(platform)
        self.session.flush()
        return platform


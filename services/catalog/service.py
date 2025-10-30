"""
Сервисный слой для каталога игр.

Содержит бизнес-логику и координирует работу между API слоем и слоем данных.
Оптимизирует запросы к базе данных для предотвращения проблемы N+1.
"""

from typing import List, Optional
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import func, or_

from database import Developer, Genre, Platform, Game, CatalogRepository
from .schemas import (
    GameResponseSchema, 
    GameListResponseSchema,
    GameCreateSchema,
    GameUpdateSchema,
    GameFilterSchema,
    DeveloperResponseSchema,
    DeveloperCreateSchema,
    PaginationSchema
)


class CatalogService:
    """
    Сервис каталога игр.
    
    Обеспечивает бизнес-логику для работы с каталогом игр,
    включая оптимизированные запросы к базе данных.
    """
    
    def __init__(self, db_session: Session):
        """
        Инициализация сервиса.
        
        Args:
            db_session: Сессия базы данных
        """
        self.db_session = db_session
        self.repository = CatalogRepository(db_session)
    
    def get_all_games_with_relations(
        self,
        filters: Optional[GameFilterSchema] = None,
        pagination: Optional[PaginationSchema] = None
    ) -> GameListResponseSchema:
        """
        Получение списка всех игр с полной связанной информацией.
        
        Использует оптимизированный запрос с eager loading для предотвращения N+1.
        
        Args:
            filters: Параметры фильтрации
            pagination: Параметры пагинации
            
        Returns:
            Список игр с метаданными пагинации
        """
        # Устанавливаем значения по умолчанию
        if pagination is None:
            pagination = PaginationSchema()
        
        # Создаем базовый запрос с eager loading для предотвращения N+1
        query = self.db_session.query(Game).options(
            selectinload(Game.developer),  # Загружаем разработчика
            selectinload(Game.genres),  # Загружаем жанры
            selectinload(Game.platforms)  # Загружаем платформы
        ).filter(
            Game.is_active == True
        )
        
        # Применяем фильтры
        if filters:
            query = self._apply_filters(query, filters)
        
        # Подсчитываем общее количество записей
        total_count = query.count()
        
        # Применяем пагинацию
        offset = (pagination.page - 1) * pagination.page_size
        games = query.offset(offset).limit(pagination.page_size).all()
        
        # Преобразуем в схемы ответа с вычисляемыми полями
        game_schemas = []
        for game in games:
            schema = GameResponseSchema.model_validate(game)
            # Добавляем вычисляемые поля
            schema.formatted_price = game.formatted_price
            game_schemas.append(schema)
        
        # Вычисляем метаданные пагинации
        has_next = offset + pagination.page_size < total_count
        has_previous = pagination.page > 1
        
        return GameListResponseSchema(
            games=game_schemas,
            total_count=total_count,
            page=pagination.page,
            page_size=pagination.page_size,
            has_next=has_next,
            has_previous=has_previous
        )
    
    def get_game_by_id_with_relations(self, game_id: str) -> Optional[GameResponseSchema]:
        """
        Получение игры по ID с полной связанной информацией.
        
        Args:
            game_id: ID игры
            
        Returns:
            Игра с полной информацией или None
        """
        game = self.db_session.query(Game).options(
            selectinload(Game.developer),
            selectinload(Game.genres),
            selectinload(Game.platforms)
        ).filter(
            Game.id == game_id,
            Game.is_active == True
        ).first()
        
        if not game:
            return None
        
        schema = GameResponseSchema.model_validate(game)
        # Добавляем вычисляемые поля
        schema.formatted_price = game.formatted_price
        
        return schema
    
    def get_featured_games_with_relations(self, limit: int = 10) -> List[GameResponseSchema]:
        """
        Получение рекомендуемых игр с полной связанной информацией.
        
        Args:
            limit: Максимальное количество игр
            
        Returns:
            Список рекомендуемых игр
        """
        games = self.db_session.query(Game).options(
            selectinload(Game.developer),
            selectinload(Game.genres),
            selectinload(Game.platforms)
        ).filter(
            Game.is_featured == True,
            Game.is_active == True
        ).limit(limit).all()
        
        result = []
        for game in games:
            schema = GameResponseSchema.model_validate(game)
            schema.formatted_price = game.formatted_price
            result.append(schema)
        
        return result
    
    def search_games_with_relations(
        self,
        search_query: str,
        pagination: Optional[PaginationSchema] = None
    ) -> GameListResponseSchema:
        """
        Поиск игр с полной связанной информацией.
        
        Args:
            search_query: Поисковый запрос
            pagination: Параметры пагинации
            
        Returns:
            Результаты поиска с метаданными пагинации
        """
        if pagination is None:
            pagination = PaginationSchema()
        
        search_filter = f"%{search_query.lower()}%"
        
        query = self.db_session.query(Game).options(
            selectinload(Game.developer),
            selectinload(Game.genres),
            selectinload(Game.platforms)
        ).join(Developer).filter(
            Game.is_active == True,
            or_(
                func.lower(Game.title).like(search_filter),
                func.lower(Game.description).like(search_filter),
                func.lower(Developer.name).like(search_filter)
            )
        )
        
        total_count = query.count()
        
        offset = (pagination.page - 1) * pagination.page_size
        games = query.offset(offset).limit(pagination.page_size).all()
        
        game_schemas = []
        for game in games:
            schema = GameResponseSchema.model_validate(game)
            schema.formatted_price = game.formatted_price
            game_schemas.append(schema)
        
        has_next = offset + pagination.page_size < total_count
        has_previous = pagination.page > 1
        
        return GameListResponseSchema(
            games=game_schemas,
            total_count=total_count,
            page=pagination.page,
            page_size=pagination.page_size,
            has_next=has_next,
            has_previous=has_previous
        )
    
    def _apply_filters(self, query, filters: GameFilterSchema):
        """
        Применение фильтров к запросу.
        
        Args:
            query: SQLAlchemy запрос
            filters: Параметры фильтрации
            
        Returns:
            Модифицированный запрос
        """
        if filters.developer_id:
            query = query.filter(Game.developer_id == filters.developer_id)
        
        if filters.genre_slug:
            query = query.join(Game.genres).filter(
                Genre.slug == filters.genre_slug,
                Genre.is_active == True
            )
        
        if filters.platform_slug:
            query = query.join(Game.platforms).filter(
                Platform.slug == filters.platform_slug,
                Platform.is_active == True
            )
        
        if filters.is_featured is not None:
            query = query.filter(Game.is_featured == filters.is_featured)
        
        if filters.min_price is not None:
            query = query.filter(Game.price >= filters.min_price)
        
        if filters.max_price is not None:
            query = query.filter(Game.price <= filters.max_price)
        
        if filters.search:
            search_filter = f"%{filters.search.lower()}%"
            query = query.join(Developer).filter(
                or_(
                    func.lower(Game.title).like(search_filter),
                    func.lower(Game.description).like(search_filter),
                    func.lower(Developer.name).like(search_filter)
                )
            )
        
        return query
    
    def create_game(self, game_data: GameCreateSchema) -> GameResponseSchema:
        """
        Создание новой игры.
        
        Args:
            game_data: Данные для создания игры
            
        Returns:
            Созданная игра с полной информацией
            
        Raises:
            ValueError: Если разработчик не найден или жанры/платформы не существуют
        """
        # Проверяем, что разработчик существует и активен
        developer = self.db_session.query(Developer).filter(
            Developer.id == game_data.developer_id,
            Developer.is_active == True
        ).first()
        
        if not developer:
            raise ValueError(f"Developer with id {game_data.developer_id} not found or inactive")
        
        # Проверяем, что все жанры существуют и активны
        if game_data.genre_ids:
            existing_genres = self.db_session.query(Genre).filter(
                Genre.id.in_(game_data.genre_ids),
                Genre.is_active == True
            ).all()
            
            if len(existing_genres) != len(game_data.genre_ids):
                raise ValueError("One or more genres not found or inactive")
        
        # Проверяем, что все платформы существуют и активны
        if game_data.platform_ids:
            existing_platforms = self.db_session.query(Platform).filter(
                Platform.id.in_(game_data.platform_ids),
                Platform.is_active == True
            ).all()
            
            if len(existing_platforms) != len(game_data.platform_ids):
                raise ValueError("One or more platforms not found or inactive")
        
        # Создаем новую игру
        game = Game(
            title=game_data.title,
            developer_id=game_data.developer_id,
            price=game_data.price,
            description=game_data.description,
            cover_image_url=game_data.cover_image_url
        )
        
        # Устанавливаем дополнительные поля
        game.release_year = game_data.release_year
        game.publisher = game_data.publisher
        game.steam_app_id = game_data.steam_app_id
        game.metacritic_score = game_data.metacritic_score
        game.is_featured = game_data.is_featured
        
        # Добавляем жанры
        if game_data.genre_ids:
            genres = self.db_session.query(Genre).filter(
                Genre.id.in_(game_data.genre_ids)
            ).all()
            game.genres = genres
        
        # Добавляем платформы
        if game_data.platform_ids:
            platforms = self.db_session.query(Platform).filter(
                Platform.id.in_(game_data.platform_ids)
            ).all()
            game.platforms = platforms
        
        # Сохраняем в базе данных
        self.db_session.add(game)
        self.db_session.commit()
        self.db_session.refresh(game)
        
        # Возвращаем полную информацию
        return self.get_game_by_id_with_relations(game.id)
    
    def update_game(self, game_id: str, game_data: GameUpdateSchema) -> Optional[GameResponseSchema]:
        """
        Обновление игры.
        
        Args:
            game_id: ID игры для обновления
            game_data: Данные для обновления
            
        Returns:
            Обновленная игра с полной информацией или None если не найдена
            
        Raises:
            ValueError: Если разработчик не найден или жанры/платформы не существуют
        """
        # Находим игру
        game = self.db_session.query(Game).filter(
            Game.id == game_id,
            Game.is_active == True
        ).first()
        
        if not game:
            return None
        
        # Проверяем разработчика, если он изменяется
        if game_data.developer_id is not None:
            developer = self.db_session.query(Developer).filter(
                Developer.id == game_data.developer_id,
                Developer.is_active == True
            ).first()
            
            if not developer:
                raise ValueError(f"Developer with id {game_data.developer_id} not found or inactive")
        
        # Проверяем жанры, если они изменяются
        if game_data.genre_ids is not None:
            existing_genres = self.db_session.query(Genre).filter(
                Genre.id.in_(game_data.genre_ids),
                Genre.is_active == True
            ).all()
            
            if len(existing_genres) != len(game_data.genre_ids):
                raise ValueError("One or more genres not found or inactive")
        
        # Проверяем платформы, если они изменяются
        if game_data.platform_ids is not None:
            existing_platforms = self.db_session.query(Platform).filter(
                Platform.id.in_(game_data.platform_ids),
                Platform.is_active == True
            ).all()
            
            if len(existing_platforms) != len(game_data.platform_ids):
                raise ValueError("One or more platforms not found or inactive")
        
        # Обновляем поля
        update_data = game_data.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            if field == "genre_ids":
                # Обрабатываем жанры отдельно
                if value is not None:
                    genres = self.db_session.query(Genre).filter(
                        Genre.id.in_(value)
                    ).all()
                    # Явно очищаем старые жанры перед установкой новых
                    game.genres.clear()
                    game.genres = genres
            elif field == "platform_ids":
                # Обрабатываем платформы отдельно
                if value is not None:
                    platforms = self.db_session.query(Platform).filter(
                        Platform.id.in_(value)
                    ).all()
                    # Явно очищаем старые платформы перед установкой новых
                    game.platforms.clear()
                    game.platforms = platforms
            else:
                # Обновляем обычные поля
                setattr(game, field, value)
        
        # Сохраняем изменения
        self.db_session.commit()
        self.db_session.refresh(game)
        
        # Возвращаем полную информацию
        return self.get_game_by_id_with_relations(game.id)
    
    def delete_game(self, game_id: str) -> bool:
        """
        Удаление игры (мягкое удаление - деактивация).
        
        Args:
            game_id: ID игры для удаления
            
        Returns:
            True если игра была найдена и удалена, False если не найдена
        """
        game = self.db_session.query(Game).filter(
            Game.id == game_id,
            Game.is_active == True
        ).first()
        
        if not game:
            return False
        
        # Выполняем мягкое удаление
        game.deactivate()
        self.db_session.commit()
        
        return True

    def create_developer(self, developer_data: DeveloperCreateSchema) -> DeveloperResponseSchema:
        """
        Создание нового разработчика.
        
        Args:
            developer_data: Данные для создания разработчика
            
        Returns:
            Схема созданного разработчика
            
        Raises:
            ValueError: Если разработчик с таким именем уже существует
        """
        # Проверяем, не существует ли уже разработчик с таким именем
        existing_developer = self.db_session.query(Developer).filter(
            func.lower(Developer.name) == func.lower(developer_data.name),
            Developer.is_active == True
        ).first()
        
        if existing_developer:
            raise ValueError(f"Разработчик с именем '{developer_data.name}' уже существует")
        
        # Создаем нового разработчика
        new_developer = Developer(
            name=developer_data.name,
            description=developer_data.description
        )
        
        self.db_session.add(new_developer)
        self.db_session.commit()
        self.db_session.refresh(new_developer)
        
        return DeveloperResponseSchema.model_validate(new_developer)

    def get_all_genres(self) -> List[dict]:
        """
        Получить список всех активных жанров.
        
        Returns:
            Список жанров
        """
        genres = self.db_session.query(Genre).filter(
            Genre.is_active == True
        ).order_by(Genre.sort_order, Genre.name).all()
        
        return [
            {
                "id": genre.id,
                "name": genre.name,
                "slug": genre.slug,
                "description": genre.description,
                "is_active": genre.is_active,
                "sort_order": genre.sort_order
            }
            for genre in genres
        ]
    
    def get_all_platforms(self) -> List[dict]:
        """
        Получить список всех активных платформ.
        
        Returns:
            Список платформ
        """
        platforms = self.db_session.query(Platform).filter(
            Platform.is_active == True
        ).order_by(Platform.name).all()
        
        return [
            {
                "id": platform.id,
                "name": platform.name,
                "slug": platform.slug
            }
            for platform in platforms
        ]
    
    def get_all_developers(self) -> List[dict]:
        """
        Получить список всех разработчиков.
        
        Returns:
            Список разработчиков
        """
        developers = self.db_session.query(Developer).order_by(Developer.name).all()
        
        return [
            {
                "id": developer.id,
                "name": developer.name
            }
            for developer in developers
        ]

    def get_database_stats(self) -> dict:
        """
        Получение статистики базы данных для мониторинга.
        
        Returns:
            Словарь со статистикой
        """
        stats = {
            "total_games": self.db_session.query(Game).filter(Game.is_active == True).count(),
            "featured_games": self.db_session.query(Game).filter(
                Game.is_featured == True,
                Game.is_active == True
            ).count(),
            "total_developers": self.db_session.query(Developer).filter(Developer.is_active == True).count(),
            "total_genres": self.db_session.query(Genre).filter(Genre.is_active == True).count(),
            "total_platforms": self.db_session.query(Platform).filter(Platform.is_active == True).count()
        }
        
        return stats


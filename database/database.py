"""
Модуль подключения к MySQL базе данных для магазина игр "Атомная Лавка".

Этот модуль служит единой точкой доступа к слою персистентности для всех микросервисов.
Предоставляет настройки подключения, фабрику сессий и функции инициализации базы данных.
"""

import os
from pathlib import Path
from typing import Generator, Optional
from contextlib import contextmanager

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Загрузка переменных окружения из .env файла
load_dotenv()
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, Session

try:
    from .models import Base
except ImportError:
    # Fallback для прямого запуска
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from database.models import Base


class MySQLDatabase:
    """
    Класс для управления подключением к MySQL базе данных.
    
    Предоставляет единую точку доступа к базе данных для всех микросервисов,
    включая фабрику сессий и функции инициализации.
    """
    
    def __init__(self, database_url: str, echo: bool = False):
        """
        Инициализация подключения к MySQL.
        
        Args:
            database_url: URL подключения к MySQL базе данных
            echo: Включить логирование SQL запросов
        """
        self.database_url = database_url
        self.echo = echo
        self._engine: Optional[Engine] = None
        self._session_factory: Optional[sessionmaker] = None
    
    @property
    def engine(self) -> Engine:
        """Получение движка SQLAlchemy с ленивой инициализацией."""
        if self._engine is None:
            self._engine = self._create_engine()
        return self._engine
    
    @property
    def session_factory(self) -> sessionmaker:
        """Получение фабрики сессий с ленивой инициализацией."""
        if self._session_factory is None:
            self._session_factory = self._create_session_factory()
        return self._session_factory
    
    def _create_engine(self) -> Engine:
        """Создание движка SQLAlchemy для MySQL."""
        # Создаем движок с оптимизированными настройками для MySQL
        engine = create_engine(
            self.database_url,
            echo=self.echo,
            # Настройки пула подключений для MySQL
            pool_pre_ping=True,
            pool_recycle=3600,  # Переподключение каждый час
            pool_size=20,  # Размер пула подключений
            max_overflow=30,  # Максимальное количество дополнительных подключений
            # Параметры подключения для MySQL
            connect_args={
                "charset": "utf8mb4",
                "use_unicode": True,
            }
        )
        
        return engine
    
    def _create_session_factory(self) -> sessionmaker:
        """Создание фабрики сессий."""
        return sessionmaker(
            bind=self.engine,
            autocommit=False,
            autoflush=False,
            expire_on_commit=True,  # Стандартное поведение для MySQL
        )
    
    
    def create_tables(self) -> None:
        """
        Создание всех таблиц в базе данных на основе доменных моделей.
        
        Эта функция инициализирует базу данных, создавая все необходимые таблицы
        согласно определенным в models.py доменным моделям.
        """
        try:
            # Создаем все таблицы
            Base.metadata.create_all(bind=self.engine)
            print(f"[OK] Таблицы успешно созданы в MySQL базе данных")
            
            # Проверяем созданные таблицы
            self._verify_tables()
            
        except Exception as e:
            print(f"[ERROR] Ошибка при создании таблиц: {e}")
            raise
    
    def _verify_tables(self) -> None:
        """Проверка успешного создания таблиц."""
        with self.get_session() as session:
            # Получаем список таблиц из MySQL
            result = session.execute(
                text("SHOW TABLES")
            )
            tables = [row[0] for row in result.fetchall()]
            
            expected_tables = ['developers', 'genres', 'platforms', 'games', 'game_genres', 'game_platforms', 'orders', 'order_items']
            created_tables = [table for table in expected_tables if table in tables]
            
            print(f"📊 Созданные таблицы: {', '.join(created_tables)}")
            
            if len(created_tables) != len(expected_tables):
                missing_tables = set(expected_tables) - set(created_tables)
                print(f"⚠️  Отсутствующие таблицы: {', '.join(missing_tables)}")
    
    def get_session(self) -> Session:
        """
        Создание новой сессии базы данных.
        
        Returns:
            Session: Новая сессия SQLAlchemy
            
        Usage:
            with db.get_session() as session:
                # работа с сессией
                pass
        """
        return self.session_factory()
    
    @contextmanager
    def session_scope(self) -> Generator[Session, None, None]:
        """
        Контекстный менеджер для работы с сессией базы данных.
        
        Автоматически управляет транзакциями и закрытием сессии.
        
        Yields:
            Session: Сессия базы данных
            
        Usage:
            with db.session_scope() as session:
                # работа с базой данных
                user = User(name="test")
                session.add(user)
                # commit происходит автоматически
        """
        session = self.get_session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def get_db_dependency(self) -> Generator[Session, None, None]:
        """
        Dependency для FastAPI endpoints.
        
        Yields:
            Session: Сессия базы данных
            
        Usage:
            @app.get("/games/")
            def get_games(db: Session = Depends(database.get_db_dependency)):
                return db.query(Game).all()
        """
        session = self.get_session()
        try:
            yield session
        finally:
            session.close()
    
    def drop_all_tables(self) -> None:
        """
        Удаление всех таблиц из базы данных.
        
        ⚠️ ВНИМАНИЕ: Эта операция удаляет ВСЕ данные!
        Используйте только для тестирования или полной переинициализации.
        """
        try:
            Base.metadata.drop_all(bind=self.engine)
            print(f"🗑️  Все таблицы удалены из MySQL базы данных")
        except Exception as e:
            print(f"❌ Ошибка при удалении таблиц: {e}")
            raise
    
    def reset_database(self) -> None:
        """
        Полная переинициализация базы данных.
        
        Удаляет все таблицы и создает их заново.
        ⚠️ ВНИМАНИЕ: Все данные будут потеряны!
        """
        print("🔄 Переинициализация базы данных...")
        self.drop_all_tables()
        self.create_tables()
        print("✅ База данных переинициализирована")
    
    def get_database_info(self) -> dict:
        """
        Получение информации о MySQL базе данных.
        
        Returns:
            dict: Информация о базе данных
        """
        info = {
            "database_url": str(self.engine.url).replace(self.engine.url.password, "***") if self.engine.url.password else str(self.engine.url),
            "engine_url": str(self.engine.url).replace(self.engine.url.password, "***") if self.engine.url.password else str(self.engine.url),
        }
        
        try:
            with self.get_session() as session:
                # Получаем список таблиц из MySQL
                result = session.execute(text("SHOW TABLES"))
                tables = [row[0] for row in result.fetchall()]
                info["tables"] = tables
                info["tables_count"] = len(tables)
                
                # Получаем количество записей в основных таблицах
                table_counts = {}
                for table in ['developers', 'genres', 'platforms', 'games', 'orders', 'order_items']:
                    if table in tables:
                        count_result = session.execute(text(f"SELECT COUNT(*) FROM {table}"))
                        table_counts[table] = count_result.scalar()
                info["table_counts"] = table_counts
                
                # Получаем информацию о версии MySQL
                version_result = session.execute(text("SELECT VERSION()"))
                info["mysql_version"] = version_result.scalar()
                
        except Exception as e:
            info["error"] = str(e)
        
        return info
    
    def optimize_database(self) -> None:
        """
        Оптимизация MySQL базы данных.
        
        Выполняет оптимизацию таблиц для улучшения производительности.
        """
        try:
            with self.get_session() as session:
                # Получаем список таблиц
                result = session.execute(text("SHOW TABLES"))
                tables = [row[0] for row in result.fetchall()]
                
                # Оптимизируем каждую таблицу
                for table in tables:
                    session.execute(text(f"OPTIMIZE TABLE {table}"))
                    
            print("🧹 MySQL база данных оптимизирована")
        except Exception as e:
            print(f"❌ Ошибка при оптимизации базы данных: {e}")
            raise
    
    def close(self) -> None:
        """Закрытие подключения к базе данных."""
        if self._engine:
            self._engine.dispose()
            print("🔒 Подключение к базе данных закрыто")


# Глобальный экземпляр базы данных
# Настройка через переменные окружения (обязательно!)
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError(
        "DATABASE_URL environment variable is required!\n"
        "Example: mysql+pymysql://username:password@host:port/database\n"
        "Set it using: $env:DATABASE_URL='mysql+pymysql://app_user:password@127.0.0.1:3306/atomic_store'"
    )

SQL_ECHO = os.getenv("SQL_ECHO", "false").lower() == "true"

# Создаем единственный экземпляр базы данных для всего приложения
database = MySQLDatabase(database_url=DATABASE_URL, echo=SQL_ECHO)


# Удобные функции для быстрого доступа
def get_db_session() -> Session:
    """Быстрый доступ к новой сессии базы данных."""
    return database.get_session()


def get_db() -> Generator[Session, None, None]:
    """Dependency для FastAPI endpoints."""
    yield from database.get_db_dependency()


def init_database() -> None:
    """Инициализация базы данных (создание таблиц)."""
    database.create_tables()


def reset_database() -> None:
    """Полная переинициализация базы данных."""
    database.reset_database()


def get_database_info() -> dict:
    """Получение информации о базе данных."""
    return database.get_database_info()


# Алиас для обратной совместимости
create_tables = init_database


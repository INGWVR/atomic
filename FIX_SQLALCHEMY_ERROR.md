# Исправление ошибки SQLAlchemy 'InstrumentedAttribute' object

## Проблема

```
"error": "INTERNAL_SERVER_ERROR",
"message": "Ошибка получения рекомендаций: Neither 'InstrumentedAttribute' object nor 'Comparator' object associated with Game.developer has an attribute '_is_core'"
```

## Причина

В SQLAlchemy запросах используется неправильный синтаксис для загрузки связанных объектов. Вместо `Game.developer` нужно использовать `joinedload(Game.developer)`.

## Решение

Исправил все SQLAlchemy запросы в `shared_services/catalog_service.py`, добавив правильные импорты и используя `joinedload`.

## Исправления

### 1. Добавлен импорт `joinedload`

```python
# Было:
from sqlalchemy.orm import Session

# Стало:
from sqlalchemy.orm import Session, joinedload
```

### 2. Исправлены запросы в методе `get_game_by_id`

```python
# Было:
game = db.query(Game).options(
    Game.developer,
    Game.genres,
    Game.platforms
).filter(
    Game.id == game_id,
    Game.is_active == True
).first()

# Стало:
game = db.query(Game).options(
    joinedload(Game.developer),
    joinedload(Game.genres),
    joinedload(Game.platforms)
).filter(
    Game.id == game_id,
    Game.is_active == True
).first()
```

### 3. Исправлены запросы в методе `get_games`

```python
# Было:
games = db.query(Game).options(
    Game.developer,
    Game.genres,
    Game.platforms
).filter(
    Game.is_active == True
).all()

# Стало:
games = db.query(Game).options(
    joinedload(Game.developer),
    joinedload(Game.genres),
    joinedload(Game.platforms)
).filter(
    Game.is_active == True
).all()
```

## Пошаговая инструкция

### 1. Загрузите исправленный файл через SFTP

- `shared_services/catalog_service.py`

### 2. Проверьте права доступа

```bash
chmod 644 shared_services/catalog_service.py
```

### 3. Проверьте синтаксис Python

```bash
python3 -m py_compile shared_services/catalog_service.py
```

### 4. Тестирование API

#### Проверьте эндпоинты:

- `https://ingwvrvs.beget.tech/api/v1/games/featured?limit=4`
- `https://ingwvrvs.beget.tech/api/v1/games?page=1&page_size=12`
- `https://ingwvrvs.beget.tech/api/v1/recommendations/top-featured`

#### Ожидаемый результат:

```json
{
  "games": [
    {
      "id": "game-1",
      "title": "Название игры",
      "price": 999.99,
      "is_featured": true,
      "developer": {
        "id": "dev-1",
        "name": "Разработчик"
      },
      "genres": [
        {
          "id": "genre-1",
          "name": "Жанр"
        }
      ],
      "platforms": [
        {
          "id": "platform-1",
          "name": "Платформа"
        }
      ]
    }
  ]
}
```

## Альтернативное решение

Если проблемы продолжаются, можно использовать более простые запросы без `joinedload`:

### Создайте `shared_services/simple_catalog_service.py`:

```python
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from database import get_db_session
from database.models import Game, Developer, Genre, Platform

class SimpleCatalogService:
    def __init__(self):
        pass

    def _get_db_session(self) -> Session:
        return get_db_session()

    def get_games(self) -> List[Dict[str, Any]]:
        db = self._get_db_session()
        try:
            games = db.query(Game).filter(Game.is_active == True).all()

            result = []
            for game in games:
                # Загружаем связанные объекты отдельно
                developer = db.query(Developer).filter(Developer.id == game.developer_id).first()
                genres = db.query(Genre).join(Game.genres).filter(Game.id == game.id).all()
                platforms = db.query(Platform).join(Game.platforms).filter(Game.id == game.id).all()

                result.append({
                    "id": game.id,
                    "title": game.title,
                    "description": game.description,
                    "price": float(game.price),
                    "is_featured": game.is_featured,
                    "developer": {
                        "id": developer.id,
                        "name": developer.name
                    } if developer else None,
                    "genres": [
                        {
                            "id": genre.id,
                            "name": genre.name
                        }
                        for genre in genres
                    ],
                    "platforms": [
                        {
                            "id": platform.id,
                            "name": platform.name
                        }
                        for platform in platforms
                    ]
                })

            return result
        finally:
            db.close()

    def get_game_by_id(self, game_id: str) -> Optional[Dict[str, Any]]:
        db = self._get_db_session()
        try:
            game = db.query(Game).filter(
                Game.id == game_id,
                Game.is_active == True
            ).first()

            if not game:
                return None

            # Загружаем связанные объекты отдельно
            developer = db.query(Developer).filter(Developer.id == game.developer_id).first()
            genres = db.query(Genre).join(Game.genres).filter(Game.id == game.id).all()
            platforms = db.query(Platform).join(Game.platforms).filter(Game.id == game.id).all()

            return {
                "id": game.id,
                "title": game.title,
                "description": game.description,
                "price": float(game.price),
                "is_featured": game.is_featured,
                "developer": {
                    "id": developer.id,
                    "name": developer.name
                } if developer else None,
                "genres": [
                    {
                        "id": genre.id,
                        "name": genre.name
                    }
                    for genre in genres
                ],
                "platforms": [
                    {
                        "id": platform.id,
                        "name": platform.name
                    }
                    for platform in platforms
                ]
            }
        finally:
            db.close()
```

## Отладка

### Если ошибки продолжаются:

#### 1. Проверьте модели базы данных

```bash
python3 -c "from database.models import Game; print('Game model OK')"
python3 -c "from database.models import Developer; print('Developer model OK')"
```

#### 2. Проверьте связи в моделях

Убедитесь, что в `database/models.py` правильно определены связи:

```python
class Game(Base):
    # ...
    developer_id = Column(String, ForeignKey('developers.id'))
    developer = relationship("Developer", back_populates="games")
    genres = relationship("Genre", secondary=game_genres, back_populates="games")
    platforms = relationship("Platform", secondary=game_platforms, back_populates="games")
```

#### 3. Проверьте базу данных

```bash
python3 -c "from database import get_db_session; from database.models import Game; db = get_db_session(); print(f'Games count: {db.query(Game).count()}'); db.close()"
```

## Результат

После исправления:

- ✅ SQLAlchemy запросы будут работать корректно
- ✅ API эндпоинты будут возвращать данные
- ✅ Связанные объекты будут загружаться правильно

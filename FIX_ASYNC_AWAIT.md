# Исправление ошибок async/await в Flask приложении

## Проблема

```
"error": "INTERNAL_SERVER_ERROR",
"message": "Ошибка получения рекомендаций: 'coroutine' object is not iterable"
"message": "Ошибка получения рекомендуемых игр: 'coroutine' object is not iterable"
"message": "Ошибка получения игр: object of type 'coroutine' has no len()"
```

## Причина

Методы в `shared_services` были объявлены как `async`, но Flask приложение использует их синхронно. Это приводит к тому, что вместо данных возвращаются корутины.

## Решение

Убрал `async` из всех методов в `shared_services` и заменил `await` на обычные вызовы.

## Исправленные файлы

### 1. `shared_services/catalog_service.py`

```python
# Было:
async def get_game_by_id(self, game_id: str) -> Optional[Dict[str, Any]]:
async def get_games(self) -> List[Dict[str, Any]]:
async def update_game_description(self, game_id: str, description: str) -> bool:

# Стало:
def get_game_by_id(self, game_id: str) -> Optional[Dict[str, Any]]:
def get_games(self) -> List[Dict[str, Any]]:
def update_game_description(self, game_id: str, description: str) -> bool:
```

### 2. `shared_services/prompts_service.py`

```python
# Было:
async def get_prompt_by_id(self, prompt_id: str) -> Optional[str]:
async def get_prompt_template(self, prompt_id: str) -> str:

# Стало:
def get_prompt_by_id(self, prompt_id: str) -> Optional[str]:
def get_prompt_template(self, prompt_id: str) -> str:
```

### 3. `shared_services/cart_service.py`

```python
# Было:
async def calculate_cart(self, request: CartCalculateRequestSchema) -> CartCalculateResponseSchema:
    game_data = await self.catalog_service.get_game_by_id(game_id)

# Стало:
def calculate_cart(self, request: CartCalculateRequestSchema) -> CartCalculateResponseSchema:
    game_data = self.catalog_service.get_game_by_id(game_id)
```

## Пошаговая инструкция

### 1. Загрузите исправленные файлы через SFTP

- `shared_services/catalog_service.py`
- `shared_services/prompts_service.py`
- `shared_services/cart_service.py`

### 2. Проверьте права доступа

```bash
chmod -R 644 shared_services/
```

### 3. Тестирование API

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
      "is_featured": true
    }
  ],
  "total_count": 10,
  "page": 1,
  "page_size": 12
}
```

### 4. Проверьте работу сайта

- Главная страница должна загружаться без ошибок
- Каталог должен показывать игры
- Рекомендации должны работать
- Поиск должен функционировать

## Отладка

### Если ошибки продолжаются:

#### 1. Проверьте логи

```bash
ssh ingwvrvs_atomic@ingwvrvs.beget.tech
cd /home/i/ingwvrvs/ingwvrvs.beget.tech/public_html
tail -f logs/error.log
```

#### 2. Проверьте синтаксис Python

```bash
python3 -m py_compile shared_services/catalog_service.py
python3 -m py_compile shared_services/prompts_service.py
python3 -m py_compile shared_services/cart_service.py
```

#### 3. Проверьте импорты

```bash
python3 -c "from shared_services import CatalogService; print('OK')"
python3 -c "from shared_services import PromptsService; print('OK')"
python3 -c "from shared_services import CartService; print('OK')"
```

## Альтернативное решение

Если проблемы продолжаются, можно создать синхронные версии сервисов:

### Создайте `shared_services/sync_catalog_service.py`:

```python
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from database import get_db_session
from database.models import Game, Developer, Genre, Platform

class SyncCatalogService:
    def __init__(self):
        pass

    def _get_db_session(self) -> Session:
        return get_db_session()

    def get_games(self) -> List[Dict[str, Any]]:
        db = self._get_db_session()
        try:
            games = db.query(Game).options(
                Game.developer,
                Game.genres,
                Game.platforms
            ).filter(Game.is_active == True).all()

            result = []
            for game in games:
                result.append({
                    "id": game.id,
                    "title": game.title,
                    "description": game.description,
                    "price": float(game.price),
                    "is_featured": game.is_featured,
                    "developer": {
                        "id": game.developer.id,
                        "name": game.developer.name
                    },
                    "genres": [{"id": g.id, "name": g.name} for g in game.genres],
                    "platforms": [{"id": p.id, "name": p.name} for p in game.platforms]
                })

            return result
        finally:
            db.close()

    def get_game_by_id(self, game_id: str) -> Optional[Dict[str, Any]]:
        db = self._get_db_session()
        try:
            game = db.query(Game).options(
                Game.developer,
                Game.genres,
                Game.platforms
            ).filter(
                Game.id == game_id,
                Game.is_active == True
            ).first()

            if not game:
                return None

            return {
                "id": game.id,
                "title": game.title,
                "description": game.description,
                "price": float(game.price),
                "is_featured": game.is_featured,
                "developer": {
                    "id": game.developer.id,
                    "name": game.developer.name
                },
                "genres": [{"id": g.id, "name": g.name} for g in game.genres],
                "platforms": [{"id": p.id, "name": p.name} for p in game.platforms]
            }
        finally:
            db.close()
```

## Результат

После исправления всех async/await проблем:

- ✅ API эндпоинты будут возвращать данные вместо ошибок
- ✅ Сайт будет работать корректно
- ✅ Все функции будут доступны

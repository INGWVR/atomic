# Исправление обновления жанров и платформ в админке

## 🐛 Проблема

При редактировании игры в админ-панели изменения жанров и платформ не сохранялись:

- Удаление жанра/платформы не работало - старые значения оставались
- Добавление новых жанров/платформ не работало корректно
- Фронтенд отправлял правильные данные, но сервер возвращал старые значения

### Пример

**Request (что отправлял фронтенд):**

```json
{
  "genre_ids": ["id1", "id2"] // ← 2 жанра (удалили третий)
}
```

**Response (что возвращал сервер):**

```json
{
  "genres": [
    { "id": "id1", "name": "Action" },
    { "id": "id2", "name": "RPG" },
    { "id": "id3", "name": "Adventure" } // ← Этот НЕ ДОЛЖЕН быть здесь!
  ]
}
```

## 🔍 Причина

Проблема была в методе `update_game()` в файле `services/catalog/service.py`.

При обновлении many-to-many связей код делал:

```python
if field == "genre_ids":
    if value is not None:
        genres = self.db_session.query(Genre).filter(
            Genre.id.in_(value)
        ).all()
        game.genres = genres  # ← SQLAlchemy НЕ удаляет старые связи автоматически!
```

SQLAlchemy **не удаляет старые записи** из промежуточной таблицы `game_genres` при простом присваивании `game.genres = genres`.

## ✅ Решение

Добавлен вызов метода `.clear()` для **явной очистки** старых связей перед установкой новых:

```python
if field == "genre_ids":
    if value is not None:
        genres = self.db_session.query(Genre).filter(
            Genre.id.in_(value)
        ).all()
        # Явно очищаем старые жанры перед установкой новых
        game.genres.clear()  # ← Это удаляет все старые записи из game_genres
        game.genres = genres

elif field == "platform_ids":
    if value is not None:
        platforms = self.db_session.query(Platform).filter(
            Platform.id.in_(value)
        ).all()
        # Явно очищаем старые платформы перед установкой новых
        game.platforms.clear()  # ← Это удаляет все старые записи из game_platforms
        game.platforms = platforms
```

### Что делает `.clear()`

- Удаляет **все записи** из промежуточной таблицы (`game_genres`, `game_platforms`)
- После этого `game.genres = genres` создает **новые записи** с правильными ID

## 📝 Изменённые файлы

- ✅ `services/catalog/service.py` - добавлен `.clear()` в метод `update_game()`
- ✅ `shared_services/catalog_service.py` - добавлена обработка `genre_ids` и `platform_ids` с `.clear()` в метод `update_game()`
- ✅ `app.py` - исправлены эндпоинты `/api/v1/genres` и `/api/v1/platforms` для возврата данных из БД с правильными GUID вместо статических списков со slug

## 🧪 Как проверить

1. **Перезапустите сервис каталога:**

   ```bash
   python run_catalog_service.py
   ```

2. **Откройте админ-панель:**

   ```
   http://localhost:5000/admin/admin.html
   ```

3. **Отредактируйте игру:**

   - Нажмите "Редактировать" на любой игре
   - Удалите один жанр (крестик ×)
   - Нажмите "Обновить"

4. **Проверьте в Network (F12):**

   - Откройте вкладку Network
   - Найдите запрос `PUT /api/v1/games/{id}`
   - В **Response** должно быть только **2 жанра** (без удалённого)

5. **Проверьте в консоли:**

   ```
   [Admin] Данные для отправки: {
     genre_ids: Array(2)  ← 2 жанра
   }
   ```

6. **Обновите страницу и откройте игру снова:**
   - Жанры должны быть такими же (2 жанра)
   - Удалённый жанр не должен вернуться

## 🎯 Результат

Теперь:

- ✅ Удаление жанров/платформ работает корректно
- ✅ Добавление жанров/платформ работает корректно
- ✅ Изменения сохраняются в БД
- ✅ При повторном открытии игры отображаются актуальные данные

## 🔧 Технические детали

### Many-to-Many в SQLAlchemy

**Промежуточная таблица `game_genres`:**

```sql
CREATE TABLE game_genres (
    game_id TEXT,
    genre_id TEXT,
    PRIMARY KEY (game_id, genre_id)
);
```

**Relationship в модели `Game`:**

```python
genres = relationship(
    "Genre",
    secondary=game_genres,  # ← Использует промежуточную таблицу
    back_populates="games",
    lazy="selectin"
)
```

### Почему нужен `.clear()`

При присваивании `game.genres = [genre1, genre2]` SQLAlchemy:

- ❌ **НЕ удаляет** старые записи из `game_genres`
- ✅ **Добавляет** новые записи в `game_genres`

Результат: в таблице остаются и старые, и новые записи → игра связана с 3+ жанрами вместо 2.

При вызове `game.genres.clear()` SQLAlchemy:

- ✅ **Удаляет ВСЕ** записи для `game_id` из `game_genres`
- Затем `game.genres = [genre1, genre2]` создаёт **только новые** записи

## 📚 Дополнительная информация

- [SQLAlchemy Relationship Docs](https://docs.sqlalchemy.org/en/20/orm/basic_relationships.html#many-to-many)
- [Collection Management](https://docs.sqlalchemy.org/en/20/orm/collections.html)

---

**Дата исправления:** 2025-10-30
**Статус:** ✅ Исправлено

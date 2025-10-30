# Исправление: Slug вместо GUID при добавлении жанров/платформ

## 🐛 Проблема

При добавлении нового жанра или платформы в админ-панели отправлялся **slug** вместо **GUID**:

**Отправлялось:**

```json
{
  "genre_ids": [
    "5b67e76a-dadb-4d7f-9461-6aca1daf32ef", // ← GUID (правильно)
    "80bf28f6-2575-4e5a-88d8-264881e586b3", // ← GUID (правильно)
    "adventure" // ← SLUG (неправильно!)
  ]
}
```

**Должно быть:**

```json
{
  "genre_ids": [
    "5b67e76a-dadb-4d7f-9461-6aca1daf32ef",
    "80bf28f6-2575-4e5a-88d8-264881e586b3",
    "f2aceb86-bd8b-42e1-a052-e636504a545e" // ← GUID
  ]
}
```

### Симптомы

- При редактировании игры и добавлении нового жанра/платформы в Request отправлялся slug (`"adventure"`) вместо GUID
- Бэкенд возвращал ошибку или не мог найти жанр/платформу
- Старые жанры/платформы (уже в игре) отправлялись с правильными GUID

## 🔍 Причина

Проблема была в эндпоинтах `/api/v1/genres` и `/api/v1/platforms` в файле `app.py`.

Эти эндпоинты возвращали **статические списки** с **slug вместо GUID**:

```python
@app.route('/api/v1/genres', methods=['GET'])
def get_genres():
    # ❌ НЕПРАВИЛЬНО: Статический список со slug вместо GUID
    genres = [
        {"id": "action", "name": "Экшен", "slug": "action"},       # ← id = slug!
        {"id": "rpg", "name": "RPG", "slug": "rpg"},
        {"id": "adventure", "name": "Приключения", "slug": "adventure"}
    ]
    return jsonify(genres)
```

### Почему это не было замечено раньше?

Потому что **два разных эндпоинта возвращали разные данные**:

1. **`GET /api/v1/games/{id}`** - возвращал игру с жанрами/платформами с **правильными GUID**

   ```json
   {
     "genres": [
       {
         "id": "5b67e76a-dadb-4d7f-9461-6aca1daf32ef",
         "name": "Action",
         "slug": "action"
       }
     ]
   }
   ```

2. **`GET /api/v1/genres`** - возвращал список жанров со **slug вместо GUID**
   ```json
   [{ "id": "action", "name": "Экшен", "slug": "action" }]
   ```

При редактировании игры:

- Существующие жанры загружались с GUID (из `/api/v1/games/{id}`)
- Новые жанры выбирались из списка со slug (из `/api/v1/genres`)
- В результате в одном массиве оказывались GUID и slug

## ✅ Решение

Изменены эндпоинты `/api/v1/genres` и `/api/v1/platforms` для **получения данных из базы**:

### Исправленный эндпоинт для жанров

```python
@app.route('/api/v1/genres', methods=['GET'])
def get_genres():
    """Получить список всех жанров."""
    try:
        # ✅ ПРАВИЛЬНО: Получаем жанры из базы данных
        db = get_db_session()
        try:
            from database.models import Genre
            genres_db = db.query(Genre).filter(
                Genre.is_active == True
            ).order_by(Genre.sort_order, Genre.name).all()

            genres = [
                {
                    "id": genre.id,          # ← Теперь это GUID!
                    "name": genre.name,
                    "slug": genre.slug,
                    "description": genre.description,
                    "is_active": genre.is_active,
                    "sort_order": genre.sort_order
                }
                for genre in genres_db
            ]

            return jsonify(genres)
        finally:
            db.close()

    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения жанров: {str(e)}"
        }), 500
```

### Исправленный эндпоинт для платформ

```python
@app.route('/api/v1/platforms', methods=['GET'])
def get_platforms():
    """Получить список всех платформ."""
    try:
        # ✅ ПРАВИЛЬНО: Получаем платформы из базы данных
        db = get_db_session()
        try:
            from database.models import Platform
            platforms_db = db.query(Platform).filter(
                Platform.is_active == True
            ).order_by(Platform.name).all()

            platforms = [
                {
                    "id": platform.id,    # ← Теперь это GUID!
                    "name": platform.name,
                    "slug": platform.slug
                }
                for platform in platforms_db
            ]

            return jsonify(platforms)
        finally:
            db.close()

    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения платформ: {str(e)}"
        }), 500
```

## 📝 Изменённые файлы

- ✅ `app.py` - эндпоинт `/api/v1/genres` - заменён статический список на запрос к БД
- ✅ `app.py` - эндпоинт `/api/v1/platforms` - заменён статический список на запрос к БД

## 🧪 Как проверить

1. **Перезапустите приложение:**

   ```bash
   python app.py
   ```

2. **Откройте Network tab (F12 → Network)**

3. **Откройте админку и обновите страницу**

4. **Найдите запрос `GET /api/v1/genres`**

5. **Проверьте Response:**

   ```json
   [
     {
       "id": "5b67e76a-dadb-4d7f-9461-6aca1daf32ef", // ← GUID, не slug!
       "name": "Action",
       "slug": "action"
     }
   ]
   ```

6. **Отредактируйте игру:**

   - Нажмите "Редактировать"
   - Добавьте новый жанр
   - Нажмите "Обновить"

7. **Проверьте Request Payload:**

   ```json
   {
     "genre_ids": [
       "5b67e76a-dadb-4d7f-9461-6aca1daf32ef", // ← Все GUID!
       "80bf28f6-2575-4e5a-88d8-264881e586b3",
       "f2aceb86-bd8b-42e1-a052-e636504a545e"
     ]
   }
   ```

8. **Проверьте Response:**
   - Статус 200
   - В `genres` должны быть все 3 жанра с правильными GUID

## 🎯 Результат

Теперь:

- ✅ Эндпоинты `/api/v1/genres` и `/api/v1/platforms` возвращают данные из БД с правильными GUID
- ✅ При добавлении новых жанров/платформ отправляются GUID, а не slug
- ✅ Все ID в системе консистентны (везде GUID)
- ✅ Бэкенд корректно обрабатывает обновления

## 📚 Связанные исправления

- [FIX_ADMIN_GENRE_PLATFORM_UPDATE.md](FIX_ADMIN_GENRE_PLATFORM_UPDATE.md) - исправление обновления жанров/платформ (`.clear()`)
- [FIX_ADMIN_GENRE_PLATFORM_PREFILL.md](FIX_ADMIN_GENRE_PLATFORM_PREFILL.md) - исправление предзаполнения полей

---

**Дата исправления:** 2025-10-30  
**Статус:** ✅ Исправлено

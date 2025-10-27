# Исправление ошибки импорта joinedload

## Проблема

```
"error": "INTERNAL_SERVER_ERROR",
"message": "Ошибка генерации рекомендаций: name 'joinedload' is not defined"
```

## Причина

Отсутствует импорт `joinedload` из `sqlalchemy.orm` в файле `shared_services/recommender_service.py`.

## Решение

Добавлен импорт `joinedload`:

```python
# Было:
from sqlalchemy.orm import Session

# Стало:
from sqlalchemy.orm import Session, joinedload
```

## Пошаговая инструкция

### 1. Загрузите исправленный файл через SFTP:

- `shared_services/recommender_service.py` (добавлен импорт joinedload)

### 2. Проверьте права доступа:

```bash
chmod 644 shared_services/recommender_service.py
```

### 3. Проверьте синтаксис Python:

```bash
python3 -m py_compile shared_services/recommender_service.py
```

### 4. Тестирование:

```bash
curl -X POST https://ingwvrvs.beget.tech/api/v1/recommendations/generate \
  -H "Content-Type: application/json" \
  -d '{"query": "шутеры"}'
```

## Ожидаемый результат

После исправления:

- ✅ Ошибка импорта исчезнет
- ✅ Рекомендации будут генерироваться корректно
- ✅ Все SQLAlchemy запросы будут работать правильно

**Простое исправление - добавлен недостающий импорт!**

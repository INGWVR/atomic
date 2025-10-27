# Добавление RecommenderService в shared_services

## Проблема

Пользователь правильно заметил, что `RecommenderService` не был перенесен в папку `shared_services`, хотя все остальные сервисы были успешно мигрированы.

## Решение

Создан полноценный `RecommenderService` в папке `shared_services` и обновлены все соответствующие эндпоинты в Flask приложении.

## Созданные файлы

### 1. `shared_services/recommender_service.py`

Полноценный сервис для работы с AI рекомендациями:

```python
class RecommenderService:
    """
    Общий сервис для работы с AI рекомендациями.

    Предоставляет функции для генерации рекомендаций игр
    без необходимости HTTP запросов между микросервисами.
    """

    def __init__(self):
        """Инициализация сервиса."""
        self.ai_available = AI_AVAILABLE

        # Настройка OpenAI клиента если доступен
        if self.ai_available:
            openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
            if openrouter_api_key:
                self.client = openai.OpenAI(
                    base_url="https://openrouter.ai/api/v1",
                    api_key=openrouter_api_key
                )
            else:
                self.ai_available = False
```

### 2. Обновлен `shared_services/__init__.py`

```python
from .recommender_service import RecommenderService

__all__ = [
    "CatalogService",
    "PromptsService",
    "CartService",
    "RecommenderService",  # Добавлен
    # ... остальные схемы
]
```

## Обновленные методы RecommenderService

### 1. **Генерация рекомендаций**

```python
def generate_ai_recommendations(self, user_query: str, limit: int = 4) -> Dict[str, Any]:
    """
    Генерация рекомендаций с использованием AI.

    Args:
        user_query: Запрос пользователя
        limit: Количество рекомендаций

    Returns:
        Результат генерации рекомендаций
    """
```

### 2. **ТОП рекомендуемые игры**

```python
def get_top_featured_games(self, limit: int = 4) -> Dict[str, Any]:
    """
    Получение ТОП рекомендуемых игр.

    Args:
        limit: Количество игр

    Returns:
        Список ТОП игр
    """
```

### 3. **Генерация отзывов**

```python
def generate_game_reviews(self, game_id: str) -> Dict[str, Any]:
    """
    Генерация отзывов для игры.

    Args:
        game_id: ID игры

    Returns:
        Сгенерированные отзывы
    """
```

### 4. **Генерация описания**

```python
def generate_game_description(self, game_id: str) -> Dict[str, Any]:
    """
    Генерация описания для игры.

    Args:
        game_id: ID игры

    Returns:
        Сгенерированное описание
    """
```

### 5. **Очистка кэша**

```python
def clear_cache(self) -> Dict[str, Any]:
    """
    Очистка кэша (заглушка для совместимости).

    Returns:
        Результат очистки кэша
    """
```

## Обновленные эндпоинты в Flask

### 1. **Генерация рекомендаций**

```python
@app.route('/api/v1/recommendations/generate', methods=['POST'])
def generate_recommendations():
    # Используем RecommenderService для генерации рекомендаций
    result = recommender_service.generate_ai_recommendations(user_query, limit=5)

    return jsonify({
        "recommendations": result.get("recommendations", ""),
        "games": result.get("games", []),
        "timestamp": result.get("timestamp"),
        "ai_powered": result.get("ai_powered", False),
        "fallback": result.get("fallback", False)
    })
```

### 2. **ТОП игры**

```python
@app.route('/api/v1/recommendations/top-featured', methods=['GET'])
def get_top_featured_games():
    # Используем RecommenderService для получения ТОП игр
    result = recommender_service.get_top_featured_games(limit=4)

    return jsonify({
        "games": result.get("games", []),
        "total_count": result.get("total_count", 0),
        "ai_powered": result.get("ai_powered", False),
        "timestamp": result.get("timestamp")
    })
```

### 3. **Генерация отзывов**

```python
@app.route('/api/v1/reviews/generate', methods=['POST', 'GET'])
def generate_reviews():
    # Используем RecommenderService для генерации отзывов
    result = recommender_service.generate_game_reviews(game_id)

    if "error" in result:
        return jsonify(result), 404 if result["error"] == "NOT_FOUND" else 500

    return jsonify(result)
```

### 4. **Генерация описания**

```python
@app.route('/api/v1/recommendations/generate-description/<product_id>', methods=['POST'])
def generate_description_orchestrator(product_id):
    # Используем RecommenderService для генерации описания
    result = recommender_service.generate_game_description(product_id)

    if "error" in result:
        return jsonify(result), 404 if result["error"] == "NOT_FOUND" else 500

    return jsonify(result)
```

### 5. **Очистка кэша**

```python
@app.route('/api/v1/cache/clear', methods=['POST'])
def clear_cache():
    # Используем RecommenderService для очистки кэша
    result = recommender_service.clear_cache()

    return jsonify(result)
```

## Особенности реализации

### 1. **AI интеграция**

- Поддержка OpenAI через OpenRouter
- Fallback к простым рекомендациям при недоступности AI
- Автоматическое определение доступности AI

### 2. **База данных**

- Использует `joinedload` для эффективной загрузки связанных объектов
- Правильное управление сессиями базы данных
- Обработка ошибок и исключений

### 3. **Совместимость**

- Все методы синхронные (без `async/await`)
- Совместимость с Flask приложением
- Сохранение API контрактов

## Пошаговая инструкция

### 1. Загрузите файлы через SFTP:

- `shared_services/recommender_service.py` (новый файл)
- `shared_services/__init__.py` (обновленный)
- `app.py` (обновленный)

### 2. Проверьте права доступа:

```bash
chmod 644 shared_services/recommender_service.py
chmod 644 shared_services/__init__.py
chmod 644 app.py
```

### 3. Тестирование:

#### Проверьте генерацию рекомендаций:

```bash
curl -X POST https://ingwvrvs.beget.tech/api/v1/recommendations/generate \
  -H "Content-Type: application/json" \
  -d '{"query": "шутеры"}'
```

#### Проверьте ТОП игры:

```bash
curl "https://ingwvrvs.beget.tech/api/v1/recommendations/top-featured"
```

#### Проверьте генерацию отзывов:

```bash
curl "https://ingwvrvs.beget.tech/api/v1/reviews/generate?game_id=23c1196d-272b-4fb1-983f-3e5c381ea207"
```

#### Проверьте генерацию описания:

```bash
curl -X POST "https://ingwvrvs.beget.tech/api/v1/recommendations/generate-description/23c1196d-272b-4fb1-983f-3e5c381ea207"
```

#### Проверьте очистку кэша:

```bash
curl -X POST "https://ingwvrvs.beget.tech/api/v1/cache/clear"
```

## Результат

После добавления `RecommenderService`:

- ✅ Все методы из оригинального RECOMMENDER Service перенесены
- ✅ Централизованная логика рекомендаций в `shared_services`
- ✅ Поддержка AI с fallback к простым рекомендациям
- ✅ Совместимость с Flask приложением
- ✅ Правильное управление базой данных
- ✅ Обработка ошибок и исключений
- ✅ Сохранение API контрактов

**Теперь все сервисы полностью мигрированы в `shared_services`!**

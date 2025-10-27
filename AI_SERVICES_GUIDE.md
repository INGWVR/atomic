# Руководство по AI-сервисам Atomic Store

Данное руководство описывает интеграцию AI-сервисов в игровой магазин Atomic.

## 📋 Обзор

В проект интегрированы два микросервиса для работы с искусственным интеллектом:

1. **Prompts Manager Service** (порт 8006) - управление промптами для AI
2. **AI Recommendations Service** (порт 8004) - генерация рекомендаций игр

## 🏗️ Архитектура

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (8080)                          │
└─────────────────────────────────────────────────────────────┘
                              │
                              ↓
┌─────────────────────────────────────────────────────────────┐
│              AI Recommendations Service (8004)               │
│  - Генерация рекомендаций игр                               │
│  - Генерация описаний игр                                   │
└─────────────────────────────────────────────────────────────┘
        │                     │                    │
        ↓                     ↓                    ↓
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Prompts    │    │   Catalog    │    │  OpenRouter  │
│   Manager    │    │   Service    │    │     API      │
│    (8006)    │    │    (8000)    │    │  (External)  │
└──────────────┘    └──────────────┘    └──────────────┘
```

## 🚀 Быстрый старт

### 1. Установка зависимостей

Все необходимые зависимости уже включены в `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 2. Настройка API ключа OpenRouter

Получите API ключ на [OpenRouter.ai](https://openrouter.ai) и установите его:

```powershell
# PowerShell
$env:OPENROUTER_API_KEY="your_api_key_here"

# Или создайте файл .env в корне проекта
echo OPENROUTER_API_KEY=your_api_key_here > .env
```

### 3. Запуск сервисов

#### Вариант 1: Запуск всех сервисов сразу

```powershell
.\start_all_services.ps1
```

#### Вариант 2: Запуск AI-сервисов по отдельности

```powershell
# Prompts Manager
.\start_prompts.ps1

# Recommender Service
.\start_recommender.ps1
```

#### Вариант 3: Через Python скрипты

```powershell
# Prompts Manager
python run_prompts_service.py

# Recommender Service
python run_recommender_service.py
```

## 📚 Микросервисы

### 1. Prompts Manager Service (порт 8006)

**Назначение**: Централизованное управление шаблонами промптов для AI-сервисов.

**Основные функции**:

- Хранение и управление промптами в базе данных
- API для чтения и обновления промптов
- Автоматическая инициализация дефолтных промптов

**Дефолтные промпты**:

- `recommendation_prompt` - для рекомендаций игр
- `description_prompt` - для генерации описаний игр

**API Endpoints**:

- `GET /health` - проверка здоровья
- `GET /api/v1/prompts` - список всех промптов
- `GET /api/v1/prompts/{id}` - получение промпта по ID
- `PUT /api/v1/prompts/{id}` - обновление промпта

**Документация**: http://localhost:8006/docs

### 2. AI Recommendations Service (порт 8004)

**Назначение**: Генерация персонализированных рекомендаций игр с использованием AI.

**Основные функции**:

- Генерация рекомендаций игр на основе запроса пользователя
- Генерация описаний игр с помощью AI
- Интеграция с Catalog Service для получения данных об играх
- Интеграция с Prompts Manager для получения системных промптов

**API Endpoints**:

- `GET /health` - проверка здоровья
- `POST /api/v1/recommendations/generate` - генерация рекомендаций
- `POST /api/v1/recommendations` - альтернативный эндпоинт
- `POST /api/v1/recommendations/generate-description/{product_id}` - генерация описания
- `GET /api/v1/recommendations/top-featured` - ТОП-4 игры для главной страницы (AI-выбор)

**Документация**: http://localhost:8004/docs

## 🔗 Интеграция сервисов

### Схема взаимодействия

1. **Генерация рекомендаций**:

   ```
   Frontend → Recommender Service → Prompts Manager (получение промпта)
                                  → Catalog Service (получение игр)
                                  → OpenRouter API (генерация)
                                  → Frontend (результат)
   ```

2. **Генерация описания игры**:
   ```
   Frontend → Recommender Service → Catalog Service (получение данных игры)
                                  → OpenRouter API (генерация описания)
                                  → Catalog Service (обновление описания)
                                  → Frontend (результат)
   ```

## 💡 Примеры использования

### Python - Генерация рекомендаций

```python
import requests

# Запрос рекомендаций
response = requests.post(
    "http://localhost:8004/api/v1/recommendations/generate",
    json={
        "query": "Посоветуй игры для вечернего отдыха"
    }
)

recommendations = response.json()
print(recommendations["recommendations"])
```

### Python - Генерация описания игры

```python
import requests

# Генерация описания для игры
game_id = "game-123"
response = requests.post(
    f"http://localhost:8004/api/v1/recommendations/generate-description/{game_id}"
)

result = response.json()
print(f"Описание: {result['generated_description']}")
print(f"Успех: {result['success']}")
```

### Python - Получение ТОП-4 игр для главной страницы

```python
import requests

# Получение ТОП-4 AI-рекомендованных игр
response = requests.get(
    "http://localhost:8004/api/v1/recommendations/top-featured"
)

data = response.json()
print(f"AI Powered: {data['ai_powered']}")
print(f"Игр найдено: {data['total_count']}")

for game in data["games"]:
    print(f"- {game['title']} (AI Score: {game['ai_score']})")
    print(f"  Обоснование: {game['ai_reason']}")
```

### JavaScript - Генерация рекомендаций

```javascript
// Запрос рекомендаций
const response = await fetch(
  "http://localhost:8004/api/v1/recommendations/generate",
  {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      query: "Посоветуй игры для вечернего отдыха",
    }),
  }
);

const recommendations = await response.json();
console.log(recommendations.recommendations);
```

### Управление промптами

```python
import requests

# Получить промпт для рекомендаций
prompt = requests.get(
    "http://localhost:8006/api/v1/prompts/recommendation_prompt"
).json()

print(f"Текущий промпт: {prompt['template']}")

# Обновить промпт
updated = requests.put(
    "http://localhost:8006/api/v1/prompts/recommendation_prompt",
    json={
        "template": "Новый текст промпта..."
    }
).json()

print(f"Промпт обновлен: {updated['updated_at']}")
```

## ⚙️ Конфигурация

### Переменные окружения

| Переменная           | Обязательна | Описание                 | Пример           |
| -------------------- | ----------- | ------------------------ | ---------------- |
| `OPENROUTER_API_KEY` | Да          | API ключ OpenRouter      | `sk-or-v1-...`   |
| `SQL_ECHO`           | Нет         | Логирование SQL запросов | `True` / `False` |

### Модели OpenRouter

По умолчанию используется модель `mistralai/mistral-7b-instruct`. Вы можете изменить модель в файле `services/recommender/main.py`:

```python
response = client.chat.completions.create(
    model="mistralai/mistral-7b-instruct",  # Измените здесь
    messages=[...],
    max_tokens=2000,
    temperature=0.7
)
```

Доступные модели:

- `mistralai/mistral-7b-instruct` - быстрая, недорогая
- `anthropic/claude-3.5-sonnet` - высокое качество
- `openai/gpt-4o` - максимальное качество
- И другие на [OpenRouter.ai](https://openrouter.ai/models)

## 🔍 Мониторинг и отладка

### Проверка здоровья сервисов

```bash
# Prompts Manager
curl http://localhost:8006/health

# Recommender Service
curl http://localhost:8004/health
```

### Просмотр документации API

- Prompts Manager: http://localhost:8006/docs
- Recommender Service: http://localhost:8004/docs

### Логирование

Все сервисы выводят логи в консоль:

- ✅ Успешные операции
- ℹ️ Информационные сообщения
- ⚠️ Предупреждения
- ❌ Ошибки

## 🐛 Устранение проблем

### Prompts Manager не запускается

1. Проверьте, что база данных инициализирована:

   ```bash
   python populate_database.py
   ```

2. Проверьте, что порт 8006 свободен

3. Проверьте логи при запуске

### Recommender Service не запускается

1. Проверьте наличие OPENROUTER_API_KEY:

   ```powershell
   echo $env:OPENROUTER_API_KEY
   ```

2. Проверьте, что Catalog Service запущен на порту 8000

3. Проверьте, что Prompts Manager запущен на порту 8006 (опционально)

### Медленная генерация рекомендаций

1. Используйте более быструю модель (например, mistral-7b вместо gpt-4o)
2. Уменьшите `max_tokens` в настройках
3. Оптимизируйте промпт в Prompts Manager

### Ошибки OpenRouter API

1. Проверьте баланс на счету OpenRouter
2. Проверьте правильность API ключа
3. Проверьте наличие интернет-соединения
4. Проверьте лимиты запросов для выбранной модели

## 📊 База данных

### Таблица prompts

```sql
CREATE TABLE prompts (
    id VARCHAR(100) PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    template TEXT NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);
```

### Просмотр промптов в БД

```python
from database.database import get_db_session
from database.models import Prompt

db = get_db_session()
prompts = db.query(Prompt).all()
for prompt in prompts:
    print(f"{prompt.id}: {prompt.name}")
db.close()
```

## 🔐 Безопасность

### Рекомендации для продакшена

1. **API ключи**: Никогда не коммитьте API ключи в репозиторий
2. **CORS**: Ограничьте CORS конкретными доменами
3. **Аутентификация**: Добавьте JWT аутентификацию для AI-сервисов
4. **Rate Limiting**: Добавьте ограничение частоты запросов
5. **HTTPS**: Используйте HTTPS для всех запросов
6. **Валидация**: Валидируйте все входные данные

## 📈 Оптимизация производительности

### Кэширование

Рассмотрите добавление кэширования для:

- Результатов рекомендаций
- Промптов из Prompts Manager
- Данных из Catalog Service

### Асинхронность

Все сервисы используют асинхронные операции для максимальной производительности.

### Батчинг

Для генерации описаний нескольких игр можно добавить batch endpoint:

```python
@app.post("/api/v1/recommendations/generate-descriptions")
async def generate_descriptions_batch(game_ids: List[str]):
    # Генерация описаний для нескольких игр
    pass
```

## 📝 Дальнейшее развитие

### Возможные улучшения

1. **Персонализация**: Учет истории покупок пользователя
2. **A/B тестирование**: Тестирование разных промптов
3. **Аналитика**: Сбор метрик по качеству рекомендаций
4. **Feedback Loop**: Учет обратной связи пользователей
5. **Мультиязычность**: Поддержка нескольких языков
6. **Кэширование**: Redis для кэширования результатов

### Дополнительные AI-функции

1. **Поиск по естественному языку**
2. **Автоматическая категоризация игр**
3. **Анализ отзывов игроков**
4. **Генерация маркетинговых текстов**

## 🤝 Поддержка

При возникновении проблем:

1. Проверьте логи сервисов
2. Проверьте документацию API (/docs)
3. Проверьте health endpoints
4. Проверьте файлы README в папках сервисов

## 📄 Лицензия

Часть проекта Atomic Store.

---

**Последнее обновление**: 26 октября 2025

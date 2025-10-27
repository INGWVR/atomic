# Prompts Manager Service

Микросервис для управления промптами AI-сервисов в игровом магазине Atomic.

## 📋 Описание

Сервис предоставляет REST API для централизованного управления шаблонами промптов, используемых различными AI-сервисами системы (рекомендации, генерация описаний и т.д.).

## 🏗️ Архитектура

- **Framework**: FastAPI
- **База данных**: SQLite (через SQLAlchemy)
- **Модель**: `Prompt` из `database/models.py`
- **Порт**: 8006

## 🚀 Запуск сервиса

### Windows PowerShell

```powershell
# Вариант 1: Через PowerShell скрипт
.\start_prompts.ps1

# Вариант 2: Через Python
python run_prompts_service.py
```

### Прямой запуск

```bash
cd services/prompts-manager
python main.py
```

## 📚 API Endpoints

### Health Check

```http
GET /health
```

Проверка работоспособности сервиса.

**Ответ:**

```json
{
  "status": "healthy",
  "service": "prompts-manager",
  "timestamp": "2025-10-26T12:00:00"
}
```

---

### Получить все промпты

```http
GET /api/v1/prompts
```

Возвращает список всех промптов в системе.

**Ответ:**

```json
{
  "prompts": [
    {
      "id": "recommendation_prompt",
      "name": "Промпт для рекомендаций игр",
      "template": "Ты - эксперт по рекомендации компьютерных игр...",
      "created_at": "2025-10-26T10:00:00",
      "updated_at": "2025-10-26T10:00:00"
    },
    {
      "id": "description_prompt",
      "name": "Промпт для генерации описаний игр",
      "template": "Ты - профессиональный копирайтер...",
      "created_at": "2025-10-26T10:00:00",
      "updated_at": "2025-10-26T10:00:00"
    },
    {
      "id": "top_featured_prompt",
      "name": "Промпт для выбора ТОП-игр на главной странице",
      "template": "Ты - AI-эксперт по видеоиграм...",
      "created_at": "2025-10-26T10:00:00",
      "updated_at": "2025-10-26T10:00:00"
    }
  ],
  "total": 3
}
```

---

### Получить промпт по ID

```http
GET /api/v1/prompts/{prompt_id}
```

Возвращает данные конкретного промпта.

**Параметры:**

- `prompt_id` (path) - ID промпта (например, `recommendation_prompt`)

**Успешный ответ (200):**

```json
{
  "id": "recommendation_prompt",
  "name": "Промпт для рекомендаций игр",
  "template": "Ты - эксперт по рекомендации компьютерных игр...",
  "created_at": "2025-10-26T10:00:00",
  "updated_at": "2025-10-26T10:00:00"
}
```

**Ошибка (404):**

```json
{
  "detail": "Промпт с ID 'nonexistent_prompt' не найден"
}
```

---

### Обновить промпт

```http
PUT /api/v1/prompts/{prompt_id}
```

Обновляет текст шаблона промпта.

**Параметры:**

- `prompt_id` (path) - ID промпта для обновления

**Тело запроса:**

```json
{
  "template": "Новый текст шаблона промпта..."
}
```

**Успешный ответ (200):**

```json
{
  "id": "recommendation_prompt",
  "name": "Промпт для рекомендаций игр",
  "template": "Новый текст шаблона промпта...",
  "created_at": "2025-10-26T10:00:00",
  "updated_at": "2025-10-26T12:30:00"
}
```

## 🔧 Автоматическая инициализация

При запуске сервис автоматически проверяет наличие следующих дефолтных промптов и создает их, если они отсутствуют:

1. **`recommendation_prompt`** - Промпт для системы рекомендаций игр
2. **`description_prompt`** - Промпт для генерации описаний игр

## 📊 Модель данных

### Prompt

```python
class Prompt:
    id: str              # Ручной ID (primary key)
    name: str            # Человекочитаемое название
    template: str        # Текст шаблона (Text)
    created_at: datetime # Дата создания
    updated_at: datetime # Дата обновления
```

**Особенности:**

- ID задается вручную (не автогенерируется)
- Уникальное ограничение на поле `name`
- Поле `template` типа `Text` для длинных промптов

## 📖 Документация API

После запуска сервиса доступна интерактивная документация:

- **Swagger UI**: http://localhost:8006/docs
- **ReDoc**: http://localhost:8006/redoc

## 🔗 Интеграция с другими сервисами

Другие сервисы могут получать промпты через HTTP API:

```python
import requests

# Получить промпт для рекомендаций
response = requests.get(
    "http://localhost:8006/api/v1/prompts/recommendation_prompt"
)
prompt_data = response.json()
template = prompt_data["template"]

# Использовать шаблон
filled_prompt = template.format(
    context="История покупок пользователя...",
    user_preferences="Любит RPG и стратегии"
)
```

## 🛠️ Примеры использования

### Python

```python
import requests

BASE_URL = "http://localhost:8006"

# Получить все промпты
prompts = requests.get(f"{BASE_URL}/api/v1/prompts").json()
print(f"Всего промптов: {prompts['total']}")

# Получить конкретный промпт
prompt = requests.get(
    f"{BASE_URL}/api/v1/prompts/recommendation_prompt"
).json()
print(f"Шаблон: {prompt['template']}")

# Обновить промпт
updated = requests.put(
    f"{BASE_URL}/api/v1/prompts/recommendation_prompt",
    json={"template": "Новый текст промпта"}
).json()
print(f"Обновлен: {updated['updated_at']}")
```

### JavaScript

```javascript
const BASE_URL = "http://localhost:8006";

// Получить все промпты
const prompts = await fetch(`${BASE_URL}/api/v1/prompts`).then((res) =>
  res.json()
);
console.log(`Всего промптов: ${prompts.total}`);

// Получить конкретный промпт
const prompt = await fetch(
  `${BASE_URL}/api/v1/prompts/recommendation_prompt`
).then((res) => res.json());
console.log(`Шаблон: ${prompt.template}`);

// Обновить промпт
const updated = await fetch(
  `${BASE_URL}/api/v1/prompts/recommendation_prompt`,
  {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ template: "Новый текст промпта" }),
  }
).then((res) => res.json());
console.log(`Обновлен: ${updated.updated_at}`);
```

## 🔍 Мониторинг

Проверка состояния сервиса:

```bash
curl http://localhost:8006/health
```

## ⚙️ Настройка

Сервис использует те же настройки базы данных, что и другие микросервисы проекта Atomic.

## 📝 Логирование

Сервис логирует:

- ✅ Успешную инициализацию дефолтных промптов
- ℹ️ Информацию о существующих промптах
- ❌ Ошибки при работе с базой данных

## 🐛 Устранение проблем

### Сервис не запускается

1. Проверьте, что установлены все зависимости:

   ```bash
   pip install -r requirements.txt
   ```

2. Проверьте подключение к базе данных

3. Убедитесь, что порт 8006 свободен

### Промпты не создаются

1. Проверьте таблицу в БД:

   ```sql
   SELECT * FROM prompts;
   ```

2. Проверьте логи при запуске сервиса

## 🔐 Безопасность

- В продакшене ограничьте CORS конкретными доменами
- Добавьте аутентификацию для PUT endpoints
- Используйте HTTPS для всех запросов

## 📦 Зависимости

- FastAPI
- SQLAlchemy
- Pydantic
- uvicorn

## 🤝 Интеграция в систему

Сервис является частью микросервисной архитектуры игрового магазина Atomic и взаимодействует с:

- **Database Service** - доступ к общей базе данных
- **Recommender Service** - получение промптов для рекомендаций
- **Catalog Service** - получение промптов для описаний

## 📄 Лицензия

Часть проекта Atomic Store.

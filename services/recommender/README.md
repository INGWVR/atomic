# AI Recommendations Service

Микросервис для генерации персонализированных рекомендаций игр с использованием AI через OpenRouter API.

## 🎯 Назначение

Этот сервис является **Ограниченным Контекстом** для нашего Core Domain - AI-рекомендации. Он интегрируется с микросервисом каталога для получения списка игр и использует продвинутые LLM модели для создания персонализированных рекомендаций.

## 🚀 Быстрый старт

### 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

```powershell
# Windows PowerShell
$env:OPENROUTER_API_KEY="your_api_key_here"

# Или создайте файл .env
echo OPENROUTER_API_KEY=your_api_key_here > .env
```

### 3. Запуск сервиса

```powershell
# Через PowerShell скрипт
.\start_recommender.ps1

# Или через Python
python run_recommender_service.py

# Или напрямую
uvicorn services.recommender.main:app --host 0.0.0.0 --port 8004 --reload
```

## 📡 API Endpoints

### Health Check

```
GET /health
```

### Генерация рекомендаций

```
POST /api/v1/recommendations/generate
```

**Тело запроса:**

```json
{
  "query": "Посоветуй игры для вечернего отдыха",
  "prompt": "Хочу что-то расслабляющее"
}
```

**Ответ:**

```json
{
  "recommendations": "...",
  "timestamp": "2025-10-26T12:00:00",
  "catalog_size": 50,
  "prompt_source": "prompts-manager-service",
  "query": "Посоветуй игры для вечернего отдыха"
}
```

### Генерация описания игры

```
POST /api/v1/recommendations/generate-description/{product_id}
```

**Ответ:**

```json
{
  "product_id": "game-123",
  "generated_description": "Захватывающая RPG игра...",
  "updated_at": "2025-10-26T12:00:00",
  "success": true
}
```

## 🔧 Конфигурация

Переменные окружения:

- `OPENROUTER_API_KEY` - Ключ API для OpenRouter (обязательно)
- `CATALOG_SERVICE_URL` - URL сервиса каталога (по умолчанию: http://localhost:8000)

## 🧠 Системный промпт

Сервис получает промпты из Prompts Manager Service (порт 8006). Если сервис недоступен, используется базовый встроенный промпт.

## 🔗 Интеграция с другими сервисами

### Catalog Service

Сервис делает GET-запросы к `http://localhost:8000/api/v1/games` для получения списка доступных игр.

### Prompts Manager Service

Сервис получает системные промпты из `http://localhost:8006/api/v1/prompts/recommendation_prompt`.

### OpenRouter API

Использует OpenRouter для доступа к различным LLM моделям:

- Mistral 7B Instruct
- Claude 3.5 Sonnet
- GPT-4o
- И другие

## 📊 Мониторинг

- **Health Check**: `/health`
- **API Documentation**: `/docs`
- **Metrics**: Логирование времени обработки и ошибок
- **Error Handling**: Детальные сообщения об ошибках

## 🔒 Безопасность

- Валидация входных данных через Pydantic
- Обработка ошибок API
- Таймауты для внешних запросов
- Логирование для аудита

## 📈 Производительность

- Асинхронная обработка запросов
- Оптимизированные промпты
- Параллельные запросы к внешним сервисам

## 🛠️ Разработка

### Структура проекта

```
services/recommender/
├── main.py              # Основной файл сервиса
└── README.md           # Документация
```

### Добавление новых функций

1. Обновите Pydantic модели
2. Расширьте системный промпт
3. Добавьте новые эндпоинты
4. Обновите тесты

## 🚨 Troubleshooting

### Частые проблемы

1. **Ошибка "OPENROUTER_API_KEY not set"**

   - Убедитесь, что переменная окружения установлена
   - Проверьте правильность ключа API

2. **Сервис каталога недоступен**

   - Запустите catalog service на порту 8000
   - Проверьте URL в переменной CATALOG_SERVICE_URL

3. **Prompts Manager недоступен**

   - Запустите prompts manager на порту 8006
   - Сервис может работать с базовым промптом

4. **Медленные ответы**
   - Проверьте подключение к интернету
   - Рассмотрите использование более быстрой модели
   - Уменьшите max_tokens

## 📝 Логирование

Сервис ведет подробные логи:

- Время обработки запросов
- Ошибки интеграции с внешними сервисами
- Статистика использования моделей
- Производительность рекомендаций

## 📖 Документация API

После запуска сервиса доступна интерактивная документация:

- **Swagger UI**: http://localhost:8004/docs
- **ReDoc**: http://localhost:8004/redoc

## 🤝 Взаимодействие с другими сервисами

```
Recommender Service (8004)
    ↓
    ├─→ Prompts Manager (8006) - получение системных промптов
    ├─→ Catalog Service (8000) - получение списка игр
    └─→ OpenRouter API - генерация рекомендаций
```

## 📄 Лицензия

Часть проекта Atomic Store.

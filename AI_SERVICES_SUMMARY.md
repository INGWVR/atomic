# 🎮 AI-сервисы Atomic Store - Краткий обзор

## ✅ Что было сделано

Успешно перенесены и адаптированы два микросервиса из проекта audio-store:

### 1️⃣ Prompts Manager Service (порт 8006)

- 📁 Расположение: `services/prompts-manager/`
- 🎯 Назначение: Управление промптами для AI-сервисов
- 📝 Файлы: `main.py`, `schemas.py`, `__init__.py`, `README.md`

### 2️⃣ AI Recommendations Service (порт 8004)

- 📁 Расположение: `services/recommender/`
- 🎯 Назначение: Генерация рекомендаций и описаний игр
- 📝 Файлы: `main.py`, `README.md`

## 🚀 Как запустить

### Вариант 1: Все сервисы сразу

```powershell
.\start_all_services.ps1
```

### Вариант 2: По отдельности

```powershell
# Prompts Manager
.\start_prompts.ps1

# Recommender Service (требует OPENROUTER_API_KEY)
.\start_recommender.ps1
```

### Вариант 3: Через Python

```powershell
python run_prompts_service.py
python run_recommender_service.py
```

## ⚙️ Настройка

### Обязательно: API ключ OpenRouter

```powershell
# Установите переменную окружения
$env:OPENROUTER_API_KEY="your_api_key_here"

# Или создайте файл .env
echo OPENROUTER_API_KEY=your_api_key_here > .env
```

Получить ключ: https://openrouter.ai

## 📚 Документация

- **Общее руководство**: [AI_SERVICES_GUIDE.md](AI_SERVICES_GUIDE.md)
- **Prompts Manager**: [services/prompts-manager/README.md](services/prompts-manager/README.md)
- **Recommender Service**: [services/recommender/README.md](services/recommender/README.md)
- **Детали миграции**: [MIGRATION_AI_SERVICES.md](MIGRATION_AI_SERVICES.md)

## 🔗 Доступные URL

После запуска:

| Сервис              | URL                   | Документация               |
| ------------------- | --------------------- | -------------------------- |
| Prompts Manager     | http://localhost:8006 | http://localhost:8006/docs |
| Recommender Service | http://localhost:8004 | http://localhost:8004/docs |
| Catalog Service     | http://localhost:8000 | http://localhost:8000/docs |
| Frontend            | http://localhost:8080 | -                          |

## 🎯 Основные возможности

### Prompts Manager

- ✅ Хранение промптов в базе данных
- ✅ API для чтения и обновления промптов
- ✅ Автоматическая инициализация дефолтных промптов
- ✅ 2 готовых промпта: рекомендации + описания игр

### Recommender Service

- ✅ Генерация персонализированных рекомендаций игр
- ✅ Генерация описаний игр с помощью AI
- ✅ Интеграция с Catalog Service
- ✅ Интеграция с Prompts Manager
- ✅ Поддержка различных AI моделей через OpenRouter

## 💡 Примеры использования

### Получить рекомендации

```bash
curl -X POST http://localhost:8004/api/v1/recommendations/generate \
  -H "Content-Type: application/json" \
  -d '{"query": "Посоветуй игры для вечернего отдыха"}'
```

### Сгенерировать описание игры

```bash
curl -X POST http://localhost:8004/api/v1/recommendations/generate-description/game-id
```

### Получить все промпты

```bash
curl http://localhost:8006/api/v1/prompts
```

### Обновить промпт

```bash
curl -X PUT http://localhost:8006/api/v1/prompts/recommendation_prompt \
  -H "Content-Type: application/json" \
  -d '{"template": "Новый текст промпта..."}'
```

## ✨ Адаптации под игровой магазин

### Изменено в промптах:

- ❌ ~~аудиокниги~~ → ✅ игры
- ❌ ~~автор~~ → ✅ разработчик
- ❌ ~~категория~~ → ✅ жанр
- ❌ ~~литературный стиль~~ → ✅ игровой журналистский стиль

### Изменено в API:

- ❌ ~~`/audiobooks/`~~ → ✅ `/games/`
- ❌ ~~`audiobook_data`~~ → ✅ `game_data`
- ❌ ~~`fetch_audiobooks`~~ → ✅ `fetch_games`

## 🔍 Проверка работоспособности

```powershell
# Проверка Prompts Manager
curl http://localhost:8006/health

# Проверка Recommender Service
curl http://localhost:8004/health

# Получение списка промптов
curl http://localhost:8006/api/v1/prompts
```

Ожидаемые ответы:

- ✅ `{"status": "healthy", ...}`
- ✅ Список промптов с `recommendation_prompt` и `description_prompt`

## 📦 Зависимости

Все необходимые зависимости уже в `requirements.txt`:

- ✅ `fastapi` - веб-фреймворк
- ✅ `uvicorn` - ASGI сервер
- ✅ `openai` - работа с OpenRouter API
- ✅ `httpx` - HTTP клиент
- ✅ `python-dotenv` - переменные окружения
- ✅ `sqlalchemy` - работа с БД
- ✅ `pydantic` - валидация данных

## 🗂️ Структура файлов

```
atomic/
├── services/
│   ├── prompts-manager/      # Управление промптами
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── schemas.py
│   │   └── README.md
│   └── recommender/          # AI рекомендации
│       ├── main.py
│       └── README.md
├── run_prompts_service.py    # Скрипт запуска Prompts Manager
├── run_recommender_service.py # Скрипт запуска Recommender
├── start_prompts.ps1         # PowerShell запуск Prompts Manager
├── start_recommender.ps1     # PowerShell запуск Recommender
├── start_all_services.ps1    # Запуск всех сервисов (обновлен)
├── AI_SERVICES_GUIDE.md      # Полное руководство
├── AI_SERVICES_SUMMARY.md    # Этот файл
└── MIGRATION_AI_SERVICES.md  # Детали миграции
```

## 🐛 Частые проблемы

### 1. "OPENROUTER_API_KEY not set"

```powershell
$env:OPENROUTER_API_KEY="your_key"
```

### 2. "Catalog service недоступен"

```powershell
python run_catalog_service.py
```

### 3. "Prompts Manager недоступен"

```powershell
python run_prompts_service.py
```

Примечание: Recommender может работать без Prompts Manager (использует базовый промпт)

### 4. "Таблица prompts не существует"

```powershell
python populate_database.py
```

## 🎉 Готово к использованию!

Оба микросервиса полностью функциональны и готовы к работе:

✅ Код адаптирован под игровую тематику  
✅ Скрипты запуска созданы  
✅ Документация написана  
✅ Интеграция с существующими сервисами настроена  
✅ Все зависимости присутствуют

## 📞 Что дальше?

1. **Запустите сервисы**: `.\start_all_services.ps1`
2. **Проверьте работу**: откройте http://localhost:8006/docs
3. **Протестируйте API**: используйте примеры выше
4. **Интегрируйте с фронтендом**: добавьте кнопки рекомендаций
5. **Настройте промпты**: через Prompts Manager API

## 📖 Подробнее

Для детального изучения читайте:

- 📘 [AI_SERVICES_GUIDE.md](AI_SERVICES_GUIDE.md) - полное руководство
- 📗 [MIGRATION_AI_SERVICES.md](MIGRATION_AI_SERVICES.md) - детали переноса
- 📙 Отдельные README в папках сервисов

---

**Дата создания**: 26 октября 2025  
**Версия**: 1.0.0  
**Статус**: ✅ Готово к использованию

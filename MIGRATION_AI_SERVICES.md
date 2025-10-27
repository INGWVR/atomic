# Миграция AI-сервисов из audio-store в atomic

Этот документ описывает процесс переноса микросервисов `prompts-manager` и `recommender` из проекта магазина аудиокниг (audio-store) в проект игрового магазина (atomic).

## ✅ Выполненные шаги

### 1. Создана структура микросервисов

```
atomic/
├── services/
│   ├── prompts-manager/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── schemas.py
│   │   └── README.md
│   └── recommender/
│       ├── main.py
│       └── README.md
```

### 2. Адаптированы файлы под игровой магазин

#### Изменения в Prompts Manager:

- ✅ Заменены упоминания "аудиокниг" на "игры"
- ✅ Обновлено название сервиса: "Audio Store" → "Atomic Store"
- ✅ Обновлены дефолтные промпты для игрового контекста
- ✅ Сохранен порт 8006

#### Изменения в Recommender Service:

- ✅ Заменены "audiobooks" на "games"
- ✅ Обновлены пути API: `/audiobooks/` → `/games/`
- ✅ Адаптированы промпты под игровую тематику
- ✅ Обновлены сообщения об ошибках
- ✅ Сохранен порт 8004

### 3. Созданы скрипты запуска

#### Python скрипты:

- ✅ `run_prompts_service.py` - запуск Prompts Manager
- ✅ `run_recommender_service.py` - запуск Recommender Service

#### PowerShell скрипты:

- ✅ `start_prompts.ps1` - запуск Prompts Manager
- ✅ `start_recommender.ps1` - запуск Recommender Service
- ✅ Обновлен `start_all_services.ps1` - добавлены новые сервисы

### 4. Создана документация

- ✅ `services/prompts-manager/README.md` - руководство по Prompts Manager
- ✅ `services/recommender/README.md` - руководство по Recommender Service
- ✅ `AI_SERVICES_GUIDE.md` - общее руководство по AI-сервисам
- ✅ `MIGRATION_AI_SERVICES.md` - этот документ

### 5. Проверены зависимости

Все необходимые зависимости уже присутствуют в `requirements.txt`:

- ✅ `openai==1.3.0` - для работы с OpenRouter API
- ✅ `httpx==0.25.2` - для HTTP запросов
- ✅ `python-dotenv==1.0.0` - для переменных окружения
- ✅ `fastapi==0.104.1` - веб-фреймворк
- ✅ `uvicorn[standard]==0.24.0` - ASGI сервер

## 📊 Сравнение изменений

### Дефолтные промпты

#### audio-store (было):

```python
"Ты - эксперт по рекомендации аудиокниг..."
"Автор: {author}"
"Категория: {category}"
```

#### atomic (стало):

```python
"Ты - эксперт по рекомендации компьютерных игр..."
"Разработчик: {developer}"
"Жанр: {genre}"
```

### API эндпоинты

#### Recommender Service изменения:

| audio-store                       | atomic                       |
| --------------------------------- | ---------------------------- |
| `fetch_audiobooks_from_catalog()` | `fetch_games_from_catalog()` |
| `/api/v1/audiobooks`              | `/api/v1/games`              |
| `audiobook_data`                  | `game_data`                  |
| `update_audiobook_description()`  | `update_game_description()`  |

## 🚀 Запуск после миграции

### Шаг 1: Настройка окружения

```powershell
# Установите API ключ OpenRouter
$env:OPENROUTER_API_KEY="your_api_key_here"

# Или создайте файл .env
echo OPENROUTER_API_KEY=your_api_key_here > .env
```

### Шаг 2: Инициализация базы данных

```powershell
# Убедитесь, что база данных инициализирована
python populate_database.py
```

База данных уже содержит таблицу `prompts`, поэтому дополнительная миграция не требуется.

### Шаг 3: Запуск сервисов

```powershell
# Вариант 1: Запуск всех сервисов
.\start_all_services.ps1

# Вариант 2: Запуск только AI-сервисов
.\start_prompts.ps1
.\start_recommender.ps1
```

### Шаг 4: Проверка работоспособности

```powershell
# Проверка Prompts Manager
curl http://localhost:8006/health

# Проверка Recommender Service
curl http://localhost:8004/health

# Получение дефолтных промптов
curl http://localhost:8006/api/v1/prompts
```

## 🔍 Проверочный список

- [x] Созданы папки для микросервисов
- [x] Перенесены и адаптированы файлы
- [x] Созданы скрипты запуска (Python и PowerShell)
- [x] Обновлен `start_all_services.ps1`
- [x] Создана документация
- [x] Проверены зависимости в `requirements.txt`
- [x] Адаптированы промпты под игровую тематику
- [x] Обновлены пути API для работы с играми
- [x] Модель `Prompt` уже существует в `database/models.py`

## 📝 Что НЕ изменилось

### Сохранены без изменений:

1. **Порты сервисов**:

   - Prompts Manager: 8006
   - Recommender Service: 8004

2. **Структура API**:

   - Формат запросов и ответов
   - Названия эндпоинтов

3. **Архитектура**:

   - Anti-Corruption Layer
   - Интеграция с Prompts Manager
   - Использование OpenRouter API

4. **База данных**:
   - Структура таблицы `prompts`
   - Формат хранения данных

## 🎯 Отличия от оригинала

### Адаптации под игровой магазин:

1. **Терминология**:

   - audiobook → game
   - author → developer
   - category → genre
   - duration_minutes → (удалено, не релевантно)

2. **Контекст промптов**:

   - Аудиокниги → Игры
   - Литературный стиль → Игровой журналистский стиль
   - Сюжет книги → Геймплей игры

3. **Метаданные**:
   - Добавлены: platforms, release_year, publisher
   - Удалены: duration_minutes, file_size_mb

## 🔗 Интеграция с существующими сервисами

### Catalog Service (порт 8000)

Recommender Service интегрируется с существующим Catalog Service:

```python
# Получение списка игр
GET http://localhost:8000/api/v1/games

# Получение конкретной игры
GET http://localhost:8000/api/v1/games/{game_id}

# Обновление описания игры
PUT http://localhost:8000/api/v1/games/{game_id}
```

### Prompts Manager Service (порт 8006)

Recommender Service получает промпты из Prompts Manager:

```python
# Получение промпта для рекомендаций
GET http://localhost:8006/api/v1/prompts/recommendation_prompt
```

## 🐛 Возможные проблемы и решения

### Проблема 1: OPENROUTER_API_KEY не установлен

**Симптом**: Ошибка при запуске Recommender Service

**Решение**:

```powershell
$env:OPENROUTER_API_KEY="your_api_key_here"
# или создайте файл .env
```

### Проблема 2: Catalog Service недоступен

**Симптом**: Ошибка 503 "Catalog service недоступен"

**Решение**: Убедитесь, что Catalog Service запущен на порту 8000:

```powershell
python run_catalog_service.py
```

### Проблема 3: Prompts Manager недоступен

**Симптом**: Recommender Service использует базовый промпт

**Решение**: Запустите Prompts Manager:

```powershell
python run_prompts_service.py
```

**Примечание**: Это не критично - Recommender Service может работать с базовым промптом.

### Проблема 4: Таблица prompts не существует

**Симптом**: Ошибка при запуске Prompts Manager

**Решение**: Таблица `prompts` уже определена в `database/models.py`. Инициализируйте базу:

```powershell
python populate_database.py
```

## 📚 Дополнительные ресурсы

- [AI_SERVICES_GUIDE.md](AI_SERVICES_GUIDE.md) - полное руководство по AI-сервисам
- [services/prompts-manager/README.md](services/prompts-manager/README.md) - документация Prompts Manager
- [services/recommender/README.md](services/recommender/README.md) - документация Recommender Service

## ✨ Следующие шаги

После успешного запуска сервисов вы можете:

1. **Настроить промпты** через Prompts Manager API
2. **Протестировать рекомендации** через Recommender Service API
3. **Интегрировать с фронтендом** для отображения рекомендаций
4. **Добавить генерацию описаний** для игр без описаний
5. **Настроить мониторинг** для отслеживания производительности

## 📄 Заключение

Миграция AI-сервисов из audio-store в atomic завершена успешно. Все компоненты адаптированы под игровую тематику и готовы к использованию.

Основные изменения:

- ✅ Адаптирована терминология (аудиокниги → игры)
- ✅ Обновлены промпты под игровой контекст
- ✅ Изменены пути API для работы с играми
- ✅ Создана полная документация
- ✅ Настроены скрипты запуска

Сервисы полностью функциональны и интегрированы в архитектуру проекта atomic.

---

**Дата миграции**: 26 октября 2025  
**Версия**: 1.0.0  
**Статус**: ✅ Завершено

# ✅ AI Генерация Описаний Игр

## Проблема

Эндпоинт `/api/v1/recommendations/generate-description` возвращал **шаблонное описание** вместо генерации через AI с промптом `description_prompt`.

## Решение

### 1. Добавлен новый промпт в БД

**Файл**: `add_prompts.sql`

```sql
INSERT INTO prompts (id, name, template, created_at, updated_at)
VALUES (
    'description_prompt',
    'Генерация Описания Игры',
    'Ты - профессиональный копирайтер для игрового магазина.

ТВОЯ ЗАДАЧА:
Сгенерируй увлекательное и продающее описание игры для магазина.

ТРЕБОВАНИЯ:
1. Описание должно быть кратким (2-4 предложения)
2. Подчеркни уникальные особенности игры
3. Используй эмоциональный язык для привлечения внимания
4. Упомяни жанр и разработчика
5. Подчеркни преимущества и особенности геймплея

ФОРМАТ ОТВЕТА (строго JSON):
{
  "description": "Здесь текст описания (2-4 предложения)",
  "key_features": ["Особенность 1", "Особенность 2", "Особенность 3"]
}

ВАЖНО:
- Пиши на русском языке
- Описание должно быть увлекательным и продающим
- Длина описания: 150-300 символов
- 3-5 ключевых особенностей
- Только валидный JSON',
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
);
```

### 2. Обновлен метод `generate_game_description`

**Файл**: `shared_services/recommender_service.py`

**Изменения**:

- ✅ Добавлена интеграция с OpenRouter AI
- ✅ Промпт берется из БД через `PromptsService`
- ✅ Fallback на шаблонное описание при недоступности AI
- ✅ Добавлено логирование всех этапов
- ✅ Ответ включает `ai_generated: true/false`

**Новый метод**: `_generate_ai_description(game: Game)`

- Получает промпт из БД
- Формирует контекст с данными игры
- Отправляет запрос к OpenRouter AI
- Парсит JSON ответ с полями `description` и `key_features`

### 3. Формат ответа API

**С AI генерацией** (при успехе):

```json
{
  "product_id": "game-uuid",
  "generated_description": "Увлекательное AI-описание игры...",
  "key_features": [
    "Уникальная механика боя",
    "Открытый мир с множеством квестов",
    "Потрясающая графика"
  ],
  "ai_generated": true,
  "updated_at": "2025-10-28T20:45:00",
  "success": true
}
```

**Fallback шаблон** (если AI недоступен):

```json
{
  "product_id": "game-uuid",
  "generated_description": "Увлекательная игра ... от разработчика ...",
  "key_features": [],
  "ai_generated": false,
  "updated_at": "2025-10-28T20:45:00",
  "success": true
}
```

## Инструкции по развертыванию на Beget

### Шаг 1: Добавьте промпт в БД

Выполните SQL скрипт из `add_prompts.sql` (только секцию с `description_prompt`):

```bash
# Подключитесь к БД и выполните:
mysql -u ingwvrvs_atomic -p ingwvrvs_atomic < add_prompts.sql
```

Или через phpMyAdmin:

1. Откройте вкладку **SQL**
2. Вставьте INSERT запрос для `description_prompt`
3. Нажмите **Выполнить**

### Шаг 2: Обновите файлы на сервере

Загрузите через SFTP:

- `shared_services/recommender_service.py` (обновлен)

### Шаг 3: Очистите кэш Python

```bash
cd ~/ingwvrvs.beget.tech
rm -rf shared_services/__pycache__
```

### Шаг 4: Перезапустите WSGI

```bash
touch ~/ingwvrvs.beget.tech/tmp/restart.txt
```

### Шаг 5: Проверьте работу

**Тестовый запрос**:

```bash
POST http://ingwvrvs.beget.tech/api/v1/recommendations/generate-description/<game_id>
```

**Ожидаемые логи при успехе**:

```
[2025-10-28 20:45:00] INFO in recommender_service: 🤖 Генерируем AI описание для игры: Atomic Heart
[2025-10-28 20:45:00] INFO in recommender_service: 🔄 Отправляем запрос к OpenRouter AI для генерации описания...
[2025-10-28 20:45:02] INFO in recommender_service: 📥 Получен ответ от AI: 450 символов
[2025-10-28 20:45:02] INFO in recommender_service: ✅ AI успешно сгенерировал описание для 'Atomic Heart'
```

**Ожидаемые логи при fallback**:

```
[2025-10-28 20:45:00] INFO in recommender_service: 📊 Используем fallback шаблон для описания игры 'Atomic Heart'
```

## Проверка в логах

Просмотрите логи:

```bash
tail -f ~/ingwvrvs.beget.tech/logs/app.log
```

Найдите строки:

- `🤖 Генерируем AI описание` - AI генерация запущена
- `✅ AI успешно сгенерировал описание` - успех
- `📊 Используем fallback шаблон` - AI недоступен, используется шаблон

## Возможные проблемы и решения

### ✅ AI возвращает текст вместо JSON (ИСПРАВЛЕНО)

**Проблема**: AI генерирует отличное описание, но в текстовом формате, а не JSON.

**Решение** (уже реализовано в последней версии):

1. **Улучшен промпт** - теперь требует **ТОЛЬКО JSON** без markdown
2. **Добавлен JSON mode** в OpenAI API (`response_format={"type": "json_object"}`)
3. **Добавлен гибкий парсинг**:
   - Убирает markdown (```json)
   - Если JSON не найден, использует текст как описание
   - Автоматически обрезает до 500 символов
   - Возвращает `ai_generated: true` даже для текстового ответа

**Логи при JSON (идеально)**:

```
✅ AI успешно сгенерировал описание для 'Игра' (JSON)
```

**Логи при fallback на текст (всё равно работает)**:

```
⚠️ AI вернул текст вместо JSON, используем его как описание
✅ AI сгенерировал описание для 'Игра' (текст)
```

### AI не работает (используется fallback)

1. **Проверьте OpenRouter API Key**:

   ```bash
   grep OPENROUTER_API_KEY ~/ingwvrvs.beget.tech/.env
   ```

2. **Проверьте версию openai**:

   ```bash
   pip show openai
   ```

   Должна быть >= 1.51.0

3. **Проверьте промпт в БД**:
   ```sql
   SELECT * FROM prompts WHERE id = 'description_prompt';
   ```

### Ошибка парсинга JSON

- AI иногда возвращает невалидный JSON
- Код автоматически использует текст как описание (гибкий fallback)
- Проверьте DEBUG логи: `🔧 DEBUG: Ответ AI: ...`

## Файлы изменены

1. ✅ `add_prompts.sql` - добавлен промпт `description_prompt`
2. ✅ `shared_services/recommender_service.py` - добавлена AI генерация
3. ✅ `FIX_AI_DESCRIPTION_GENERATION.md` - документация (этот файл)

## Готово! 🎉

Теперь эндпоинт `/api/v1/recommendations/generate-description/<game_id>` генерирует описания через OpenRouter AI с использованием промпта из базы данных.

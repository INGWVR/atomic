# AI Steam Отзывы для страницы детальной информации об игре

## 📋 Обзор

Функционал AI-генерации популярных Steam отзывов для страницы детальной информации об игре (`game-detail.html`). AI анализирует информацию об игре и создает реалистичные отзывы, которые помогают потенциальным покупателям принять решение.

## 🎯 Возможности

- ✅ **AI-генерация отзывов**: Создание 3-5 реалистичных отзывов Steam на основе информации об игре
- ✅ **Разнообразие мнений**: 70-80% положительных и 20-30% критических отзывов
- ✅ **Детальность**: Отзывы упоминают конкретные аспекты игры (геймплей, графика, сюжет, оптимизация)
- ✅ **Реалистичность**: Имитация настоящих пользователей Steam с разным временем в игре и популярностью отзывов
- ✅ **Визуальные индикаторы**: AI badge для обозначения AI-генерированных отзывов
- ✅ **Fallback механизм**: Автоматический переход на демо-отзывы при недоступности AI
- ✅ **Управление через промпты**: Все критерии генерации настраиваются через административную панель

## 🏗️ Архитектура

```
game-detail.html
      ↓ (загрузка страницы)
game-detail.js (loadSteamReviews)
      ↓ (запрос)
Recommender Service (/api/v1/reviews/generate)
      ↓ (получение промпта)
Prompts Manager (steam_reviews_prompt)
      ↓ (AI запрос)
OpenRouter AI (Mistral 7B Instruct)
      ↓ (обработка)
JSON с отзывами
      ↓ (отображение)
HTML карточки отзывов с AI badge
```

## 🔧 Компоненты системы

### 1. Backend: Recommender Service

**Файл**: `atomic/services/recommender/main.py`

**Endpoint**: `POST /api/v1/reviews/generate?game_id={game_id}`

**Логика работы**:

1. Получает информацию об игре из Catalog Service
2. Запрашивает промпт из Prompts Manager (`steam_reviews_prompt`)
3. Формирует контекст с информацией об игре
4. Отправляет запрос к AI (Mistral 7B Instruct)
5. Парсит JSON ответ с отзывами
6. Возвращает отзывы с метаданными

**Пример запроса**:

```bash
curl -X POST "http://localhost:8004/api/v1/reviews/generate?game_id=game-123" \
  -H "Content-Type: application/json"
```

**Пример ответа**:

```json
{
  "game_id": "game-123",
  "game_title": "Atomic Heart",
  "reviews": [
    {
      "author": "SteamGamer2024",
      "rating": "positive",
      "review_text": "Atomic Heart превзошла все мои ожидания! Уникальный сеттинг альтернативного СССР, потрясающая графика и захватывающий геймплей. Боевая система продумана до мелочей.",
      "playtime_hours": 45,
      "helpful_count": 178,
      "date": "15 января 2024"
    },
    {
      "author": "CriticPlayer",
      "rating": "negative",
      "review_text": "Игра имеет потенциал, но есть серьезные недочеты. Местами встречаются баги, а некоторые механики требуют доработки. Надеюсь, разработчики исправят это в патчах.",
      "playtime_hours": 12,
      "helpful_count": 87,
      "date": "10 января 2024"
    }
  ],
  "total_count": 5,
  "ai_generated": true,
  "timestamp": "2025-10-26T16:00:00"
}
```

### 2. Prompts Manager: Steam Reviews Prompt

**Файл**: `atomic/services/prompts-manager/main.py`

**Промпт ID**: `steam_reviews_prompt`

**Основные критерии**:

- Реалистичность (отзывы выглядят как настоящие)
- Разнообразие (70-80% положительных, 20-30% критических)
- Детальность (конкретные аспекты игры)
- Полезность (ценная информация для покупателей)
- Объективность (баланс между похвалой и критикой)

**Редактирование промпта**:

1. Откройте административную панель: `http://localhost:3000/admin/admin.html`
2. Найдите раздел **"AI Центр управления (Редактор промптов)"**
3. Найдите карточку **"Промпт для анализа и генерации популярных Steam отзывов"**
4. Отредактируйте текст промпта
5. Нажмите **"Сохранить"**

### 3. Frontend: Game Detail Page

**Файлы**:

- `atomic/src/game-detail.html` - HTML структура
- `atomic/src/scripts/game-detail.js` - JavaScript логика
- `atomic/src/styles/game-detail.css` - CSS стили

**JavaScript функции**:

```javascript
// Загрузка AI отзывов
async function loadSteamReviews(steamAppId)

// Отображение отзывов с AI badge
function displaySteamReviews(reviews, aiGenerated = false)
```

**HTML структура отзыва**:

```html
<div class="review-card ai-generated">
  <div class="review-header">
    <span class="review-author">👤 SteamGamer2024</span>
    <span class="review-rating-badge positive">👍 Рекомендую</span>
  </div>
  <p class="review-text">Текст отзыва...</p>
  <div class="review-meta">
    <span>⏱️ 45 часов в игре</span>
    <span>✅ 178 человек посчитали этот отзыв полезным</span>
    <span>📅 15 января 2024</span>
  </div>
</div>
```

## 🎨 Визуальное оформление

### AI Badge (в заголовке раздела):

- 🤖 Иконка робота
- Зеленый градиент
- Пульсирующая анимация
- Tooltip с пояснением

```css
.ai-reviews-badge {
  background: linear-gradient(135deg, var(--atomic-accent) 0%, #00ff88 100%);
  animation: pulse-green 2s ease-in-out infinite;
}
```

### AI Generated Review Card:

- Зеленая рамка
- Градиентный фон с зеленоватым оттенком
- Иконка 🤖 в правом верхнем углу (полупрозрачная)
- Зеленое свечение при наведении

## 📊 Структура AI-генерированного отзыва

| Поле             | Тип    | Диапазон          | Описание                           |
| ---------------- | ------ | ----------------- | ---------------------------------- |
| `author`         | string | -                 | Имя пользователя Steam             |
| `rating`         | string | positive/negative | Оценка игры                        |
| `review_text`    | string | 2-4 предложения   | Текст отзыва на русском            |
| `playtime_hours` | number | 5-200             | Количество часов в игре            |
| `helpful_count`  | number | 50-500            | Сколько людей нашли отзыв полезным |
| `date`           | string | DD месяц YYYY     | Дата публикации отзыва             |

## 🔄 Workflow

1. **Пользователь открывает страницу игры** (`game-detail.html?id=game-123`)
2. **Загружается информация об игре** из Catalog Service
3. **Если есть `steam_app_id`**, вызывается `loadSteamReviews()`
4. **Показывается индикатор загрузки**: "🤖 AI анализирует и генерирует популярные отзывы Steam..."
5. **Запрос к Recommender Service** с `game_id`
6. **Backend запрашивает промпт** из Prompts Manager
7. **Backend формирует контекст** с данными игры
8. **AI генерирует отзывы** (Mistral 7B Instruct)
9. **Парсинг JSON** и валидация
10. **Отображение отзывов** с AI badge
11. **Fallback**: Если AI недоступен → показываем демо-отзывы

## 🛠️ Настройка

### Изменить количество отзывов (3-5)

**В промпте** (`prompts-manager`):

```
Сгенерируй 5-7 реалистичных популярных отзыва Steam...
```

### Изменить соотношение положительных/отрицательных

**В промпте**:

```
80-90% должны быть положительными (rating: "positive")
10-20% могут быть критическими (rating: "negative")
```

### Изменить стиль отзывов

**В промпте**:

```
Используй разные стили написания:
- Энтузиаст (восторженный, много восклицаний)
- Критик (аналитический, объективный)
- Казуальный игрок (простой язык, короткие предложения)
- Хардкорный геймер (технические детали, сравнения)
```

### Изменить температуру AI (креативность)

**В `recommender/main.py`**:

```python
response = openai.ChatCompletion.create(
    model="mistralai/mistral-7b-instruct",
    messages=[...],
    max_tokens=1200,
    temperature=0.9,  # Больше креативности (0.1-1.0)
)
```

## 💡 Примеры использования

### Запрос AI отзывов через API

```bash
# Генерация отзывов для игры
curl -X POST "http://localhost:8004/api/v1/reviews/generate?game_id=game-atomic-heart" \
  -H "Content-Type: application/json"
```

### Проверка работы в браузере

1. Откройте `http://localhost:3000/game-detail.html?id=game-atomic-heart`
2. Прокрутите до раздела **"Популярные отзывы Steam"**
3. Дождитесь загрузки (5-10 секунд)
4. Проверьте наличие AI badge: **"🤖 AI"**
5. Проверьте зеленую рамку у отзывов

### Логи для отладки

**Frontend (консоль браузера)**:

```
[Reviews] Запрос AI отзывов для игры: game-atomic-heart
[Reviews] 🤖 Получено AI отзывов: 4 | AI Generated: true
```

**Backend (консоль Recommender Service)**:

```
✅ Промпт для Steam отзывов получен из Prompts Manager
🤖 AI ответ получен: 1850 символов
✅ Сгенерировано 4 отзывов
```

## 🐛 Troubleshooting

### Отзывы не загружаются

**Причина 1**: Recommender Service не запущен

**Решение**:

```powershell
cd atomic
python run_recommender_service.py
```

**Причина 2**: Нет API ключа OpenRouter

**Решение**:

```powershell
$env:OPENROUTER_API_KEY="your_api_key_here"
python run_recommender_service.py
```

**Причина 3**: Игра не найдена в каталоге

**Решение**: Проверьте, что `game_id` существует в Catalog Service

### AI возвращает невалидный JSON

**Причина**: AI не следует инструкциям промпта

**Решение**:

1. Откройте админ-панель
2. Отредактируйте промпт `steam_reviews_prompt`
3. Усильте требование:

```
ВАЖНО: Ответ ДОЛЖЕН быть СТРОГО валидным JSON без дополнительного текста!
```

### Отзывы слишком однообразные

**Причина**: Низкая температура AI

**Решение**: Увеличьте `temperature` в `recommender/main.py`:

```python
temperature=0.9,  # Было 0.8
```

### Отзывы не имеют AI badge

**Причина**: `aiGenerated` не передается в `displaySteamReviews`

**Решение**: Проверьте вызов функции:

```javascript
displaySteamReviews(reviews, data.ai_generated);
```

## 📈 Производительность

| Метрика           | Значение    |
| ----------------- | ----------- |
| Время генерации   | 5-10 секунд |
| Размер ответа     | ~5-10 KB    |
| Токены (средние)  | 800-1200    |
| Стоимость запроса | ~$0.0004    |
| Модель AI         | Mistral 7B  |

## 🔐 Безопасность

- ✅ Валидация `game_id` перед запросом
- ✅ Проверка существования игры в каталоге
- ✅ Санитизация HTML при отображении отзывов
- ✅ Fallback на демо-отзывы при ошибках
- ✅ Обработка исключений AI

## 📚 Связанная документация

- [AI_SERVICES_GUIDE.md](AI_SERVICES_GUIDE.md) - Общее руководство по AI-сервисам
- [PROMPTS_MANAGEMENT.md](PROMPTS_MANAGEMENT.md) - Управление промптами
- [ADMIN_AI_INTEGRATION.md](ADMIN_AI_INTEGRATION.md) - Интеграция AI в админ-панели

## 🚀 Будущие улучшения

- [ ] Кэширование отзывов (аналогично кэшу рекомендаций)
- [ ] Интеграция с реальным Steam API
- [ ] Фильтрация отзывов по полезности
- [ ] Анализ тональности отзывов
- [ ] Перевод отзывов на другие языки
- [ ] Реакции пользователей на отзывы

---

**Дата создания**: 26 октября 2025  
**Версия**: 1.0.0  
**Статус**: ✅ Работает  
**Автор**: AI Integration Team

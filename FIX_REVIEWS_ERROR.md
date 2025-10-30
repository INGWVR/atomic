# 🔧 Исправление ошибки 400 при генерации отзывов

## ❌ Проблема

При попытке сгенерировать AI отзывы для игры возникала ошибка:

```json
{
  "error": "INTERNAL_SERVER_ERROR",
  "message": "Ошибка генерации отзывов: 400 Bad Request: The browser (or proxy) sent a request that this server could not understand."
}
```

---

## 🔍 Причина ошибки

**Фронтенд** отправлял POST запрос с заголовком `Content-Type: application/json`, но **без тела (body)**.

`game_id` передавался только в URL параметрах:

```javascript
// ❌ НЕПРАВИЛЬНО
const response = await fetch(
  `${RECOMMENDER_API_URL}/api/v1/reviews/generate?game_id=${currentGame.id}`,
  {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    // Нет body!
  }
);
```

**Flask** при получении POST запроса с `Content-Type: application/json` пытается разобрать JSON тело, но его нет, что вызывает ошибку 400.

---

## ✅ Решение

Изменен фронтенд файл `src/scripts/game-detail.js` - теперь `game_id` отправляется в JSON теле запроса:

```javascript
// ✅ ПРАВИЛЬНО
const response = await fetch(`${RECOMMENDER_API_URL}/api/v1/reviews/generate`, {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    game_id: currentGame.id,
  }),
});
```

---

## 📋 Что было изменено

**Файл:** `src/scripts/game-detail.js`

**Строки:** ~175-189

**Изменение:**

- Убран параметр `game_id` из URL
- Добавлено JSON тело с `game_id`

---

## 🎯 Поддерживаемые форматы на бэкенде

Эндпоинт `/api/v1/reviews/generate` в `app.py` поддерживает два способа:

### 1. POST с JSON телом (✅ Используется сейчас)

```http
POST /api/v1/reviews/generate
Content-Type: application/json

{
  "game_id": 123
}
```

### 2. POST с URL параметрами

```http
POST /api/v1/reviews/generate?game_id=123
```

**НО!** Если используется второй способ, **НЕ НУЖЕН** заголовок `Content-Type: application/json`.

### 3. GET с URL параметрами

```http
GET /api/v1/reviews/generate?game_id=123
```

Также доступен GET метод для этого эндпоинта.

---

## ✅ Результат

- ✅ Ошибка 400 исправлена
- ✅ AI отзывы генерируются корректно
- ✅ Запрос соответствует стандартам REST API

---

## 📝 Рекомендации

При отправке POST запросов с `Content-Type: application/json`:

- **Всегда** включайте JSON тело в запрос
- Если тела нет - используйте GET запрос или не указывайте `Content-Type: application/json`

---

**Дата исправления:** 28 октября 2025  
**Статус:** ✅ Исправлено

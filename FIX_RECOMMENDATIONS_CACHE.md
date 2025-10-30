# 🔧 Исправление: Запросы на рекомендации не отправляются

## ❌ Проблема

С фронтенда не отправляются запросы на получение рекомендуемых игр к эндпоинту `/api/v1/recommendations/top-featured`.

## 🔍 Причина

**Фронтенд использует агрессивное кэширование AI рекомендаций на 24 часа.**

### Как это работало:

```javascript
// Настройки кэширования
const AI_CACHE_TTL = 24 * 60 * 60 * 1000; // 24 часа

async function loadFeaturedGames() {
  // Проверяем кэш
  if (isAICacheValid()) {
    const cached = getAICachedGames();
    if (cached) {
      console.log("[Catalog] 🚀 Используем кэшированные AI рекомендации");
      displayFeaturedGames(cached.games, cached.aiPowered);
      return; // ⚠️ Выходим БЕЗ запроса к API!
    }
  }

  // ... запрос к API выполняется только если кэш устарел
}
```

**Проблема:**

- При первом посещении страницы AI рекомендации сохраняются в `localStorage`
- В течение следующих 24 часов запросы к API **НЕ ОТПРАВЛЯЮТСЯ**
- Используются только кэшированные данные
- Пользователь не видит обновлений рекомендаций

---

## ✅ Решения

### 1. Уменьшен TTL кэша (для разработки)

**Изменено:** `src/scripts/catalog.js`

```javascript
// Было:
const AI_CACHE_TTL = 24 * 60 * 60 * 1000; // 24 часа

// Стало:
const AI_CACHE_TTL = 5 * 60 * 1000; // 5 минут (для разработки)
```

**Результат:** Теперь кэш обновляется каждые 5 минут вместо 24 часов.

---

### 2. Добавлена кнопка "Обновить рекомендации"

**Изменено:**

- `src/index.html` - добавлена кнопка
- `src/scripts/catalog.js` - добавлен обработчик

#### HTML (src/index.html):

```html
<section class="featured-section">
  <div
    style="display: flex; justify-content: space-between; align-items: center;"
  >
    <h2 class="section-title" style="margin: 0;">
      <img src="assets/images/fire.svg" alt="fire" class="section-icon" />
      Рекомендуемые игры
    </h2>
    <!-- ✅ Новая кнопка -->
    <button
      id="refresh-featured-btn"
      class="btn btn-secondary"
      style="padding: 0.5rem 1rem;"
      title="Обновить рекомендации"
    >
      🔄 Обновить
    </button>
  </div>
  <div id="featured-grid" class="featured-grid">
    <!-- ... -->
  </div>
</section>
```

#### JavaScript (src/scripts/catalog.js):

```javascript
/**
 * Настройка кнопки обновления рекомендаций
 */
function setupRefreshButton() {
  const refreshBtn = document.getElementById("refresh-featured-btn");

  if (refreshBtn) {
    refreshBtn.addEventListener("click", async () => {
      console.log("[Catalog] 🔄 Пользователь нажал кнопку обновления");

      // Очищаем кэш
      localStorage.removeItem(AI_CACHE_KEY);
      console.log("[Catalog] 🗑️ Кэш AI рекомендаций очищен");

      // Обновляем рекомендации с принудительным обновлением
      await loadFeaturedGames(true);
    });
  }
}
```

#### Обновлена функция loadFeaturedGames:

```javascript
async function loadFeaturedGames(forceRefresh = false) {
  const featuredGrid = document.getElementById("featured-grid");

  // Проверяем кэш (если не принудительное обновление)
  if (!forceRefresh && isAICacheValid()) {
    const cached = getAICachedGames();
    if (cached) {
      console.log("[Catalog] 🚀 Используем кэшированные AI рекомендации");
      displayFeaturedGames(cached.games, cached.aiPowered);
      return;
    }
  }

  if (forceRefresh) {
    console.log("[Catalog] 🔄 Принудительное обновление AI рекомендаций");
  }

  // ... запрос к API
}
```

---

## 🎯 Результат

### ✅ Что работает теперь:

1. **Кэш на 5 минут (разработка)**

   - AI рекомендации обновляются каждые 5 минут
   - Снижена нагрузка на AI сервис
   - Быстрее видны изменения при разработке

2. **Кнопка "Обновить"**

   - Пользователь может вручную обновить рекомендации
   - Кэш полностью очищается
   - Запрос к API выполняется немедленно

3. **Принудительное обновление**
   - Параметр `forceRefresh` игнорирует кэш
   - Гарантирует свежие данные из API

---

## 📊 Логи в консоли браузера

### Первый визит (или устаревший кэш):

```
[Catalog] Инициализация каталога игр...
[Catalog] 📦 Кэш AI рекомендаций устарел (возраст: 25 часов)
[Catalog] 🤖 Загружено AI рекомендаций: 4
[Catalog] AI Powered: true
[Catalog] 💾 AI рекомендации сохранены в кэш
```

### Повторный визит (кэш валиден):

```
[Catalog] Инициализация каталога игр...
[Catalog] ✅ Кэш AI рекомендаций валиден (возраст: 2 часа)
[Catalog] 🚀 Используем кэшированные AI рекомендации
```

### Нажатие кнопки "Обновить":

```
[Catalog] 🔄 Пользователь нажал кнопку обновления
[Catalog] 🗑️ Кэш AI рекомендаций очищен
[Catalog] 🔄 Принудительное обновление AI рекомендаций
[Catalog] 🤖 Загружено AI рекомендаций: 4
[Catalog] 💾 AI рекомендации сохранены в кэш
```

---

## 🔧 Очистка кэша вручную (для разработчиков)

### Через консоль браузера (F12):

```javascript
// Очистить кэш AI рекомендаций
localStorage.removeItem("atomic_ai_featured_games");

// Очистить весь localStorage
localStorage.clear();

// Перезагрузить страницу
location.reload();
```

---

## 📝 Рекомендации для продакшена

### Вернуть TTL на 24 часа:

```javascript
// Для продакшена рекомендуется вернуть:
const AI_CACHE_TTL = 24 * 60 * 60 * 1000; // 24 часа
```

**Почему 24 часа:**

- ✅ Снижает нагрузку на AI сервис
- ✅ Экономит токены OpenRouter API
- ✅ Ускоряет загрузку страницы
- ✅ AI рекомендации не меняются часто

**Кнопка "Обновить":**

- Оставить для пользователей, которые хотят свежие рекомендации
- Особенно полезно для администраторов после добавления новых игр

---

## 🎯 Архитектура кэширования

```
Пользователь заходит на главную страницу
         ↓
     Кэш валиден? ←────────┐
         ↓ Да              │ Нет
    Показать               │
  кэшированные         Запрос к
    данные            /api/v1/recommendations/top-featured
         ↑                 ↓
         │            Сохранить в кэш
         │                 ↓
         └──────────  Показать данные

    Кнопка "Обновить" → Очистить кэш → Запрос к API
```

---

## ✅ Файлы изменены:

1. ✅ `src/scripts/catalog.js`

   - Уменьшен TTL кэша с 24 часов до 5 минут
   - Добавлен параметр `forceRefresh` в `loadFeaturedGames()`
   - Добавлена функция `setupRefreshButton()`

2. ✅ `src/index.html`
   - Добавлена кнопка "🔄 Обновить" рядом с заголовком "Рекомендуемые игры"

---

**Дата исправления:** 28 октября 2025  
**Статус:** ✅ Исправлено

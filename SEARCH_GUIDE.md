# 🔍 Руководство по поиску игр

## 📋 Обзор

Полнотекстовый поиск по каталогу игр с расширенными фильтрами и сортировкой. Поиск работает по названию игры, имени разработчика и описанию.

## 🎯 Возможности

### Основной поиск

- **Минимальная длина запроса**: 2 символа
- **Поиск по полям**:
  - Название игры
  - Имя разработчика
  - Описание игры
- **Без учета регистра**: поиск регистронезависимый

### Фильтры

1. **Жанр** - фильтр по игровому жанру
2. **Разработчик** - фильтр по игровой студии
3. **Платформа** - фильтр по платформе (PC, XBOX, PS, Nintendo Switch)

### Сортировка

- По популярности (по умолчанию)
- По цене (по возрастанию)
- По цене (по убыванию)
- По названию (A-Z)
- Сначала новые

## 🚀 Использование

### Доступ к поиску

**Способ 1:** Кнопка поиска в header  
На любой странице сайта нажмите на иконку поиска в правом верхнем углу

**Способ 2:** Прямая ссылка  
Откройте: http://localhost:8080/search.html

### Базовый поиск

1. Введите запрос в поле поиска (мин. 2 символа)
2. Нажмите кнопку "Найти" или Enter
3. Просмотрите результаты

### Расширенный поиск с фильтрами

1. Введите поисковый запрос (опционально)
2. Выберите нужные фильтры:
   - Жанр
   - Разработчик
   - Платформа
3. Выберите сортировку
4. Результаты обновятся автоматически

### Сброс поиска

**Способ 1:** Кнопка "🔄 Показать все игры"  
Отображается в результатах поиска

**Способ 2:** Кнопка "Сбросить фильтры"  
Очищает все фильтры и показывает полный каталог

## 📡 API Endpoints

### Основной поиск

```http
GET /api/v1/search?q={query}&page={page}&page_size={size}
```

**Параметры:**

- `q` (обязательный): поисковый запрос, минимум 2 символа
- `page` (опционально): номер страницы, по умолчанию 1
- `page_size` (опционально): размер страницы, по умолчанию 20, максимум 100

**Пример запроса:**

```bash
curl "http://localhost:8000/api/v1/search?q=atomic&page_size=50"
```

**Пример ответа:**

```json
{
  "games": [
    {
      "id": 1,
      "title": "Atomic Heart",
      "developer": {
        "id": 1,
        "name": "Mundfish"
      },
      "price": 2499.0,
      "cover_image_url": "https://...",
      "genres": [
        {
          "id": 1,
          "name": "Action",
          "slug": "action"
        }
      ],
      "platforms": [
        {
          "id": 1,
          "name": "PC",
          "slug": "pc"
        }
      ]
    }
  ],
  "total_count": 1,
  "page": 1,
  "page_size": 50
}
```

### Поиск с фильтрами

```http
GET /api/v1/search?q={query}&genre_slug={slug}&platform_slug={slug}&developer_id={id}
```

**Пример:**

```bash
curl "http://localhost:8000/api/v1/search?q=heart&genre_slug=action&platform_slug=pc"
```

### Fallback на основной каталог

Если параметр `q` не указан, используется основной endpoint каталога:

```http
GET /api/v1/games?genre_slug={slug}&platform_slug={slug}
```

## 💻 Фронтенд компоненты

### HTML (`search.html`)

Структура страницы:

- Header с навигацией и кнопкой поиска
- Поле поиска
- Фильтры (жанр, разработчик, платформа, сортировка)
- Сетка результатов
- Footer

### JavaScript (`search.js`)

**Основные функции:**

```javascript
// Инициализация кнопки поиска в header (на всех страницах)
initHeaderSearchButton();

// Выполнение поиска
performSearch();

// Загрузка фильтров
loadFilters();

// Отображение результатов
displaySearchResults(results, query);

// Создание карточки игры
createGameCard(game);

// Очистка поиска
clearSearch();
```

**Событийная модель:**

- **Click на кнопку поиска**: выполняет поиск
- **Enter в поле поиска**: выполняет поиск
- **Изменение фильтра**: автоматически перезапускает поиск
- **Click на "Сбросить"**: очищает все фильтры

## 🎨 Стили

Страница поиска использует те же стили, что и основной каталог:

- `.search-container` - контейнер поля поиска
- `.search-input` - поле ввода
- `.search-btn` - кнопка поиска
- `.filters-section` - секция фильтров
- `.catalog-grid` - сетка результатов
- `.game-card` - карточка игры
- `.no-results` - состояние "ничего не найдено"

## 🔧 Технические детали

### Backend (Service Layer)

**Файл:** `atomic/services/catalog/service.py`

```python
def search_games_with_relations(
    self,
    search_query: str,
    pagination: Optional[PaginationSchema] = None
) -> GameListResponseSchema:
    """Поиск игр с полной связанной информацией."""

    search_filter = f"%{search_query.lower()}%"

    query = self.db_session.query(Game).options(
        selectinload(Game.developer),
        selectinload(Game.genres),
        selectinload(Game.platforms)
    ).join(Developer).filter(
        Game.is_active == True,
        or_(
            func.lower(Game.title).like(search_filter),
            func.lower(Game.description).like(search_filter),
            func.lower(Developer.name).like(search_filter)
        )
    )
```

**Особенности:**

- Использует `LIKE` для гибкого поиска
- Загружает связанные данные через `selectinload` (eager loading)
- Фильтрует только активные игры
- Поиск без учета регистра через `func.lower()`

### Frontend (JavaScript)

**Файл:** `atomic/src/scripts/search.js`

**Константы:**

```javascript
const CATALOG_API_URL = "http://localhost:8000/api/v1";
```

**Глобальные переменные:**

```javascript
window.searchResults; // Хранит последние результаты поиска для корзины
```

## 🚨 Обработка ошибок

### Валидация на фронтенде

```javascript
if (query && query.length < 2) {
  showNotification(
    "Поисковый запрос должен содержать минимум 2 символа",
    "warning"
  );
  return;
}
```

### Обработка ошибок API

```javascript
try {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }
  const data = await response.json();
  // ...
} catch (error) {
  console.error("[Search] Ошибка при поиске:", error);
  showNotification("Ошибка при выполнении поиска", "error");
  // Показываем UI ошибки
}
```

### Состояния загрузки

```javascript
// Загрузка
showLoading();

// Нет результатов
displayNoResults();

// Ошибка
displayError();
```

## 📊 Производительность

### Оптимизации

1. **Eager Loading**: связанные данные (developer, genres, platforms) загружаются одним запросом
2. **Пагинация**: результаты ограничены (по умолчанию 20, максимум 100)
3. **Индексы БД**: индексы на полях `title`, `developer.name` для быстрого поиска
4. **Кэширование на клиенте**: результаты сохраняются в `window.searchResults`

### Рекомендации

- Для больших каталогов (>1000 игр): используйте полнотекстовый поиск БД (PostgreSQL `ts_vector`)
- Для еще большей производительности: добавьте Elasticsearch
- Для автодополнения: реализуйте debounce и отдельный endpoint

## 🎯 Примеры использования

### Поиск по названию

```javascript
// Поиск "Atomic Heart"
performSearch(); // с query="atomic heart"
```

### Поиск с фильтрами

```javascript
// Поиск Action игр на PC
document.getElementById("search-input").value = "";
document.getElementById("genre-filter").value = "action";
document.getElementById("platform-filter").value = "pc";
performSearch();
```

### Программный переход на поиск

```javascript
// Из любого места в коде
window.location.href = "search.html";
```

## 🔗 Связанные файлы

### Backend

- `atomic/services/catalog/main.py` - endpoint `/api/v1/search`
- `atomic/services/catalog/service.py` - метод `search_games_with_relations()`
- `atomic/services/catalog/schemas.py` - схемы запросов/ответов

### Frontend

- `atomic/src/search.html` - HTML страница поиска
- `atomic/src/scripts/search.js` - JavaScript логика поиска
- `atomic/src/styles/style.css` - стили (общие с каталогом)

### Assets

- `atomic/src/assets/images/search.svg` - иконка поиска

## 🎨 Стили

### Основные компоненты

**Контейнер поиска:**

```css
.search-container {
  display: flex;
  gap: 15px;
  margin-bottom: 40px;
  align-items: stretch;
}
```

**Поле ввода:**

```css
.search-input {
  flex: 1;
  padding: 15px 25px;
  background: var(--atomic-dark-gray);
  border: 2px solid var(--atomic-gray);
  border-radius: 10px;
  font-family: "Orbitron", sans-serif;
}
```

**Кнопка поиска:**

```css
.search-btn {
  padding: 15px 35px;
  background: var(--gradient-red);
  font-family: "Orbitron", sans-serif;
  box-shadow: var(--shadow-red);
}
```

**Блок результатов:**

```css
.search-results-info {
  display: flex;
  justify-content: space-between;
  padding: 20px 25px;
  background: var(--atomic-dark-gray);
  border: 2px solid var(--atomic-gray);
}
```

**Кнопка сброса:**

```css
.clear-search-btn {
  padding: 10px 20px;
  background: transparent;
  border: 2px solid var(--atomic-red);
  color: var(--atomic-red);
}
```

**Кнопки действий:**

```css
.search-action-btn {
  padding: 12px 30px;
  background: var(--gradient-red);
  font-family: "Orbitron", sans-serif;
  box-shadow: var(--shadow-red);
}
```

Используются для:

- "Попробовать снова" (при ошибке загрузки)
- "Показать все игры" (когда нет результатов)

### Адаптивность

На мобильных устройствах (< 768px):

- Контейнер поиска становится вертикальным
- Кнопка поиска занимает всю ширину
- Блок результатов выстраивается в колонку
- Кнопка сброса занимает всю ширину

### Визуальные эффекты

**Фокус на поле ввода:**

- Красная подсветка границы
- Свечение `box-shadow: 0 0 20px rgba(255, 0, 0, 0.3)`

**Hover на кнопках:**

- Подъем кнопки на 2px вверх
- Усиление свечения

**Активное состояние:**

- Возврат на исходную позицию при клике

## ✨ Будущие улучшения

- [ ] Автодополнение при вводе
- [ ] История поисковых запросов
- [ ] Популярные поисковые запросы
- [ ] Поиск по тегам
- [ ] Расширенные фильтры (цена, рейтинг, год выпуска)
- [ ] Сохранение фильтров в URL (deep linking)
- [ ] Экспорт результатов поиска

---

**Статус: ✅ Реализовано**  
**Дата: 25.10.2024**

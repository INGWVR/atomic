# 🎨 Атомный Placeholder для игр

## 📋 Обзор

Вместо стандартных серых placeholder'ов для игр без обложки используется стилизованный логотип сайта (`logo.svg`) в стиле Atomic Heart. Это создает единообразный и узнаваемый визуальный стиль.

## 🎯 Где используется

Placeholder отображается автоматически, когда:

- У игры отсутствует поле `cover_image_url`
- Загрузка изображения завершилась ошибкой (через `onerror`)

### Местоположения:

1. **Каталог игр** (`index.html` / `catalog.js`)

   - Карточки рекомендуемых игр
   - Основной каталог с фильтрами

2. **Детальная страница игры** (`game-detail.html` / `game-detail.js`)

   - Главная обложка игры
   - Карточки похожих игр ("Другие игры разработчика", "Игры похожего жанра")

3. **Корзина** (`cart.html` / `cart.js`)
   - Миниатюры игр в корзине

## 🔧 Техническая реализация

### JavaScript

Логика автоматически добавляет класс `.game-placeholder` для изображений без обложки:

```javascript
<img
  src="${game.cover_image_url || 'assets/images/logo.svg'}"
  alt="${game.title}"
  class="${!game.cover_image_url ? 'game-placeholder' : ''}"
  onerror="this.src='assets/images/logo.svg'"
/>
```

**Файлы:**

- `atomic/src/scripts/catalog.js` - карточки каталога
- `atomic/src/scripts/game-detail.js` - детальная страница и похожие игры
- `atomic/src/scripts/cart.js` - корзина

### CSS стили

#### Карточки каталога (`style.css`)

```css
.game-cover img.game-placeholder {
  object-fit: contain;
  padding: 20px;
  background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
  opacity: 0.9;
}
```

#### Детальная страница (`game-detail.css`)

```css
.game-detail-cover img.game-placeholder {
  object-fit: contain;
  padding: 40px;
  background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
  opacity: 0.9;
  min-height: 400px;
}
```

#### Корзина (`cart.css`)

```css
.cart-item-image img.game-placeholder {
  object-fit: contain;
  padding: 15px;
  background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
  opacity: 0.9;
}
```

## 🎨 Визуальные особенности

### Отличия от обычных обложек:

1. **object-fit: contain** вместо `cover`
   - Логотип полностью виден, не обрезается
2. **padding**

   - Карточки каталога: 20px
   - Детальная страница: 40px
   - Корзина: 15px

3. **background: gradient**

   - Темный градиент от #1a1a1a до #2d2d2d
   - Создает контраст с красным логотипом

4. **opacity: 0.9**

   - Легкая прозрачность для мягкого эффекта

5. **min-height** (только детальная страница)
   - 400px для сохранения пропорций

## 🔄 Замена старых placeholder'ов

### Было (внешние URL):

```javascript
"https://via.placeholder.com/300x200?text=No+Image";
"https://via.placeholder.com/600x400?text=No+Image";
```

### Стало (локальный логотип):

```javascript
"assets/images/logo.svg";
```

### Преимущества:

✅ **Брендинг** - узнаваемый логотип сайта  
✅ **Офлайн** - работает без интернета  
✅ **Скорость** - нет внешних запросов  
✅ **Единообразие** - один стиль для всего сайта  
✅ **Адаптивность** - SVG масштабируется без потери качества

## 📊 Примеры использования

### Обычная обложка

```html
<img src="https://cdn.example.com/game-cover.jpg" alt="Atomic Heart" class="" />
```

→ Отображается как обычное фото (object-fit: cover)

### Placeholder

```html
<img
  src="assets/images/logo.svg"
  alt="Game Without Cover"
  class="game-placeholder"
/>
```

→ Отображается логотип на темном градиенте (object-fit: contain)

## 🎯 Преимущества подхода

1. **Профессиональный вид**

   - Нет пустых серых блоков
   - Атомный логотип узнаваем

2. **Автоматическое применение**

   - Не требует ручной настройки
   - Работает через fallback в JavaScript

3. **Гибкость**

   - Легко изменить логотип
   - Просто настроить стили

4. **Производительность**
   - SVG легкий (< 10KB)
   - Кэшируется браузером
   - Масштабируется без потери качества

## 🔧 Настройка

### Изменить placeholder:

1. Замените `assets/images/logo.svg` на свой файл
2. Или измените путь в JS:

```javascript
.src='assets/images/your-placeholder.svg'
```

### Изменить стили:

Отредактируйте классы `.game-placeholder` в соответствующих CSS файлах:

- `atomic/src/styles/style.css` - каталог
- `atomic/src/styles/game-detail.css` - детали игры
- `atomic/src/styles/cart.css` - корзина

## ✨ Результат

Теперь все игры без обложки отображаются с красивым атомным логотипом на темном фоне, что:

- Поддерживает фирменный стиль сайта
- Улучшает пользовательский опыт
- Делает интерфейс более профессиональным

---

**Статус: ✅ Реализовано**  
**Дата: 25.10.2024**

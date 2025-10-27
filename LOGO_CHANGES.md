# ⚛️ Изменения логотипа и иконок - Атомная Лавка

## 📋 Обзор

Текстовый логотип с эмодзи ⚛️ был заменен на кастомный SVG логотип в стиле Atomic Heart с красным градиентом и эффектами свечения.

Все эмодзи на сайте (⭐, 🔥, 🎮, 🎯, 👤, ❤️) также заменены на стилизованные SVG иконки. Подробнее см. [SVG_ICONS.md](SVG_ICONS.md).

## 🎨 Новый SVG логотип

### Особенности дизайна

- **Цвет**: Красный градиент (от #ff0000 до #990000)
- **Эффекты**: SVG фильтры для свечения (drop-shadow + blur)
- **Структура**:
  - Центральное ядро (самое яркое, #ff3333)
  - Три электрона (орбитальные точки)
  - Орбиты (основная атомная структура)

### Технические детали

**Файл**: `atomic/src/assets/images/logo.svg`

**Эффекты**:

1. `#atomicGradient` - линейный градиент для основных элементов
2. `#glow` - эффект свечения (Gaussian blur 4px)
3. `#strongGlow` - усиленное свечение для центра (Gaussian blur 6px)

## 📍 Где используется

### Header (Шапка сайта)

**Страницы**:

- `index.html` - главная каталог
- `cart.html` - корзина
- `game-detail.html` - детальная страница игры
- `login.html` - вход
- `register.html` - регистрация
- `admin/admin.html` - админ-панель

**Размер**: 40x40px

**Эффекты**:

- Drop-shadow свечение (8px → 15px при hover)
- Scale анимация (1.0 → 1.05 при hover)
- Transition 0.3s

**CSS классы**:

```css
.header-logo .logo-svg {
  width: 40px;
  height: 40px;
  filter: drop-shadow(0 0 8px rgba(255, 0, 0, 0.6));
}

.header-logo .logo-link:hover .logo-svg {
  filter: drop-shadow(0 0 15px rgba(255, 0, 0, 0.9));
}
```

### Page Title (Заголовок страницы)

**Страницы**:

- `cart.html` - заголовок "ВАША КОРЗИНА"
- `modal-demo.html` - заголовок "Демо модальных окон"

**Размер**: 60px (корзина), 50px (демо)

**Эффекты**:

- Pulse анимация с вращением (корзина: 3s, поворот на 180°)
- Pulse анимация (демо: 2s)
- Drop-shadow свечение (15px → 25px)
- Scale (1.0 → 1.1)

**CSS классы**:

```css
.page-title-icon {
  width: 60px;
  height: 60px;
  filter: drop-shadow(0 0 15px rgba(255, 0, 0, 0.8));
  animation: pageIconPulse 3s ease-in-out infinite;
}

@keyframes pageIconPulse {
  0%,
  100% {
    transform: scale(1) rotate(0deg);
    filter: drop-shadow(0 0 15px rgba(255, 0, 0, 0.8));
  }
  50% {
    transform: scale(1.1) rotate(180deg);
    filter: drop-shadow(0 0 25px rgba(255, 0, 0, 1));
  }
}
```

### Footer (Футер)

**Страницы**:

- `index.html`
- `game-detail.html`

**Размер**: 32x32px

**CSS классы**:

```css
.footer-logo-svg {
  width: 32px;
  height: 32px;
  filter: drop-shadow(0 0 6px rgba(255, 0, 0, 0.5));
}
```

### Admin Login (Страница входа админа)

**Страницы**:

- `admin/login.html`

**Размер**: 80x80px

**Эффекты**:

- Pulse анимация (пульсация)
- Drop-shadow свечение (15px → 25px)
- Scale (1.0 → 1.05)
- Infinite loop, 2s duration

**CSS классы**:

```css
.login-logo {
  width: 80px;
  height: 80px;
  filter: drop-shadow(0 0 15px rgba(255, 0, 0, 0.8));
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%,
  100% {
    transform: scale(1);
    filter: drop-shadow(0 0 15px rgba(255, 0, 0, 0.8));
  }
  50% {
    transform: scale(1.05);
    filter: drop-shadow(0 0 25px rgba(255, 0, 0, 1));
  }
}
```

## 🔧 Изменения в коде

### HTML структура

**Было**:

```html
<div class="header-logo">
  <h1 class="logo-text">⚛️ АТОМНАЯ ЛАВКА</h1>
</div>
```

**Стало**:

```html
<div class="header-logo">
  <a href="index.html" class="logo-link">
    <img src="assets/images/logo.svg" alt="Атомная Лавка" class="logo-svg" />
    <h1 class="logo-text">АТОМНАЯ ЛАВКА</h1>
  </a>
</div>
```

### CSS стили

**Обновленные файлы**:

- `atomic/src/styles/style.css` - основные стили
- `atomic/src/admin/login.html` - встроенные стили для admin login

**Новые классы**:

- `.logo-link` - обертка для логотипа с hover эффектом
- `.logo-svg` - SVG логотип в header
- `.footer-logo-svg` - SVG логотип в footer
- `.login-logo` - SVG логотип на странице входа админа

## 🎯 Преимущества нового логотипа

### Визуальные

- ✅ **Более профессиональный вид**
- ✅ **Лучше соответствует стилю Atomic Heart**
- ✅ **Красный градиент с эффектом свечения**
- ✅ **Атомная структура вместо эмодзи**
- ✅ **Анимации при hover**

### Технические

- ✅ **Векторный формат (масштабируется без потери качества)**
- ✅ **Малый размер файла (~3KB)**
- ✅ **SVG фильтры для эффектов**
- ✅ **Легко кастомизировать цвета**
- ✅ **Поддержка всех браузеров**

### UX

- ✅ **Кликабельный логотип (ведет на главную)**
- ✅ **Плавные анимации**
- ✅ **Визуальная обратная связь при hover**
- ✅ **Pulse эффект на странице входа**

## 🎨 Кастомизация

### Изменить цвет градиента

В `logo.svg`:

```xml
<linearGradient id="atomicGradient" x1="0%" y1="0%" x2="100%" y2="100%">
  <stop offset="0%" style="stop-color:#ff0000;stop-opacity:1" />
  <stop offset="50%" style="stop-color:#cc0000;stop-opacity:1" />
  <stop offset="100%" style="stop-color:#990000;stop-opacity:1" />
</linearGradient>
```

### Изменить силу свечения

В `logo.svg`:

```xml
<!-- Обычное свечение -->
<filter id="glow">
  <feGaussianBlur stdDeviation="4" result="coloredBlur"/>
  ...
</filter>

<!-- Сильное свечение -->
<filter id="strongGlow">
  <feGaussianBlur stdDeviation="6" result="coloredBlur"/>
  ...
</filter>
```

### Изменить размер в header

В `style.css`:

```css
.header-logo .logo-svg {
  width: 40px; /* Изменить размер */
  height: 40px;
}
```

## 📱 Адаптивность

Логотип адаптирован для всех размеров экранов:

- **Desktop**: полный размер с анимациями
- **Tablet**: немного меньший размер
- **Mobile**: оптимизированный размер для маленьких экранов

## 🧪 Тестирование

### Проверка

1. ✅ Логотип отображается на всех страницах
2. ✅ Hover эффект работает в header
3. ✅ Pulse анимация работает на admin login
4. ✅ Клик по логотипу ведет на главную
5. ✅ SVG масштабируется без потери качества
6. ✅ Эффект свечения отображается корректно

### Совместимость браузеров

- ✅ Chrome/Edge (latest)
- ✅ Firefox (latest)
- ✅ Safari (latest)
- ✅ Opera (latest)

## 📂 Измененные файлы

### SVG

- `atomic/src/assets/images/logo.svg` - новый SVG логотип

### HTML

- `atomic/src/index.html` - header + footer
- `atomic/src/cart.html` - header + page title с логотипом
- `atomic/src/game-detail.html` - header + footer
- `atomic/src/login.html` - header
- `atomic/src/register.html` - header
- `atomic/src/admin/admin.html` - header
- `atomic/src/admin/login.html` - login page logo
- `atomic/src/modal-demo.html` - page title с логотипом

### CSS

- `atomic/src/styles/style.css` - новые стили для логотипа в header и footer
- `atomic/src/styles/cart.css` - новые стили для логотипа в заголовке корзины

## ✨ Результат

Логотип теперь:

- 🎨 Полностью соответствует стилю Atomic Heart
- ⚡ Имеет красивые эффекты свечения
- 🔗 Кликабельный и ведет на главную
- 📱 Адаптивный для всех устройств
- 🎭 Анимированный и интерактивный

---

**Статус: ✅ Реализовано**
**Дата: 25.10.2024**

# 🎯 Модульный Header Component

## 📋 Обзор

Header вынесен в отдельный компонент для единообразия на всех страницах и предотвращения дублирования кода.

## 🎨 Проблема, которую решает

**До:**

- Дублирование header на каждой странице (index.html, search.html, cart.html, game-detail.html и т.д.)
- Разные шрифты и стили на разных страницах
- Сложность обновления - нужно менять header на всех страницах
- Риск рассинхронизации

**После:**

- Единый источник правды для header
- Одинаковые стили на всех страницах
- Простое обновление - редактируем один файл
- Гарантированная синхронизация

## 📁 Структура

### Файлы компонента

```
atomic/src/
├── components/
│   └── header.html          # HTML шаблон header
├── scripts/
│   └── header.js            # Логика загрузки header
└── [страницы].html          # Страницы с placeholder'ом
```

### components/header.html

Содержит полный HTML header со всеми элементами:

- Логотип
- Навигация (Каталог, Корзина, Админ-панель)
- Кнопка поиска
- Блок авторизации (Войти/Регистрация или профиль)

```html
<header class="header">
  <div class="container">
    <div class="header-logo">...</div>
    <nav class="nav">...</nav>
    <div class="header-search">...</div>
    <div class="user-actions">...</div>
  </div>
</header>
```

### scripts/header.js

JavaScript модуль, который:

1. Загружает `header.html` через `fetch()`
2. Вставляет HTML в `#header-placeholder`
3. Корректирует пути для админ-панели
4. Устанавливает активную страницу
5. Обновляет счетчик корзины
6. Инициализирует обработчик кнопки поиска

## 🚀 Использование

### В HTML страницах

Вместо полного header используется placeholder:

```html
<!DOCTYPE html>
<html lang="ru">
  <head>
    <!-- head содержимое -->
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700;900&family=Russo+One&display=swap"
      rel="stylesheet"
    />
    <link rel="stylesheet" href="styles/style.css" />
  </head>
  <body>
    <!-- Header Placeholder -->
    <div id="header-placeholder"></div>

    <!-- Остальной контент страницы -->
    <main>...</main>

    <!-- JavaScript - header.js ПЕРВЫМ! -->
    <script src="scripts/header.js"></script>
    <script src="scripts/auth.js"></script>
    <!-- другие скрипты -->
  </body>
</html>
```

**Важно:**

- `header.js` должен загружаться ПЕРВЫМ среди всех скриптов!
- Используйте шрифты `Orbitron` и `Russo One` (не `Inter`!)

### Страницы, использующие компонент

- ✅ `index.html` - главная страница
- ✅ `search.html` - страница поиска
- ✅ `cart.html` - корзина
- ✅ `game-detail.html` - детальная страница игры
- ✅ `login.html` - страница входа (если есть header)
- ✅ `register.html` - страница регистрации (если есть header)

### Админ-панель

Для страниц в папке `admin/` пути к ресурсам автоматически корректируются:

```javascript
// header.js автоматически добавляет "../" к путям
src="assets/images/logo.svg"  →  src="../assets/images/logo.svg"
href="index.html"              →  href="../index.html"
```

## 🔧 Технические детали

### Загрузка header

```javascript
async function loadHeader() {
  const headerPlaceholder = document.getElementById("header-placeholder");

  // Определяем путь в зависимости от текущей страницы
  const isAdminPage = window.location.pathname.includes("/admin/");
  const headerPath = isAdminPage
    ? "../components/header.html"
    : "components/header.html";

  // Загружаем HTML
  const response = await fetch(headerPath);
  const html = await response.text();
  headerPlaceholder.innerHTML = html;

  // Пост-обработка
  if (isAdminPage) adjustLinksForAdmin();
  setActivePage();
  updateCartCount();
  initSearchButton();
}
```

### Установка активной страницы

Автоматически определяет текущую страницу и добавляет класс `.active`:

```javascript
function setActivePage() {
  const currentPage = window.location.pathname.split("/").pop();
  const navLinks = document.querySelectorAll(".nav-link[data-page]");

  navLinks.forEach((link) => {
    const page = link.getAttribute("data-page");
    if (
      (page === "index" && currentPage === "index.html") ||
      (page === "cart" && currentPage === "cart.html") ||
      (page === "search" && currentPage === "search.html")
    ) {
      link.classList.add("active");
    }
  });
}
```

### Обновление счетчика корзины

Читает данные из `localStorage` и обновляет счетчик:

```javascript
function updateCartCount() {
  const cart = JSON.parse(localStorage.getItem("cart") || "[]");
  const totalItems = cart.reduce((sum, item) => sum + (item.quantity || 1), 0);

  const cartCountElement = document.getElementById("cart-count");
  if (cartCountElement) {
    cartCountElement.textContent = totalItems;
  }
}
```

### Глобальная функция обновления

Другие скрипты могут обновить счетчик:

```javascript
// Вызов из catalog.js, cart.js и т.д.
if (typeof window.updateHeaderCartCount === "function") {
  window.updateHeaderCartCount();
}
```

## 📊 Последовательность загрузки

```
1. Браузер парсит HTML
2. Находит <div id="header-placeholder"></div>
3. Загружает header.js
4. header.js выполняется:
   ├─ Ожидает DOMContentLoaded (если нужно)
   ├─ Делает fetch('components/header.html')
   ├─ Вставляет HTML в placeholder
   ├─ Корректирует пути (если админ-панель)
   ├─ Устанавливает активную страницу
   ├─ Обновляет счетчик корзины
   └─ Инициализирует кнопку поиска
5. Остальные скрипты могут работать с header
```

## 🎯 Преимущества

### 1. Единый источник правды

- Один файл `header.html` для всех страниц
- Изменения автоматически применяются везде
- Нет риска рассинхронизации

### 2. Легкость обновления

```diff
# Было: редактировать 5+ файлов
- index.html
- search.html
- cart.html
- game-detail.html
- login.html

# Стало: редактировать 1 файл
+ components/header.html
```

### 3. Одинаковые стили

- Одинаковый HTML → одинаковые стили
- Нет проблем с разными шрифтами
- Гарантированное единообразие

### 4. Меньше кода

```
До:  ~50 строк header × 5 страниц = 250 строк
После: ~50 строк header + ~150 строк header.js = 200 строк
Экономия: 50 строк + легкость поддержки
```

### 5. Автоматические обновления

- Счетчик корзины обновляется автоматически
- Активная страница определяется автоматически
- Пути корректируются автоматически

## 🚨 Обработка ошибок

### Fallback при ошибке загрузки

Если `header.html` не загрузился, показывается базовый header:

```javascript
catch (error) {
  console.error("[Header] Ошибка загрузки:", error);
  headerPlaceholder.innerHTML = `
    <header class="header">
      <div class="container">
        <div class="header-logo">
          <a href="index.html">
            <h1 class="logo-text">АТОМНАЯ ЛАВКА</h1>
          </a>
        </div>
      </div>
    </header>
  `;
}
```

### Проверка существования placeholder

```javascript
if (!headerPlaceholder) {
  console.warn("[Header] Placeholder не найден");
  return;
}
```

## 🔄 Миграция старых страниц

### Шаги миграции

1. **Проверить шрифты в `<head>`:**

```html
<!-- Должны быть эти шрифты -->
<link
  href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700;900&family=Russo+One&display=swap"
  rel="stylesheet"
/>

<!-- НЕ должно быть Inter! -->
```

2. **Заменить статический header:**

```html
<!-- Удалить -->
<header class="header">...весь header...</header>

<!-- Добавить -->
<div id="header-placeholder"></div>
```

3. **Добавить header.js ПЕРВЫМ:**

```html
<script src="scripts/header.js"></script>
<script src="scripts/auth.js"></script>
<!-- остальные скрипты -->
```

4. **Проверить работу:**

- Открыть страницу
- Проверить, что header загрузился
- Проверить активную страницу
- Проверить счетчик корзины
- Проверить, что шрифты применяются корректно

## 📝 API

### Глобальные функции

```javascript
// Обновить счетчик корзины в header
window.updateHeaderCartCount();
```

### Внутренние функции (вызываются автоматически)

```javascript
// Инициализация кнопки поиска (вызывается после загрузки header)
initSearchButton();
```

### Data-атрибуты

```html
<!-- Для определения активной страницы -->
<a href="index.html" class="nav-link" data-page="index">Каталог</a>
<a href="cart.html" class="nav-link" data-page="cart">Корзина</a>
<a href="search.html" class="nav-link" data-page="search">Поиск</a>
```

## 🔧 Настройка

### Изменение стилей header

Редактируйте `styles/style.css`:

```css
.header {
  ...;
}
.header-logo {
  ...;
}
.nav-link {
  ...;
}
/* и т.д. */
```

Стили применятся ко всем страницам автоматически.

### Добавление новых ссылок

Редактируйте `components/header.html`:

```html
<nav class="nav">
  <a href="index.html" class="nav-link" data-page="index">Каталог</a>
  <a href="search.html" class="nav-link" data-page="search">Поиск</a>
  <a href="new-page.html" class="nav-link" data-page="new">Новая страница</a>
  <!-- добавить новую ссылку -->
</nav>
```

## ✅ Чеклист проверки

- [ ] Header загружается на всех страницах
- [ ] Логотип отображается корректно
- [ ] Навигация работает
- [ ] Активная страница подсвечивается
- [ ] Кнопка поиска работает
- [ ] Счетчик корзины отображается
- [ ] Счетчик обновляется при добавлении в корзину
- [ ] Блок авторизации работает
- [ ] На админ-панели пути корректны
- [ ] **Шрифты Orbitron и Russo One подключены (не Inter!)**

## 🎓 Будущие улучшения

- [ ] Кэширование header в sessionStorage для быстрой загрузки
- [ ] Skeleton/placeholder пока header загружается
- [ ] Service Worker для офлайн-доступа
- [ ] Preload header.html для ускорения
- [ ] Веб-компоненты (Custom Elements) для нативной поддержки

---

**Статус: ✅ Реализовано**  
**Дата: 25.10.2024**

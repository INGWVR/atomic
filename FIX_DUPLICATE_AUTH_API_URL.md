# 🐛 Исправление: Дублирование AUTH_API_URL

## Проблема

JavaScript ошибка:

```
Uncaught SyntaxError: Identifier 'AUTH_API_URL' has already been declared (at auth-forms.js:1:1)
```

## Причина

Переменная `AUTH_API_URL` была объявлена в **двух файлах**:

1. `src/scripts/auth.js` (строка 7)
2. `src/scripts/auth-forms.js` (строка 7)

На страницах `login.html` и `register.html` подключаются **оба файла**:

```html
<script src="scripts/auth.js"></script>
<script src="scripts/auth-forms.js"></script>
```

Это создает конфликт объявления переменной.

## ✅ Решение

### Убрали дублирование

**Файл**: `src/scripts/auth-forms.js`

```javascript
// Было:
const AUTH_API_URL = "/api/v1/auth";

// Стало:
// AUTH_API_URL объявлена в auth.js
```

### Логика разделения

- **`auth.js`** - общие функции авторизации (проверка токена, выход)
- **`auth-forms.js`** - специфичные для форм (обработка submit)

`auth.js` загружается первым, поэтому `AUTH_API_URL` доступна в `auth-forms.js`.

## 📊 Структура файлов

### auth.js (общие функции)

```javascript
const AUTH_API_URL = "/api/v1/auth";  // ← Единственное объявление

function checkAuth() { ... }
function logout() { ... }
function setupLogoutButton() { ... }
```

### auth-forms.js (формы)

```javascript
// AUTH_API_URL объявлена в auth.js  // ← Комментарий

function handleLogin() { ... }        // Использует AUTH_API_URL
function handleRegistration() { ... } // Использует AUTH_API_URL
```

## 🚀 Развертывание

### 1️⃣ Загрузите файл через SFTP

```
src/scripts/auth-forms.js  ← убрано дублирование
```

### 2️⃣ Очистите кэш браузера

- **Ctrl+F5** (жесткое обновление)
- Или **F12 → Network → Disable cache**

### 3️⃣ Протестируйте

1. **Откройте** `login.html`
2. **Откройте** `register.html`
3. **Проверьте** консоль браузера (F12)

**Ожидаемый результат**: Нет ошибок `SyntaxError`

## 🔍 Проверка

### В консоли браузера должно быть:

**❌ Было**:

```
Uncaught SyntaxError: Identifier 'AUTH_API_URL' has already been declared
```

**✅ Стало**:

```
🔐 Инициализация форм авторизации...
🔐 Проверка авторизации...
```

## 📋 Файлы изменены

1. ✅ `src/scripts/auth-forms.js` - убрано дублирование `AUTH_API_URL`
2. ✅ `FIX_DUPLICATE_AUTH_API_URL.md` - документация (этот файл)

## Готово! 🎉

Теперь:

- ✅ **Нет дублирования** переменных
- ✅ **Правильное разделение** функций
- ✅ **Работают** формы входа и регистрации
- ✅ **Нет ошибок** в консоли

**Формы авторизации должны работать без ошибок!** 🚀

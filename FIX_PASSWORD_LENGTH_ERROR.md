# 🔧 Исправление ошибки длины пароля при регистрации

## ❌ Проблема

При регистрации пользователя с длинным паролем возникала ошибка:

```json
{
  "error": "CONFLICT",
  "message": "password cannot be longer than 72 bytes, truncate manually if necessary (e.g. my_password[:72])"
}
```

---

## 🔍 Причина

**bcrypt** (библиотека для хеширования паролей) имеет **ограничение в 72 байта** на длину пароля. Это техническое ограничение алгоритма bcrypt.

### Почему 72 байта?

- bcrypt внутренне использует Blowfish алгоритм
- Blowfish имеет максимальную длину ключа 72 байта
- Если пароль длиннее, bcrypt выдает ошибку

### Проблема в коде:

В `services/auth/security.py` была попытка обрезать пароль, но она работала некорректно:

```python
# ❌ НЕПРАВИЛЬНО - обрезка происходит неправильно
if len(password.encode('utf-8')) > 72:
    password = password.encode('utf-8')[:72].decode('utf-8', errors='ignore')
```

Проблема в том, что `decode` с `errors='ignore'` может привести к непредсказуемым результатам.

---

## ✅ Решение

Добавлена **валидация на всех уровнях** приложения:

### 1. **Backend - Security Layer** (`services/auth/security.py`)

#### Функция `get_password_hash()`:

```python
def get_password_hash(password: str) -> str:
    """
    Хеширование пароля с использованием bcrypt.

    Args:
        password: Исходный пароль

    Returns:
        str: Хешированный пароль

    Raises:
        ValueError: Если пароль слишком длинный
    """
    # bcrypt имеет ограничение в 72 байта
    password_bytes = password.encode('utf-8')
    if len(password_bytes) > 72:
        raise ValueError("Пароль не может быть длиннее 72 символов")

    return pwd_context.hash(password)
```

**Изменения:**

- ✅ Вместо обрезки - выбрасывается `ValueError`
- ✅ Понятное сообщение об ошибке
- ✅ Проверка на уровне байтов (не символов)

---

### 1.5. **Backend - Auth Service Layer** (`shared_services/auth_service.py`)

#### Метод `register_user()`:

```python
# Хешируем пароль
try:
    hashed_password = get_password_hash(password)
except ValueError as e:
    # Ошибка валидации пароля (например, слишком длинный)
    # Пробрасываем как RuntimeError для отличия от конфликта email
    raise RuntimeError(str(e))
```

**Важно:**

- ✅ `ValueError` от `get_password_hash()` преобразуется в `RuntimeError`
- ✅ Это позволяет отличить ошибку валидации пароля от конфликта email
- ✅ В `app.py` `RuntimeError` обрабатывается с кодом `400 BAD_REQUEST`

#### Функция `verify_password()`:

```python
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Проверка пароля с хешем.

    Args:
        plain_password: Исходный пароль
        hashed_password: Хешированный пароль

    Returns:
        bool: True если пароль совпадает, False иначе
    """
    # bcrypt имеет ограничение в 72 байта - обрезаем если нужно для обратной совместимости
    password_bytes = plain_password.encode('utf-8')
    if len(password_bytes) > 72:
        # При проверке обрезаем для совместимости со старыми паролями
        plain_password = password_bytes[:72].decode('utf-8', errors='ignore')

    return pwd_context.verify(plain_password, hashed_password)
```

**Примечание:** В `verify_password` оставлена обрезка для **обратной совместимости** со старыми паролями, которые могли быть созданы с обрезкой.

---

### 2. **Backend - API Layer** (`app.py`)

Добавлена валидация в эндпоинт `/api/v1/auth/register`:

```python
# Валидация пароля
if not password or len(password) < 6:
    return jsonify({
        "error": "BAD_REQUEST",
        "message": "Пароль должен содержать минимум 6 символов"
    }), 400

# ✅ НОВАЯ ВАЛИДАЦИЯ: Проверка максимальной длины пароля (bcrypt ограничение)
if len(password.encode('utf-8')) > 72:
    return jsonify({
        "error": "BAD_REQUEST",
        "message": "Пароль слишком длинный (максимум 72 байта)"
    }), 400
```

**Обработка исключений:**

```python
except ValueError as e:
    # ValueError = пользователь с таким email уже существует
    return jsonify({
        "error": "CONFLICT",
        "message": str(e)
    }), 409

except RuntimeError as e:
    error_msg = str(e)
    # RuntimeError может быть либо валидацией пароля, либо недоступностью сервиса
    if "Security модуль недоступен" in error_msg:
        return jsonify({
            "error": "SERVICE_UNAVAILABLE",
            "message": error_msg
        }), 503
    else:
        # Ошибка валидации пароля (слишком длинный и т.д.)
        return jsonify({
            "error": "BAD_REQUEST",
            "message": error_msg
        }), 400
```

**Результат:**

- ✅ `ValueError` → `409 CONFLICT` (пользователь уже существует)
- ✅ `RuntimeError` (валидация пароля) → `400 BAD_REQUEST`
- ✅ `RuntimeError` (модуль недоступен) → `503 SERVICE_UNAVAILABLE`
- ✅ Правильная категоризация ошибок

---

### 3. **Frontend - JavaScript** (`src/scripts/auth-forms.js`)

Добавлена валидация в функцию `handleRegistration()`:

```javascript
if (password.length < 6) {
  showError("Пароль должен содержать минимум 6 символов");
  return;
}

// ✅ НОВАЯ ВАЛИДАЦИЯ: Проверка максимальной длины пароля (bcrypt ограничение)
const passwordBytes = new TextEncoder().encode(password).length;
if (passwordBytes > 72) {
  showError(
    "Пароль слишком длинный (максимум 72 байта). Используйте более короткий пароль"
  );
  return;
}

if (password !== passwordConfirm) {
  showError("Пароли не совпадают");
  return;
}
```

**Преимущества:**

- ✅ Проверка на стороне клиента **до отправки** запроса
- ✅ Экономия трафика
- ✅ Мгновенная обратная связь пользователю

---

### 4. **Frontend - HTML** (`src/register.html`)

Добавлен атрибут `maxlength="72"` к полям ввода пароля:

**Было:**

```html
<input
  type="password"
  id="password"
  name="password"
  required
  placeholder="Минимум 6 символов"
  autocomplete="new-password"
  minlength="6"
/>
<small class="form-hint"> Минимум 6 символов, используйте буквы и цифры </small>
```

**Стало:**

```html
<input
  type="password"
  id="password"
  name="password"
  required
  placeholder="Минимум 6 символов"
  autocomplete="new-password"
  minlength="6"
  maxlength="72"
/>
<small class="form-hint">
  От 6 до 72 символов, используйте буквы и цифры
</small>
```

**Результат:**

- ✅ Пользователь **физически не может** ввести пароль длиннее 72 символов
- ✅ Обновлена подсказка: "От 6 до 72 символов"
- ✅ Применено к обоим полям: `password` и `password-confirm`

---

## 🎯 Многоуровневая защита

```
┌─────────────────────────────────────────────────────────┐
│             1. HTML (maxlength="72")                    │
│  Пользователь не может ввести > 72 символов            │
└───────────────────┬─────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────────────┐
│        2. JavaScript Validation (auth-forms.js)         │
│  Проверка длины в байтах перед отправкой               │
│  passwordBytes > 72 → showError()                       │
└───────────────────┬─────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────────────┐
│         3. Flask API Validation (app.py)                │
│  Проверка на сервере перед хешированием                 │
│  password.encode('utf-8') > 72 → 400 BAD_REQUEST        │
└───────────────────┬─────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────────────┐
│    4. Auth Service Layer (auth_service.py)              │
│  Вызов get_password_hash()                              │
│  ValueError → RuntimeError (для правильной обработки)   │
└───────────────────┬─────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────────────┐
│   5. Security Layer (services/auth/security.py)         │
│  Финальная проверка перед bcrypt.hash()                 │
│  password_bytes > 72 → ValueError                       │
└─────────────────────────────────────────────────────────┘
```

---

## 📊 Примеры

### ✅ Валидный пароль (70 символов):

```
MyS3cur3P@ssw0rd!WithNumbers123AndSpecialCharsLikeThis&That$More...
```

- Длина: 70 символов
- Байты: 70 байтов (латиница)
- ✅ **Принимается**

### ❌ Невалидный пароль (73 символа):

```
MyS3cur3P@ssw0rd!WithNumbers123AndSpecialCharsLikeThis&That$MoreChar...
```

- Длина: 73 символа
- Байты: 73 байта
- ❌ **Отклоняется**

### ⚠️ Внимание: UTF-8 символы

```
Пароль123
```

- Длина: 9 символов
- Байты: 15 байтов (кириллица = 2 байта на символ)
- Проверка ведется по **байтам**, а не символам!

---

## 🧪 Тестирование

### 1. Попытка зарегистрироваться с коротким паролем:

```bash
POST /api/v1/auth/register
{
  "email": "test@example.com",
  "password": "12345"
}
```

**Ответ:**

```json
{
  "error": "BAD_REQUEST",
  "message": "Пароль должен содержать минимум 6 символов"
}
```

### 2. Попытка зарегистрироваться с длинным паролем:

```bash
POST /api/v1/auth/register
{
  "email": "test@example.com",
  "password": "VeryLongPasswordThatExceedsTheMaximumLengthOf72BytesForBcryptHashingAlgorithm"
}
```

**Ответ:**

```json
{
  "error": "BAD_REQUEST",
  "message": "Пароль слишком длинный (максимум 72 байта)"
}
```

### 3. Успешная регистрация:

```bash
POST /api/v1/auth/register
{
  "email": "test@example.com",
  "password": "MyS3cur3P@ssw0rd!"
}
```

**Ответ:**

```json
{
  "id": 1,
  "email": "test@example.com",
  "created_at": "2025-10-28T12:00:00",
  "message": "Пользователь успешно зарегистрирован"
}
```

---

## ✅ Файлы изменены:

1. ✅ `services/auth/security.py`

   - Обновлена `get_password_hash()` - выбрасывает `ValueError` при превышении лимита
   - Обновлена `verify_password()` - обрезает для обратной совместимости

2. ✅ `shared_services/auth_service.py` ⭐ **ВАЖНО**

   - Добавлена обработка `ValueError` от `get_password_hash()`
   - Преобразование в `RuntimeError` для правильной категоризации ошибок
   - Позволяет отличить ошибку валидации пароля от конфликта email

3. ✅ `app.py`

   - Добавлена валидация в `/api/v1/auth/register`
   - Проверка на максимальную длину пароля в байтах
   - Улучшена обработка `RuntimeError` - различает валидацию и недоступность сервиса

4. ✅ `src/scripts/auth-forms.js`

   - Добавлена валидация в `handleRegistration()`
   - Проверка длины пароля в байтах через `TextEncoder`

5. ✅ `src/register.html`
   - Добавлен атрибут `maxlength="72"` к полям пароля
   - Обновлена подсказка: "От 6 до 72 символов"

---

## 📝 Рекомендации

### Для пользователей:

- ✅ Используйте пароли длиной **от 6 до 72 символов**
- ✅ Используйте комбинацию букв, цифр и спецсимволов
- ✅ Избегайте очень длинных паролей (> 50 символов)

### Для разработчиков:

- ✅ bcrypt - надежный алгоритм, 72 байта достаточно
- ✅ Для паролей > 72 байт можно использовать двойное хеширование:
  ```python
  # Сначала SHA256, потом bcrypt
  import hashlib
  hashed = hashlib.sha256(password.encode()).hexdigest()
  bcrypt_hash = bcrypt.hash(hashed)
  ```
- ✅ Но для большинства приложений 72 байта **более чем достаточно**

---

## 🔒 Безопасность

- ✅ bcrypt с 12 раундами (настроено в `pwd_context`)
- ✅ Валидация на всех уровнях
- ✅ Понятные сообщения об ошибках (не раскрывают техническую информацию)
- ✅ Обратная совместимость с существующими паролями

---

**Дата исправления:** 28 октября 2025  
**Статус:** ✅ Исправлено

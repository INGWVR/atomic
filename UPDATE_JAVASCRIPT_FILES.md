# Обновление JavaScript файлов для Flask приложения

## Проблема

JavaScript файлы все еще используют старые URL для микросервисов:

```
GET http://localhost:8000/api/v1/games/featured?limit=4 net::ERR_CONNECTION_REFUSED
GET http://localhost:8004/api/v1/recommendations/top-featured net::ERR_CONNECTION_REFUSED
```

## Решение

Обновил все JavaScript файлы для использования относительных путей Flask приложения.

## Обновленные файлы

### 1. `src/scripts/catalog.js`

```javascript
// Было:
const API_BASE_URL = "http://localhost:8000";
const RECOMMENDER_API_URL = "http://localhost:8004";

// Стало:
const API_BASE_URL = "";
const RECOMMENDER_API_URL = "";
```

### 2. `src/scripts/game-detail.js`

```javascript
// Было:
const API_BASE_URL = "http://localhost:8000";
const RECOMMENDER_API_URL = "http://localhost:8004";

// Стало:
const API_BASE_URL = "";
const RECOMMENDER_API_URL = "";
```

### 3. `src/scripts/search.js`

```javascript
// Было:
const CATALOG_API_URL = "http://localhost:8000/api/v1";

// Стало:
const CATALOG_API_URL = "/api/v1";
```

### 4. `src/scripts/cart.js`

```javascript
// Было:
const CART_API_URL = "http://localhost:8001/api/v1/cart/calculate";
const ORDERS_API_URL = "http://localhost:8002/api/v1/orders";

// Стало:
const CART_API_URL = "/api/v1/cart/calculate";
const ORDERS_API_URL = "/api/v1/orders";
```

### 5. `src/scripts/auth-forms.js`

```javascript
// Было:
const AUTH_API_URL = "http://localhost:8003";

// Стало:
const AUTH_API_URL = "";
```

### 6. `src/scripts/auth.js`

```javascript
// Было:
const AUTH_API_URL = "http://localhost:8003";

// Стало:
const AUTH_API_URL = "";
```

## Дополнительные изменения в Flask

### Добавлен роут для компонентов

```python
@app.route('/components/<path:filename>')
def serve_component(filename):
    """Обслуживание компонентов HTML."""
    return send_from_directory(os.path.join('src', 'components'), filename)
```

Это решает проблему с загрузкой `header.html`:

```
GET http://ingwvrvs.beget.tech/components/header.html 500 (Internal Server Error)
```

## Пошаговая инструкция

### 1. Загрузите обновленные файлы через SFTP

- `src/scripts/catalog.js`
- `src/scripts/game-detail.js`
- `src/scripts/search.js`
- `src/scripts/cart.js`
- `src/scripts/auth-forms.js`
- `src/scripts/auth.js`
- `app.py` (с новым роутом для компонентов)

### 2. Проверьте права доступа

```bash
chmod -R 644 src/scripts/
```

### 3. Очистите кэш браузера

- Нажмите Ctrl+F5
- Или откройте в режиме инкогнито

### 4. Проверьте работу

1. **Главная страница** - должны загружаться рекомендуемые игры
2. **Каталог** - должны загружаться игры
3. **Header** - должен загружаться без ошибок
4. **Поиск** - должен работать
5. **Корзина** - должна работать
6. **Авторизация** - должна работать

## Тестирование API

### Проверьте эндпоинты напрямую:

- `https://ingwvrvs.beget.tech/api/v1/games/featured?limit=4`
- `https://ingwvrvs.beget.tech/api/v1/games?page=1&page_size=12`
- `https://ingwvrvs.beget.tech/api/v1/recommendations/top-featured`
- `https://ingwvrvs.beget.tech/components/header.html`

Все должны возвращать JSON данные или HTML без ошибок 500.

## Отладка

### Проверьте консоль браузера

1. Откройте Developer Tools (F12)
2. Перейдите на вкладку Console
3. Обновите страницу
4. Проверьте, что нет ошибок подключения

### Проверьте Network

1. Перейдите на вкладку Network
2. Обновите страницу
3. Проверьте статус загрузки всех ресурсов
4. Убедитесь, что API запросы возвращают 200 OK

## Результат

После обновления всех файлов:

- ✅ API запросы будут работать через Flask
- ✅ Статические файлы будут загружаться правильно
- ✅ Компоненты будут загружаться без ошибок
- ✅ Все функции сайта будут работать

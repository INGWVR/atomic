# 🔧 Руководство по микросервисам - Атомная Лавка

Подробное описание всех микросервисов проекта "Атомная Лавка".

## 📋 Обзор микросервисов

Проект состоит из 4 основных микросервисов:

| Сервис       | Порт | Статус | API Docs                   |
| ------------ | ---- | ------ | -------------------------- |
| **Catalog**  | 8000 | ✅     | http://localhost:8000/docs |
| **Cart**     | 8001 | ✅     | http://localhost:8001/docs |
| **Orders**   | 8002 | ✅     | http://localhost:8002/docs |
| **Auth**     | 8003 | ✅     | http://localhost:8003/docs |
| **Frontend** | 8080 | ✅     | http://localhost:8080      |

---

## 🎮 1. Catalog Service (Порт 8000)

### Назначение

Управление каталогом игр, разработчиками, жанрами и платформами.

### Основные эндпоинты

#### Игры

- `GET /api/v1/games` - Получить список игр с фильтрацией и пагинацией
- `GET /api/v1/games/{game_id}` - Получить детальную информацию об игре
- `GET /api/v1/games/featured` - Получить рекомендуемые игры
- `POST /api/v1/games` - Создать новую игру (админ)
- `PUT /api/v1/games/{game_id}` - Обновить игру (админ)
- `DELETE /api/v1/games/{game_id}` - Удалить игру (админ)

#### Разработчики

- `GET /api/v1/developers` - Список разработчиков
- `POST /api/v1/developers` - Создать разработчика

#### Жанры и Платформы

- `GET /api/v1/genres` - Список жанров
- `GET /api/v1/platforms` - Список платформ

### Пример запроса

```bash
curl http://localhost:8000/api/v1/games
```

### Технологии

- FastAPI
- SQLAlchemy
- MySQL
- Pydantic

---

## 🛒 2. Cart Service (Порт 8001)

### Назначение

Валидация корзины и расчет стоимости заказа.

### Основные эндпоинты

#### Расчет корзины

- `POST /api/v1/cart/calculate` - Рассчитать стоимость корзины

### Функционал

1. **Получает список игр с количеством**:

```json
{
  "items": [
    { "game_id": "uuid-1", "quantity": 1 },
    { "game_id": "uuid-2", "quantity": 2 }
  ]
}
```

2. **Запрашивает данные из Catalog Service**
3. **Возвращает валидированную корзину**:

```json
{
  "items": [
    {
      "game_id": "uuid-1",
      "title": "Atomic Heart",
      "price": 1999.0,
      "quantity": 1,
      "subtotal": 1999.0
    }
  ],
  "total_price": 1999.0,
  "total_items": 1
}
```

### Интеграция

- **Зависит от**: Catalog Service (8000)
- **Используется**: Orders Service (8002), Frontend

### Особенности

- Игнорирует недоступные игры (404)
- Параллельные запросы к каталогу
- Валидация количества (> 0)

### Пример запроса

```bash
curl -X POST http://localhost:8001/api/v1/cart/calculate \
  -H "Content-Type: application/json" \
  -d '{"items": [{"game_id": "game-uuid", "quantity": 1}]}'
```

---

## 📦 3. Orders Service (Порт 8002)

### Назначение

Создание и управление заказами игр.

### Основные эндпоинты

#### Заказы

- `POST /api/v1/orders` - Создать новый заказ
- `GET /api/v1/orders/{order_id}` - Получить заказ по ID
- `GET /api/v1/orders` - Получить список заказов

### Процесс создания заказа

1. **Получает "сырую" корзину от клиента**
2. **Валидирует через Cart Service**
3. **Создает заказ в БД (транзакция)**:
   - Order (общая информация)
   - OrderItems (позиции с зафиксированными ценами)
4. **Возвращает ID заказа**

### Пример создания заказа

```json
POST /api/v1/orders
{
  "items": [
    {"game_id": "uuid-1", "quantity": 1},
    {"game_id": "uuid-2", "quantity": 1}
  ]
}
```

### Ответ

```json
{
  "order": {
    "id": "order-uuid",
    "total_price": 3998.00,
    "status": "pending",
    "items_count": 2,
    "total_items_quantity": 2,
    "created_at": "2024-10-25T12:00:00",
    "order_items": [...]
  },
  "message": "Заказ order-uuid успешно создан ⚡"
}
```

### Интеграция

- **Зависит от**: Cart Service (8001)
- **Используется**: Frontend
- **Использует БД**: MySQL

### Особенности

- Фиксация цен на момент заказа
- Транзакционное создание
- Статусы заказов (pending, completed, cancelled)

---

## 🔐 4. Auth Service (Порт 8003)

### Назначение

Регистрация и авторизация пользователей.

### Основные эндпоинты

#### Аутентификация

- `POST /register` - Регистрация нового пользователя
- `POST /token` - Вход (получение JWT токена)
- `GET /me` - Информация о текущем пользователе

### Процесс авторизации

1. **Регистрация**:

```json
POST /register
{
  "email": "user@example.com",
  "password": "password123"
}
```

2. **Вход**:

```json
POST /token
{
  "email": "user@example.com",
  "password": "password123"
}
```

3. **Ответ с токеном**:

```json
{
  "access_token": "jwt-token-here",
  "token_type": "bearer"
}
```

### Безопасность

- JWT токены
- Bcrypt хеширование паролей
- Проверка email уникальности
- Минимальная длина пароля: 6 символов

---

## 🚀 Запуск всех сервисов

### Вариант 1: Автоматический запуск (PowerShell)

```powershell
cd atomic
.\start_all_services.ps1
```

### Вариант 2: Ручной запуск

```powershell
# Terminal 1 - Catalog Service
cd atomic
python run_catalog_service.py

# Terminal 2 - Cart Service
cd atomic
python run_cart_service.py

# Terminal 3 - Orders Service
cd atomic
python run_orders_service.py

# Terminal 4 - Auth Service
cd atomic
python run_auth_service.py

# Terminal 5 - Frontend
cd atomic
python start_frontend.py
```

### Порядок запуска (важно!)

1. **Catalog Service** (8000) - базовый сервис
2. **Cart Service** (8001) - зависит от Catalog
3. **Auth Service** (8003) - независимый
4. **Orders Service** (8002) - зависит от Cart
5. **Frontend** (8080) - последний

---

## 🔄 Взаимодействие сервисов

```
Frontend (8080)
    │
    ├──> Catalog Service (8000)
    │       └─> MySQL (games, developers, genres, platforms)
    │
    ├──> Auth Service (8003)
    │       └─> MySQL (users)
    │
    ├──> Cart Service (8001)
    │       └──> Catalog Service (8000)
    │
    └──> Orders Service (8002)
            ├──> Cart Service (8001)
            │       └──> Catalog Service (8000)
            └──> MySQL (orders, order_items)
```

---

## 🧪 Тестирование

### Health Check всех сервисов

```powershell
Invoke-RestMethod http://localhost:8000/health  # Catalog
Invoke-RestMethod http://localhost:8001/health  # Cart
Invoke-RestMethod http://localhost:8002/health  # Orders
Invoke-RestMethod http://localhost:8003/health  # Auth
```

### Тест создания заказа

1. Получить игру из каталога:

```powershell
$game = Invoke-RestMethod http://localhost:8000/api/v1/games | Select-Object -First 1
```

2. Рассчитать корзину:

```powershell
$cartRequest = @{
    items = @(
        @{ game_id = $game.id; quantity = 1 }
    )
} | ConvertTo-Json

$cart = Invoke-RestMethod -Method POST `
    -Uri http://localhost:8001/api/v1/cart/calculate `
    -Body $cartRequest `
    -ContentType "application/json"
```

3. Создать заказ:

```powershell
$order = Invoke-RestMethod -Method POST `
    -Uri http://localhost:8002/api/v1/orders `
    -Body $cartRequest `
    -ContentType "application/json"
```

---

## 📊 Мониторинг

### Доступные эндпоинты для мониторинга

- `GET /<service>/health` - Проверка работоспособности
- `GET /<service>/` - Информация о сервисе
- `GET /<service>/stats` - Статистика (Catalog)

### Swagger UI

Каждый сервис имеет интерактивную документацию:

- http://localhost:8000/docs (Catalog)
- http://localhost:8001/docs (Cart)
- http://localhost:8002/docs (Orders)
- http://localhost:8003/docs (Auth)

---

## 🔧 Конфигурация

### Переменные окружения (.env)

```env
# База данных
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/atomic_store

# JWT
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30

# URL сервисов
CATALOG_SERVICE_URL=http://localhost:8000
CART_SERVICE_URL=http://localhost:8001
ORDERS_SERVICE_URL=http://localhost:8002
AUTH_SERVICE_URL=http://localhost:8003
```

---

## 🐛 Устранение неполадок

### Сервис не запускается

1. Проверьте порт:

```powershell
netstat -ano | findstr :<PORT>
```

2. Проверьте БД:

```powershell
mysql -u root -p -e "SHOW DATABASES;"
```

3. Проверьте зависимости:

```powershell
pip list | findstr fastapi
```

### Ошибка подключения между сервисами

1. Проверьте, что все сервисы запущены
2. Проверьте firewall
3. Проверьте URL в конфигурации

---

**Сделано с ⚡ в стиле Atomic Heart**

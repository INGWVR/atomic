# Атомная Лавка - Магазин игровых ключей

Современный интернет-магазин игровых ключей с микросервисной архитектурой на FastAPI. Платформа для покупки ключей игр на различные платформы: PC, XBOX, PlayStation, Nintendo Switch.

## 🎮 Особенности

- **🤖 AI-Рекомендации** - ТОП-4 игры на главной странице выбираются искусственным интеллектом
- **🎯 AI-Генерация описаний** - Автоматическое создание описаний игр через админ-панель
- **💬 AI Steam отзывы** - Генерация реалистичных популярных отзывов Steam для каждой игры (НОВОЕ)
- **Полнотекстовый поиск** - Быстрый поиск по названию, разработчику и описанию с фильтрами
- **Мультиплатформенность** - Поддержка PC, XBOX, PlayStation, Nintendo Switch
- **Рекомендательная система** - AI-powered рекомендации на основе Steam отзывов
- **Микросервисная архитектура** - Масштабируемая архитектура с независимыми сервисами
- **Современный UI** - Стилистика в духе игры Atomic Heart с кастомными SVG иконками и эффектами свечения
- **Кастомные модальные окна** - Красивые диалоговые окна вместо стандартных alert/confirm
- **SVG иконки** - 13 уникальных стилизованных SVG иконок (12 цветных + 1 белая версия для красных кнопок)
- **Атомный placeholder** - Логотип сайта используется как красивый placeholder для игр без обложки

## 🚀 Технологический стек

### Backend (Микросервисы)

- **Python 3.12+** - основной язык
- **FastAPI** - современный веб-фреймворк для API
- **SQLAlchemy** - ORM для работы с базой данных
- **MySQL** - база данных с драйвером pymysql
- **Uvicorn** - ASGI сервер
- **Pydantic** - валидация данных
- **httpx** - HTTP клиент для межсервисного взаимодействия

### Фронтенд

- **HTML5** - семантическая разметка
- **CSS3** - современные стили с Flexbox и Grid
- **JavaScript (ES6+)** - интерактивность и функциональность

## 🏗️ Архитектура микросервисов

Проект построен на основе микросервисной архитектуры с основными сервисами:

| Сервис              | Порт | Описание                                   | Статус   |
| ------------------- | ---- | ------------------------------------------ | -------- |
| **Каталог**         | 8000 | Управление играми, разработчиками, жанрами | ✅ Готов |
| **Аутентификация**  | 8003 | Регистрация и авторизация пользователей    | ✅ Готов |
| **Корзина**         | 8001 | Валидация игр и расчет стоимости           | ✅ Готов |
| **Заказы**          | 8002 | Создание и управление заказами игр         | ✅ Готов |
| **AI Рекомендации** | 8004 | AI-рекомендации, описания и Steam отзывы   | ✅ Готов |
| **Prompts Manager** | 8006 | Управление промптами для AI-сервисов       | ✅ Готов |

## 📁 Структура проекта

```
atomic/
├── services/               # Микросервисы
│   ├── catalog/           # Сервис каталога (порт 8000)
│   │   ├── main.py        # FastAPI приложение
│   │   ├── service.py     # Бизнес-логика
│   │   ├── schemas.py     # Pydantic схемы
│   │   └── dependencies.py
│   └── auth/              # Сервис аутентификации (порт 8003)
│       ├── main.py        # FastAPI приложение
│       └── security.py    # JWT и хеширование паролей
├── database/              # Общая база данных
│   ├── models.py          # SQLAlchemy модели (DDD подход)
│   └── database.py        # Подключение к БД и конфигурация
├── src/                   # Фронтенд
│   ├── index.html         # Каталог игр
│   ├── search.html        # Страница поиска
│   ├── game-detail.html   # Детальная информация об игре
│   ├── styles/style.css   # Стили в стиле Atomic Heart
│   └── scripts/           # JavaScript модули
│       ├── catalog.js     # Логика каталога
│       ├── search.js      # Логика поиска
│       └── game-detail.js # Детальная информация
├── requirements.txt       # Python зависимости
├── .env.example          # Пример файла окружения
└── populate_database.py  # Скрипт наполнения БД
```

## 🚀 Быстрый старт

### Предварительные требования

- Python 3.12+
- MySQL 8.0+
- Virtual environment (рекомендуется)

### Установка

1. **Клонируйте репозиторий**

   ```powershell
   git clone https://github.com/your-repo/atomic.git
   cd atomic
   ```

2. **Создайте виртуальное окружение**

   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Установите зависимости**

   ```powershell
   pip install -r requirements.txt
   ```

4. **Настройте переменные окружения**

   ```powershell
   # Скопируйте файл примера
   Copy-Item .env.example .env

   # Откройте .env и установите все обязательные переменные:
   notepad .env
   ```

   **Обязательные переменные:**

   - **DATABASE_URL** - URL подключения к MySQL
   - **SECRET_KEY** - секретный ключ для JWT (минимум 32 символа)
   - **OPENROUTER_API_KEY** - API ключ для рекомендаций (опционально)

   **Генерация SECRET_KEY:**

   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

   **Пример DATABASE_URL:**

   ```
   DATABASE_URL=mysql+pymysql://app_user:password@127.0.0.1:3306/atomic_store
   ```

5. **Создайте базу данных MySQL**

   ```sql
   CREATE DATABASE atomic_store CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER 'app_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON atomic_store.* TO 'app_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

6. **Инициализируйте и заполните базу данных**

   ```powershell
   python populate_database.py
   ```

### Запуск сервисов

#### Запуск всех сервисов (в отдельных терминалах)

```powershell
# Терминал 1: Каталог
python run_catalog_service.py

# Терминал 2: Аутентификация
python run_auth_service.py

# Терминал 3: Фронтенд
python start_frontend.py
```

### Проверка работоспособности

После запуска откройте в браузере:

- **Главная страница**: http://localhost:8080/
- **API Каталога**: http://localhost:8000/docs
- **API Аутентификации**: http://localhost:8003/docs

## 📚 API Документация

После запуска сервисов документация доступна по адресам:

- **Каталог**: http://localhost:8000/docs
- **Аутентификация**: http://localhost:8003/docs

### Health Check

- **Каталог**: http://localhost:8000/health
- **Аутентификация**: http://localhost:8003/health

## 🔄 Основные API эндпоинты

### Сервис каталога (8000)

- `GET /api/v1/games` - Список игр с фильтрацией и пагинацией
- `GET /api/v1/games/{id}` - Детали игры
- `GET /api/v1/games/featured` - Рекомендуемые игры
- `POST /api/v1/games` - Создание новой игры (требует авторизации)
- `GET /api/v1/search?q={query}` - Поиск игр

### Сервис аутентификации (8003)

- `POST /register` - Регистрация пользователя
- `POST /token` - Вход в систему (получение JWT)
- `GET /me` - Информация о текущем пользователе

## 🎨 Фронтенд

Запустите веб-сервер для доступа к интерфейсу:

```powershell
python start_frontend.py
```

**Доступные страницы:**

- **Каталог игр**: http://localhost:8080/index.html
- **Поиск игр**: http://localhost:8080/search.html
- **Детали игры**: http://localhost:8080/game-detail.html?id={game_id}
- **Корзина**: http://localhost:8080/cart.html
- **Регистрация**: http://localhost:8080/register.html
- **Вход в систему**: http://localhost:8080/login.html
- **Админ-панель**: http://localhost:8080/admin/login.html
  - Логин: `admin`
  - Пароль: `admin123`

**Особенности:**

- ✅ **Дизайн в стиле Atomic Heart** - уникальная стилистика советского футуризма
- ✅ **Адаптивный дизайн** для всех устройств
- ✅ **Фильтрация по жанрам, разработчикам и платформам**
- ✅ **Полноценная корзина** - добавление/удаление игр, оформление заказа
- ✅ **Система авторизации** - регистрация и вход пользователей
- ✅ **Отображение популярных отзывов Steam**
- ✅ **Интеграция с рекомендательной системой**
- ✅ **Административная панель** для управления играми

## 🔐 Админ-панель

Административная панель позволяет управлять каталогом игр через удобный веб-интерфейс.

### Доступ

- **URL**: http://localhost:8080/admin/login.html
- **Логин**: `admin`
- **Пароль**: `admin123`

### Возможности

- ✅ Добавление новых игр в каталог
- ✅ Редактирование существующих игр
- ✅ Удаление игр из каталога
- ✅ Управление разработчиками
- ✅ Выбор жанров и платформ для игр
- ✅ Просмотр всех игр в таблице

### Добавление игры

1. Войдите в админ-панель
2. Заполните форму "Добавить/Редактировать игру"
3. Укажите:
   - Название игры
   - Разработчика (создастся автоматически, если не существует)
   - Описание
   - Ссылку на обложку
   - Цену
   - Год выпуска (опционально)
   - Steam App ID (опционально)
   - Жанры (множественный выбор)
   - Платформы (множественный выбор)
4. Нажмите "Сохранить"

### Редактирование игры

1. В таблице "Игры в каталоге" найдите нужную игру
2. Нажмите "Редактировать"
3. Форма заполнится данными игры
4. Внесите изменения
5. Нажмите "Обновить"

### Удаление игры

1. В таблице "Игры в каталоге" найдите нужную игру
2. Нажмите "Удалить"
3. Подтвердите удаление

## 📊 База данных

**Модели данных:**

- `Developer` - разработчики игр
- `Genre` - жанры игр
- `Platform` - игровые платформы (PC, XBOX, PS, Nintendo)
- `Game` - игры с метаданными
- `User` - пользователи системы
- `Order` - заказы
- `OrderItem` - позиции заказов

**Связи:**

- Developer → Game (один ко многим)
- Game ↔ Genre (многие ко многим)
- Game ↔ Platform (многие ко многим)
- User → Order (один ко многим)
- Order → OrderItem (один ко многим)

## 🔧 Конфигурация

### Переменные окружения

```bash
# База данных
DATABASE_URL=mysql+pymysql://user:password@host:3306/atomic_store
SQL_ECHO=false

# Безопасность
SECRET_KEY=your-secret-key-min-32-chars
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AI сервисы (опционально)
OPENROUTER_API_KEY=your-api-key

# Порты сервисов (по умолчанию)
CATALOG_PORT=8000
AUTH_PORT=8003
CART_PORT=8001
ORDERS_PORT=8002
```

## 🧪 Тестирование

```powershell
# Проверка статуса всех сервисов
Invoke-WebRequest -Uri http://localhost:8000/health
Invoke-WebRequest -Uri http://localhost:8003/health
```

## 🚧 Разработка

### Добавление новой игры через API

```powershell
# Пример запроса для добавления игры
$body = @{
    title = "New Game"
    developer_id = "developer-id"
    price = 1999.00
    description = "Game description"
    genre_ids = @("genre-id-1", "genre-id-2")
    platform_ids = @("platform-id-1", "platform-id-2")
} | ConvertTo-Json

Invoke-WebRequest -Uri http://localhost:8000/api/v1/games `
    -Method POST `
    -Body $body `
    -ContentType "application/json"
```

## 🤝 Contributing

1. Fork проект
2. Создайте feature branch
3. Commit изменения
4. Push в branch
5. Создайте Pull Request

## 📄 Лицензия

MIT License

## 🔗 Полезные ссылки

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Steam Web API](https://steamcommunity.com/dev)

---

**Сделано с ⚡ в стиле Atomic Heart**

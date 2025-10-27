# 🚀 Быстрый старт - Атомная Лавка

Краткое руководство по запуску проекта "Атомная Лавка".

## Предварительные требования

- Python 3.12+
- MySQL 8.0+
- Git (для клонирования репозитория)

## Шаг 1: Установка зависимостей

```powershell
# Создаем виртуальное окружение
python -m venv .venv

# Активируем виртуальное окружение
.venv\Scripts\activate

# Устанавливаем зависимости
pip install -r requirements.txt
```

## Шаг 2: Настройка базы данных

### Создание базы данных MySQL

```sql
CREATE DATABASE atomic_store CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'app_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON atomic_store.* TO 'app_user'@'localhost';
FLUSH PRIVILEGES;
```

### Настройка переменных окружения

```powershell
# Копируем файл примера
Copy-Item .env.example .env

# Редактируем .env (notepad, VS Code, или любой редактор)
notepad .env
```

**Обязательные переменные в .env:**

```env
DATABASE_URL=mysql+pymysql://app_user:your_password@127.0.0.1:3306/atomic_store
SECRET_KEY=your-secret-key-min-32-chars
```

**Генерация SECRET_KEY:**

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

## Шаг 3: Инициализация базы данных

```powershell
# Создаем таблицы и заполняем тестовыми данными
python populate_database.py
```

## Шаг 4: Запуск сервисов

Открываем **3 отдельных терминала PowerShell**:

### Терминал 1: Catalog Service

```powershell
cd atomic
.venv\Scripts\activate
python run_catalog_service.py
```

Сервис запустится на http://localhost:8000

### Терминал 2: Auth Service

```powershell
cd atomic
.venv\Scripts\activate
python run_auth_service.py
```

Сервис запустится на http://localhost:8003

### Терминал 3: Frontend

```powershell
cd atomic
.venv\Scripts\activate
python start_frontend.py
```

Сервер запустится на http://localhost:8080

## Шаг 5: Доступ к приложению

### Пользовательский интерфейс

- **Главная страница**: http://localhost:8080/
- **Каталог игр**: http://localhost:8080/index.html
- **Детали игры**: http://localhost:8080/game-detail.html?id={game_id}
- **Корзина**: http://localhost:8080/cart.html

### Админ-панель

- **URL**: http://localhost:8080/admin/login.html
- **Логин**: `admin`
- **Пароль**: `admin123`

### API документация

- **Catalog API**: http://localhost:8000/docs
- **Auth API**: http://localhost:8003/docs

## 📋 Проверка работоспособности

### Проверка сервисов

```powershell
# Catalog Service
Invoke-WebRequest -Uri http://localhost:8000/health

# Auth Service
Invoke-WebRequest -Uri http://localhost:8003/health
```

### Проверка базы данных

После запуска `populate_database.py` в базе должны быть:

- ✅ 5 разработчиков
- ✅ 10 жанров
- ✅ 4 платформы
- ✅ 8 игр

## 🎮 Использование

### Добавление игры через админ-панель

1. Откройте http://localhost:8080/admin/login.html
2. Войдите (admin / admin123)
3. Заполните форму "Добавить/Редактировать игру"
4. Нажмите "Сохранить"
5. Игра появится в каталоге

### Просмотр игры на сайте

1. Откройте http://localhost:8080/
2. Найдите добавленную игру
3. Кликните на карточку игры для просмотра деталей

## 🛠️ Устранение неполадок

### Ошибка подключения к базе данных

**Проблема**: `Can't connect to MySQL server`

**Решение**:

1. Проверьте, запущен ли MySQL: `Get-Service MySQL80`
2. Проверьте правильность DATABASE_URL в `.env`
3. Проверьте права доступа пользователя

### Ошибка импорта модулей

**Проблема**: `ModuleNotFoundError`

**Решение**:

```powershell
# Убедитесь, что виртуальное окружение активировано
.venv\Scripts\activate

# Переустановите зависимости
pip install -r requirements.txt
```

### Порт уже занят

**Проблема**: `Address already in use`

**Решение**:

```powershell
# Найдите процесс, использующий порт
netstat -ano | findstr :8000

# Завершите процесс (замените PID на реальный)
taskkill /PID <PID> /F
```

## 📚 Дополнительная информация

- Полная документация: [README.md](README.md)
- API документация: http://localhost:8000/docs
- GitHub Issues: [Сообщить о проблеме](#)

## 🎯 Следующие шаги

После успешного запуска вы можете:

1. ✅ Изучить API через Swagger UI
2. ✅ Добавить свои игры через админ-панель
3. ✅ Настроить интеграцию со Steam API
4. ✅ Развернуть на продакшн сервере

---

**Сделано с ⚡ в стиле Atomic Heart**

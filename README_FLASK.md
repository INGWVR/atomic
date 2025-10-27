# Atomic Store Flask App

Монолитное Flask приложение для развертывания на стандартном WSGI-хостинге.

## Описание

Это приложение объединяет все микросервисы Atomic Store в единое Flask приложение для упрощения развертывания на стандартном хостинге.

## Структура проекта

```
├── app.py                 # Основное Flask приложение
├── wsgi.py               # WSGI entry point
├── .htaccess             # Apache конфигурация
├── requirements_flask.txt # Зависимости Flask
├── shared_services/      # Общие сервисы (бизнес-логика)
├── database/             # Модели и подключение к БД
├── src/                  # Статические файлы фронтенда
└── services/             # Оригинальные микросервисы (не используются)
```

## Установка

1. **Установите зависимости:**

   ```bash
   pip install -r requirements_flask.txt
   ```

2. **Настройте переменные окружения:**
   Создайте файл `.env` с настройками базы данных:

   ```
   DATABASE_URL=mysql+pymysql://user:password@localhost/database
   FLASK_DEBUG=False
   FLASK_PORT=5000
   ```

3. **Инициализируйте базу данных:**
   ```bash
   python -c "from database import init_database; init_database()"
   ```

## Запуск

### Разработка

```bash
python app.py
```

### Продакшн с Gunicorn

```bash
gunicorn app:app --bind 0.0.0.0:5000 --workers 4
```

### WSGI развертывание

Используйте `wsgi.py` как entry point:

```python
from wsgi import application
```

## API Эндпоинты

### Каталог игр

- `GET /api/v1/games` - Список игр
- `GET /api/v1/games/{id}` - Игра по ID
- `GET /api/v1/games/featured` - Рекомендуемые игры
- `GET /api/v1/search` - Поиск игр
- `GET /api/v1/genres` - Список жанров
- `GET /api/v1/platforms` - Список платформ

### Корзина

- `POST /api/v1/cart/calculate` - Расчет стоимости корзины

### Заказы

- `POST /api/v1/orders` - Создание заказа
- `GET /api/v1/orders/{id}` - Заказ по ID
- `GET /api/v1/orders` - Список заказов

### AI Рекомендации

- `POST /api/v1/recommendations/generate` - Генерация рекомендаций
- `GET /api/v1/recommendations/top-featured` - ТОП-4 игры

### Промпты

- `GET /api/v1/prompts` - Список промптов
- `GET /api/v1/prompts/{id}` - Промпт по ID

### Служебные

- `GET /health` - Проверка состояния
- `GET /` - Главная страница

## Развертывание на хостинге

### Apache + mod_wsgi

1. Установите mod_wsgi
2. Настройте виртуальный хост:
   ```apache
   <VirtualHost *:80>
       ServerName yourdomain.com
       DocumentRoot /path/to/atomic-store

       WSGIDaemonProcess atomic-store python-path=/path/to/atomic-store
       WSGIProcessGroup atomic-store
       WSGIScriptAlias / /path/to/atomic-store/wsgi.py

       <Directory /path/to/atomic-store>
           WSGIApplicationGroup %{GLOBAL}
           Require all granted
       </Directory>
   </VirtualHost>
   ```

### Nginx + Gunicorn

1. Запустите Gunicorn:

   ```bash
   gunicorn --bind unix:/tmp/atomic-store.sock wsgi:application
   ```

2. Настройте Nginx:
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com;

       location / {
           proxy_pass http://unix:/tmp/atomic-store.sock;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

## Особенности

- **Монолитная архитектура**: Все сервисы объединены в одно приложение
- **Общие сервисы**: Бизнес-логика вынесена в модуль `shared_services`
- **WSGI совместимость**: Подходит для стандартного хостинга
- **Статические файлы**: Фронтенд обслуживается Flask
- **База данных**: Использует SQLAlchemy с поддержкой MySQL

## Миграция с микросервисов

Это приложение заменяет следующие микросервисы:

- Catalog Service (порт 8000)
- Cart Service (порт 8001)
- Orders Service (порт 8002)
- Recommender Service (порт 8004)
- Prompts Manager Service (порт 8006)

Все API эндпоинты сохранены для совместимости с фронтендом.

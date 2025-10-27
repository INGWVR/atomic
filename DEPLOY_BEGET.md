# Развертывание Atomic Store Flask App на beget.com

## Подготовка к развертыванию

### 1. Файлы для загрузки на beget.com

Загрузите следующие файлы в корневую директорию вашего сайта:

```
├── passenger_wsgi.py      # WSGI entry point (ОБЯЗАТЕЛЬНО!)
├── app.py                 # Основное Flask приложение
├── .htaccess_beget        # Переименуйте в .htaccess
├── requirements_beget.txt  # Переименуйте в requirements.txt
├── shared_services/       # Папка с общими сервисами
├── database/              # Папка с моделями БД
└── src/                   # Статические файлы фронтенда
```

### 2. Настройка через SSH

Подключитесь к серверу beget.com через SSH:

```bash
ssh username@beget.com
```

### 3. Установка зависимостей

```bash
# Перейдите в директорию сайта
cd /home/u/username/domain.com

# Создайте виртуальное окружение
python3 -m venv venv

# Активируйте виртуальное окружение
source venv/bin/activate

# Установите зависимости
pip install -r requirements_beget.txt
```

### 4. Настройка базы данных

Создайте файл `.env` в корневой директории:

```env
DATABASE_URL=mysql+pymysql://username:password@localhost/database_name
FLASK_DEBUG=False
FLASK_ENV=production
```

### 5. Инициализация базы данных

```bash
python3 -c "from database import init_database; init_database()"
```

## Конфигурация для beget.com

### Файл passenger_wsgi.py

Этот файл является точкой входа для beget.com. Он должен:

- Иметь имя `passenger_wsgi.py` (не `wsgi.py`)
- Содержать переменную `application`
- Правильно настраивать пути Python

### Файл .htaccess

Переименуйте `.htaccess_beget` в `.htaccess` и настройте:

```apache
# Основные настройки для beget.com
RewriteEngine On
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^(.*)$ passenger_wsgi.py/$1 [QSA,L]

# Настройки Passenger для Python
<IfModule mod_passenger.c>
    PassengerAppRoot /home/u/username/domain.com
    PassengerAppType wsgi
    PassengerStartupFile passenger_wsgi.py
    PassengerPython /usr/bin/python3
</IfModule>
```

### Файл requirements.txt

Переименуйте `requirements_beget.txt` в `requirements.txt`. Эта версия:

- Использует стабильные версии пакетов
- Совместима с Python 3.8+ на beget.com
- Не содержит dev-зависимости

## Проверка развертывания

### 1. Проверка через браузер

Откройте ваш сайт в браузере:

- `https://yourdomain.com/` - главная страница
- `https://yourdomain.com/health` - проверка состояния
- `https://yourdomain.com/api/v1/games` - API каталога

### 2. Проверка логов

```bash
# Логи ошибок
tail -f /home/u/username/domain.com/logs/error.log

# Логи доступа
tail -f /home/u/username/domain.com/logs/access.log
```

## Возможные проблемы и решения

### Проблема: Ошибка импорта модулей

**Решение:** Добавьте путь к домену в `passenger_wsgi.py`:

```python
sys.path.append('/home/u/username/domain.com')
```

### Проблема: Ошибка подключения к БД

**Решение:** Проверьте настройки в `.env`:

```env
DATABASE_URL=mysql+pymysql://username:password@localhost/database_name
```

### Проблема: Статические файлы не загружаются

**Решение:** Проверьте права доступа:

```bash
chmod -R 755 src/
chmod 644 .htaccess
```

### Проблема: Ошибка 500

**Решение:** Проверьте логи и убедитесь, что:

- Все зависимости установлены
- База данных инициализирована
- Файл `passenger_wsgi.py` корректен

## Оптимизация для beget.com

### 1. Кэширование

Настройте кэширование в `.htaccess`:

```apache
<IfModule mod_expires.c>
    ExpiresActive On
    ExpiresByType text/css "access plus 1 month"
    ExpiresByType application/javascript "access plus 1 month"
</IfModule>
```

### 2. Сжатие

Включите сжатие файлов:

```apache
<IfModule mod_deflate.c>
    AddOutputFilterByType DEFLATE text/html text/css application/javascript
</IfModule>
```

### 3. Безопасность

Добавьте заголовки безопасности:

```apache
<IfModule mod_headers.c>
    Header always set X-Content-Type-Options nosniff
    Header always set X-Frame-Options DENY
</IfModule>
```

## Мониторинг

### Проверка состояния

```bash
# Проверка процессов Python
ps aux | grep python

# Проверка использования памяти
free -h

# Проверка дискового пространства
df -h
```

### Логирование

Настройте логирование в `app.py`:

```python
import logging
logging.basicConfig(level=logging.INFO)
```

## Поддержка

При возникновении проблем:

1. Проверьте логи ошибок
2. Убедитесь в корректности конфигурации
3. Обратитесь в поддержку beget.com
4. Проверьте документацию beget.com по Python приложениям

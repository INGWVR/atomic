# Решение проблемы ImportError на beget.com

## Проблема

```
ImportError: cannot import name 'app' from 'app' (/home/i/ingwvrvs/ingwvrvs.beget.tech/app/__init__.py)
```

## Причина

На сервере существует папка `app/` с файлом `__init__.py`, которая конфликтует с нашим файлом `app.py`.

## Решения

### Решение 1: Использовать simple_wsgi.py (РЕКОМЕНДУЕТСЯ)

1. **Загрузите файл `simple_wsgi.py`** на сервер
2. **Обновите `.htaccess`:**

   ```apache
   RewriteRule ^(.*)$ simple_wsgi.py/$1 [QSA,L]

   <IfModule mod_passenger.c>
       PassengerStartupFile simple_wsgi.py
   </IfModule>
   ```

### Решение 2: Переименовать app.py

1. **Переименуйте `app.py` в `atomic_app.py`**
2. **Обновите импорты в WSGI файле:**
   ```python
   import atomic_app
   app = atomic_app.app
   init_app = atomic_app.init_app
   ```

### Решение 3: Удалить конфликтующую папку

1. **Подключитесь по SSH:**

   ```bash
   ssh ingwvrvs_atomic@ingwvrvs.beget.tech
   ```

2. **Проверьте содержимое:**

   ```bash
   ls -la /home/i/ingwvrvs/ingwvrvs.beget.tech/
   ```

3. **Если есть папка app/, удалите или переименуйте ее:**
   ```bash
   mv app/ app_backup/
   # или
   rm -rf app/
   ```

## Пошаговая инструкция

### Шаг 1: Загрузите файлы

Загрузите на сервер:

- `simple_wsgi.py` (новый WSGI файл)
- `app.py` (основное приложение)
- `.htaccess` (обновленный)
- `requirements_beget.txt` → `requirements.txt`
- Папки `shared_services/`, `database/`, `src/`

### Шаг 2: Установите зависимости

```bash
ssh ingwvrvs_atomic@ingwvrvs.beget.tech
cd /home/i/ingwvrvs/ingwvrvs.beget.tech/public_html
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Шаг 3: Настройте базу данных

Создайте файл `.env`:

```env
DATABASE_URL=mysql+pymysql://ingwvrvs_atomic:password@localhost/ingwvrvs_atomic
FLASK_DEBUG=False
FLASK_ENV=production
```

### Шаг 4: Инициализируйте БД

```bash
python3 -c "from database import init_database; init_database()"
```

### Шаг 5: Проверьте права доступа

```bash
chmod 755 simple_wsgi.py
chmod 644 .htaccess
chmod -R 755 src/
```

## Альтернативные WSGI файлы

### atomic_wsgi.py

Более сложная версия с обработкой ошибок импорта.

### passenger_wsgi.py

Оригинальная версия (может не работать из-за конфликта).

### simple_wsgi.py

Простая версия, которая должна работать (РЕКОМЕНДУЕТСЯ).

## Тестирование

1. **Откройте сайт в браузере:**

   - `https://ingwvrvs.beget.tech/`
   - `https://ingwvrvs.beget.tech/health`

2. **Проверьте API:**

   - `https://ingwvrvs.beget.tech/api/v1/games`

3. **Проверьте логи:**
   ```bash
   tail -f /home/i/ingwvrvs/ingwvrvs.beget.tech/logs/error.log
   ```

## Если все еще не работает

1. **Проверьте структуру файлов:**

   ```bash
   ls -la /home/i/ingwvrvs/ingwvrvs.beget.tech/public_html/
   ```

2. **Проверьте Python путь:**

   ```bash
   python3 -c "import sys; print(sys.path)"
   ```

3. **Проверьте импорты:**

   ```bash
   python3 -c "import app; print('OK')"
   ```

4. **Попробуйте другой WSGI файл:**
   - `atomic_wsgi.py`
   - `passenger_wsgi.py`

## Контакты поддержки

Если проблемы продолжаются:

1. Обратитесь в поддержку beget.com
2. Предоставьте логи ошибок
3. Укажите используемую конфигурацию

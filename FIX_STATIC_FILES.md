# Решение проблемы со статическими файлами на beget.com

## Проблема

```
Refused to apply style from 'http://ingwvrvs.beget.tech/styles/style.css' because its MIME type ('text/html') is not a supported stylesheet MIME type
Failed to load resource: the server responded with a status of 500 (Internal Server Error)
```

## Причина

Статические файлы (CSS, JS, изображения) обрабатываются как HTML вместо их правильных MIME типов, потому что все запросы перенаправляются на WSGI файл.

## Решения

### Решение 1: Обновленный .htaccess (РЕКОМЕНДУЕТСЯ)

Используйте обновленный `.htaccess` с правильными правилами:

```apache
# Исключаем статические файлы из перенаправления на WSGI
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteCond %{REQUEST_URI} !^/(styles|scripts|assets|images)/
RewriteRule ^(.*)$ simple_wsgi.py/$1 [QSA,L]

# Правильные MIME типы для статических файлов
<IfModule mod_mime.c>
    AddType text/css .css
    AddType application/javascript .js
    AddType image/svg+xml .svg
    AddType image/png .png
    AddType image/jpeg .jpg .jpeg
    AddType image/gif .gif
    AddType application/json .json
    AddType text/html .html .htm
</IfModule>
```

### Решение 2: Альтернативная конфигурация

Если первое решение не работает, используйте `.htaccess_alternative`:

```apache
# Сначала проверяем существование файлов
RewriteCond %{REQUEST_FILENAME} -f
RewriteRule ^(.*)$ - [L]

# Затем проверяем существование директорий
RewriteCond %{REQUEST_FILENAME} -d
RewriteRule ^(.*)$ - [L]

# Только для несуществующих файлов/папок перенаправляем на WSGI
RewriteRule ^(.*)$ simple_wsgi.py/$1 [QSA,L]
```

### Решение 3: Проверка структуры файлов

Убедитесь, что статические файлы находятся в правильных местах:

```
public_html/
├── styles/
│   └── style.css
├── scripts/
│   ├── header.js
│   ├── auth.js
│   └── catalog.js
├── assets/
│   └── images/
│       ├── logo.svg
│       └── fire.svg
└── simple_wsgi.py
```

## Пошаговая инструкция

### Шаг 1: Загрузите обновленные файлы

- `.htaccess` (обновленный)
- `app.py` (с настройками MIME типов)
- `simple_wsgi.py`

### Шаг 2: Проверьте права доступа

```bash
ssh ingwvrvs_atomic@ingwvrvs.beget.tech
cd /home/i/ingwvrvs/ingwvrvs.beget.tech/public_html

# Установите правильные права
chmod 644 .htaccess
chmod 755 simple_wsgi.py
chmod -R 644 src/styles/
chmod -R 644 src/scripts/
chmod -R 644 src/assets/
```

### Шаг 3: Проверьте структуру файлов

```bash
ls -la src/
ls -la src/styles/
ls -la src/scripts/
ls -la src/assets/images/
```

### Шаг 4: Тестирование

1. **Проверьте CSS файл напрямую:**

   - `https://ingwvrvs.beget.tech/styles/style.css`
   - Должен показать CSS код, а не HTML

2. **Проверьте JS файл:**

   - `https://ingwvrvs.beget.tech/scripts/header.js`
   - Должен показать JavaScript код

3. **Проверьте изображение:**
   - `https://ingwvrvs.beget.tech/assets/images/logo.svg`
   - Должно показать SVG изображение

### Шаг 5: Очистка кэша браузера

- Нажмите Ctrl+F5 для принудительного обновления
- Или откройте в режиме инкогнито

## Отладка

### Проверка логов Apache

```bash
tail -f /home/i/ingwvrvs/ingwvrvs.beget.tech/logs/error.log
```

### Проверка заголовков ответа

```bash
curl -I https://ingwvrvs.beget.tech/styles/style.css
```

Должен показать:

```
Content-Type: text/css
```

### Проверка через браузер

1. Откройте Developer Tools (F12)
2. Перейдите на вкладку Network
3. Обновите страницу
4. Проверьте статус загрузки статических файлов

## Альтернативные решения

### Если Apache модули не работают

Создайте файл `.htaccess_minimal`:

```apache
RewriteEngine On
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^(.*)$ simple_wsgi.py/$1 [QSA,L]
```

### Если проблема с путями

Проверьте, что файлы находятся в правильных директориях:

```bash
find /home/i/ingwvrvs/ingwvrvs.beget.tech/public_html -name "*.css"
find /home/i/ingwvrvs/ingwvrvs.beget.tech/public_html -name "*.js"
```

## Контакты поддержки

Если проблемы продолжаются:

1. Обратитесь в поддержку beget.com
2. Укажите, что проблема с MIME типами статических файлов
3. Предоставьте логи ошибок Apache
4. Укажите используемую конфигурацию .htaccess

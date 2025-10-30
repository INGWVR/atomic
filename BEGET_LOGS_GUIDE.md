# 📊 Просмотр логов на Beget хостинге

## ✅ Что изменено:

Все `print()` заменены на **логирование в файл** `logs/app.log`

### Измененные файлы:

1. ✅ `app.py` - добавлено логирование в файл
2. ✅ `shared_services/auth_service.py` - использует `logging.getLogger()`
3. ✅ `services/auth/security.py` - использует `logging.getLogger()`

---

## 📂 Где находятся логи:

```
/atomic/
├── app.py
├── logs/                    ← Здесь логи!
│   ├── app.log             ← Основной лог файл
│   ├── app.log.1           ← Старые логи (автоповорот)
│   ├── app.log.2
│   └── ...
```

---

## 🔍 Как посмотреть логи на Beget:

### Способ 1: Через SSH (если доступен)

```bash
# Подключитесь по SSH
ssh username@username.beget.tech

# Перейдите в директорию проекта
cd ~/atomic  # или ваш путь

# Просмотр последних 50 строк
tail -50 logs/app.log

# Просмотр в реальном времени (live)
tail -f logs/app.log

# Поиск конкретных DEBUG логов
grep "DEBUG" logs/app.log

# Поиск по паролю
grep "пароль" logs/app.log

# Поиск последних ошибок
grep "ERROR" logs/app.log | tail -20
```

### Способ 2: Через файловый менеджер Beget

1. Войдите в **панель управления Beget**
2. Раздел **"Файловый менеджер"**
3. Перейдите в папку вашего сайта
4. Найдите папку `logs/`
5. Откройте файл `app.log`
6. **Скачайте** и откройте в текстовом редакторе

### Способ 3: Через FTP

1. Подключитесь по FTP (FileZilla, Total Commander, etc.)
2. Перейдите в `/atomic/logs/`
3. Скачайте `app.log`
4. Откройте в редакторе (Notepad++, VS Code, etc.)

### Способ 4: Создать endpoint для просмотра логов

Добавьте в `app.py`:

```python
@app.route('/api/v1/admin/logs', methods=['GET'])
def get_logs():
    """Просмотр последних 100 строк логов (только для разработки!)"""

    # ⚠️ В продакшене добавьте проверку авторизации!
    # if not is_admin():
    #     return jsonify({"error": "Unauthorized"}), 401

    try:
        with open('logs/app.log', 'r', encoding='utf-8') as f:
            lines = f.readlines()
            last_100 = lines[-100:]  # Последние 100 строк
            return jsonify({
                "logs": last_100,
                "total_lines": len(lines)
            })
    except FileNotFoundError:
        return jsonify({"error": "Log file not found"}), 404
```

Затем откройте в браузере:

```
https://ваш-сайт.ru/api/v1/admin/logs
```

---

## 📋 Формат логов:

```
[2025-10-28 15:30:45] DEBUG in app: 🔍 [DEBUG app.py] Получен пароль:
[2025-10-28 15:30:45] DEBUG in app:   - Длина строки: 8 символов
[2025-10-28 15:30:45] DEBUG in app:   - Тип: <class 'str'>
[2025-10-28 15:30:45] DEBUG in app:   - Байты (UTF-8): 8 байт
[2025-10-28 15:30:45] DEBUG in auth_service: 🔍 [DEBUG auth_service.py] Регистрация пользователя:
[2025-10-28 15:30:45] DEBUG in auth_service:   - Пароль (байты): 8 байт
[2025-10-28 15:30:45] DEBUG in security: 🔐 [DEBUG] Хеширование пароля: длина=8 байт
[2025-10-28 15:30:45] DEBUG in security: ✅ [DEBUG] Пароль валиден, начинаем хеширование...
```

---

## 🔧 Настройки логирования:

### Ротация логов:

```python
RotatingFileHandler(
    'logs/app.log',
    maxBytes=10 * 1024 * 1024,  # 10 MB максимальный размер
    backupCount=5,               # Хранить 5 старых версий
    encoding='utf-8'
)
```

### Что это значит:

- Когда `app.log` достигнет 10 MB, он переименуется в `app.log.1`
- Старый `app.log.1` → `app.log.2`
- И так далее до `app.log.5`
- Самый старый `app.log.5` удаляется
- Создается новый пустой `app.log`

---

## 🎯 Поиск конкретных логов:

### Логи регистрации пользователя:

```bash
grep -A 5 "Регистрация пользователя" logs/app.log
```

### Логи ошибок:

```bash
grep "ERROR\|ERROR" logs/app.log
```

### Логи за последний час:

```bash
# Если доступен SSH
tail -1000 logs/app.log | grep "$(date '+%Y-%m-%d %H')"
```

### Логи конкретного пароля (для отладки):

```bash
grep "пароль.*8 байт" logs/app.log
```

---

## ⚠️ Безопасность:

### 1. НЕ логируйте сами пароли!

```python
# ❌ ПЛОХО
logger.debug(f"Пароль: {password}")

# ✅ ХОРОШО
logger.debug(f"Пароль (длина): {len(password)} символов")
```

### 2. Защитите endpoint логов:

```python
@app.route('/api/v1/admin/logs')
@require_admin  # Добавьте проверку прав
def get_logs():
    ...
```

### 3. Регулярно очищайте старые логи:

```bash
# Удалить логи старше 30 дней
find logs/ -name "app.log.*" -mtime +30 -delete
```

---

## 📊 Анализ логов:

### Подсчет ошибок за сегодня:

```bash
grep "$(date '+%Y-%m-%d')" logs/app.log | grep "ERROR" | wc -l
```

### Топ-5 самых частых ошибок:

```bash
grep "ERROR" logs/app.log | sort | uniq -c | sort -rn | head -5
```

### Статистика по DEBUG логам:

```bash
grep "DEBUG.*байт" logs/app.log | tail -20
```

---

## 🚀 После развертывания на Beget:

1. **Проверьте что папка `logs/` создана:**

   ```bash
   ls -la ~/atomic/logs/
   ```

2. **Проверьте права на запись:**

   ```bash
   chmod 755 ~/atomic/logs/
   ```

3. **Попробуйте зарегистрироваться на сайте**

4. **Посмотрите логи:**

   ```bash
   tail -50 ~/atomic/logs/app.log
   ```

5. **Найдите DEBUG логи с паролем:**
   ```bash
   grep "🔍 \[DEBUG" ~/atomic/logs/app.log
   ```

---

## 💡 Полезные команды:

```bash
# Последние 100 строк
tail -100 logs/app.log

# Следить в реальном времени
tail -f logs/app.log

# Поиск по слову
grep "пароль" logs/app.log

# Последние ошибки
grep "ERROR" logs/app.log | tail -10

# Размер лог файла
du -h logs/app.log

# Очистить лог (осторожно!)
> logs/app.log
```

---

## 🎯 Тестирование логирования:

### Локально:

1. Запустите приложение:

   ```powershell
   python app.py
   ```

2. Проверьте что создалась папка `logs/` и файл `logs/app.log`

3. Попробуйте зарегистрироваться

4. Откройте `logs/app.log` - там должны быть DEBUG логи!

### На Beget:

1. Загрузите обновленный код
2. Перезапустите приложение
3. Зарегистрируйтесь через форму
4. Скачайте `logs/app.log` через FTP
5. Откройте в редакторе и найдите DEBUG логи

---

**Теперь все логи будут в файле `logs/app.log`!** 📝

Вы сможете их посмотреть через SSH, FTP или файловый менеджер Beget.

# 🔄 Перезапуск приложения на Beget

## ❗ ПРОБЛЕМА: Используется старая версия кода

Логи показывают:

```
🔐 Вызываем auth_service.register_user(...)
❌ RuntimeError: password cannot be longer than 72 bytes...
```

**НЕТ логов из auth_service.py** → используется **старая скомпилированная версия**!

---

## 🚀 РЕШЕНИЕ: Перезапустить WSGI процесс

### Способ 1: Через SSH (РЕКОМЕНДУЕТСЯ)

```bash
# 1. Подключитесь по SSH
ssh username@username.beget.tech

# 2. Перейдите в директорию проекта
cd ~/atomic  # или ваш путь к проекту

# 3. Создайте tmp директорию если её нет
mkdir -p tmp

# 4. Создайте/обновите файл restart.txt
touch tmp/restart.txt

# 5. Очистите кэш Python
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find . -name "*.pyc" -delete

# 6. Проверьте что новый код загружен
grep "logger.debug" shared_services/auth_service.py

# Должно вывести несколько строк с logger.debug
```

### Способ 2: Через файловый менеджер Beget

1. Войдите в **панель управления Beget**
2. **Файловый менеджер** → папка вашего сайта
3. Создайте папку `tmp` (если нет)
4. В папке `tmp` создайте файл `restart.txt` (содержимое не важно)
5. Удалите все папки `__pycache__` в:
   - `services/auth/__pycache__`
   - `shared_services/__pycache__`
   - `__pycache__` (в корне)

### Способ 3: Через FTP

1. Подключитесь по FTP
2. Создайте `/atomic/tmp/restart.txt`
3. Удалите все `__pycache__` папки
4. Перезагрузите страницу сайта

---

## ✅ Проверка что перезапуск сработал

### 1. Попробуйте зарегистрироваться снова

Пароль: `1qaz2wsx`

### 2. Проверьте логи

```bash
tail -30 ~/atomic/logs/app.log
```

**Должны появиться логи:**

```
🔍 [DEBUG auth_service.py] Регистрация пользователя:
  - Пароль (байты): 8 байт
🔐 [DEBUG auth_service.py] Вызываем get_password_hash()...
🔐 [DEBUG] Хеширование пароля: длина=8 байт
✅ [DEBUG] Пароль валиден, начинаем хеширование...
✅ Пользователь успешно зарегистрирован
```

### 3. Если снова ошибка

Посмотрите логи - если видите:

```
🚨 СТАРАЯ ВЕРСИЯ auth_service используется! Нужен перезапуск WSGI!
```

Значит перезапуск не сработал. Попробуйте:

```bash
# Более агрессивный перезапуск
cd ~/atomic
touch passenger_wsgi.py
touch tmp/restart.txt
killall -9 python  # ОСТОРОЖНО: остановит все Python процессы
```

---

## 🔍 Альтернативная диагностика

### Проверьте какой код на сервере:

```bash
# Должно быть с logger.debug
cat shared_services/auth_service.py | grep -A 3 "def register_user"

# Должно показать новую версию с try/except для get_password_hash
cat shared_services/auth_service.py | grep -A 10 "Хешируем пароль"
```

### Проверьте права на файлы:

```bash
ls -la shared_services/auth_service.py
chmod 644 shared_services/auth_service.py
```

---

## 🎯 Что делает `tmp/restart.txt`:

На Beget используется **Passenger** (или подобный WSGI сервер).

При создании/изменении файла `tmp/restart.txt`:

1. Passenger видит изменение
2. Останавливает старый Python процесс
3. Запускает новый с **обновленным кодом**
4. Очищается весь кэш импортов

**Это стандартный способ перезапуска на shared хостинге!**

---

## 📝 Чеклист после развертывания изменений:

- [ ] Загрузить новые файлы на сервер
- [ ] Создать/обновить `tmp/restart.txt`
- [ ] Удалить `__pycache__` папки
- [ ] Подождать 5-10 секунд
- [ ] Попробовать зарегистрироваться
- [ ] Проверить логи `logs/app.log`
- [ ] Если ошибка - повторить с `killall python`

---

## ⚠️ ВАЖНО для Production:

После того как всё заработает, **удалите DEBUG логи**:

```python
# Удалите или закомментируйте:
# app.logger.debug(f"🔍 [DEBUG app.py] Получен пароль:")
# app.logger.debug(f"  - Длина строки: {len(password)} символов")
# и т.д.
```

Или измените уровень логирования на INFO:

```python
# В app.py
file_handler.setLevel(logging.INFO)  # Вместо DEBUG
app.logger.setLevel(logging.INFO)
```

---

## 🚨 Если ничего не помогает:

### Крайний случай - полный перезапуск

```bash
# 1. Остановите все Python процессы
killall -9 python python3

# 2. Очистите весь кэш
find ~/atomic -name "*.pyc" -delete
find ~/atomic -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null

# 3. Перезапустите
touch ~/atomic/tmp/restart.txt

# 4. Подождите 30 секунд

# 5. Попробуйте зайти на сайт
```

---

## 📊 Мониторинг после перезапуска:

```bash
# Смотрим логи в реальном времени
tail -f ~/atomic/logs/app.log

# В другом окне - пробуем регистрацию
# Логи должны появляться сразу
```

---

**После создания/обновления `tmp/restart.txt` - попробуйте зарегистрироваться снова!** 🚀

Если появятся логи из `auth_service.py` - значит перезапуск сработал! ✅

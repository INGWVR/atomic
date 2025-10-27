# Настройка SFTP для VS Code - Atomic Store на beget.com

## Проблемы и решения

### 1. Ошибка "Permission denied"

**Причина:** Неправильный путь к удаленной директории или недостаточные права доступа.

**Решения:**

#### Вариант A: Стандартный путь beget.com

```json
{
  "remotePath": "/home/i/ingwvrvs/atomic.beget.tech/public_html"
}
```

#### Вариант B: Альтернативный путь

```json
{
  "remotePath": "/home/i/ingwvrvs/atomic.beget.tech"
}
```

#### Вариант C: Корневая директория пользователя

```json
{
  "remotePath": "/home/i/ingwvrvs"
}
```

### 2. Проверка правильного пути

Подключитесь по SSH и проверьте структуру директорий:

```bash
ssh ingwvrvs_atomic@ingwvrvs.beget.tech
pwd
ls -la
```

### 3. Полная рабочая конфигурация

```json
{
  "name": "Atomic Store - Beget.com",
  "host": "ingwvrvs.beget.tech",
  "protocol": "sftp",
  "port": 22,
  "username": "ingwvrvs_atomic",
  "password": "9088002552Proow!",
  "remotePath": "/home/i/ingwvrvs/atomic.beget.tech/public_html",
  "uploadOnSave": false,
  "useTempFile": true,
  "openSsh": false,
  "downloadOnOpen": false,
  "syncMode": "update",
  "ignore": [
    ".vscode",
    ".git",
    ".gitignore",
    ".DS_Store",
    ".venv",
    "venv",
    "venv_sync",
    "__pycache__",
    "*.pyc",
    "*.pyo",
    "*.pyd",
    ".pytest_cache",
    "node_modules",
    ".env",
    "*.log",
    "logs",
    "temp",
    "tmp"
  ],
  "watcher": {
    "files": "**/*",
    "autoUpload": true,
    "autoDelete": false
  },
  "syncOption": {
    "delete": false,
    "skipCreate": false,
    "ignoreExisting": false,
    "update": true
  }
}
```

### 4. Команды для тестирования

1. **Проверка подключения:**

   - Откройте Command Palette (Ctrl+Shift+P)
   - Выберите "SFTP: List All"
   - Проверьте, что подключение работает

2. **Загрузка файла:**

   - Правый клик на файле → "Upload File"
   - Или Command Palette → "SFTP: Upload File"

3. **Синхронизация:**
   - Command Palette → "SFTP: Sync Local → Remote"

### 5. Альтернативные пути для beget.com

Если стандартный путь не работает, попробуйте:

```json
// Вариант 1: Без поддомена
"remotePath": "/home/i/ingwvrvs/public_html"

// Вариант 2: С полным доменом
"remotePath": "/home/i/ingwvrvs/ingwvrvs.beget.tech/public_html"

// Вариант 3: Корневая директория
"remotePath": "/home/i/ingwvrvs"
```

### 6. Настройка прав доступа

Если проблемы с правами доступа:

```bash
# Подключитесь по SSH
ssh ingwvrvs_atomic@ingwvrvs.beget.tech

# Проверьте права доступа
ls -la /home/i/ingwvrvs/
ls -la /home/i/ingwvrvs/atomic.beget.tech/

# Установите правильные права (если нужно)
chmod 755 /home/i/ingwvrvs/atomic.beget.tech/public_html
```

### 7. Отладка

Включите отладку в настройках VS Code:

```json
{
  "sftp.debug": true,
  "sftp.logLevel": "debug"
}
```

### 8. Безопасность

⚠️ **ВАЖНО:** Не храните пароли в открытом виде в конфиге!

Используйте SSH ключи:

```json
{
  "password": "",
  "privateKeyPath": "C:/Users/RobotComp.ru/.ssh/id_rsa",
  "passphrase": ""
}
```

## Пошаговая настройка

1. **Создайте SSH ключ** (если еще нет):

   ```bash
   ssh-keygen -t rsa -b 4096 -C "your_email@example.com"
   ```

2. **Загрузите публичный ключ на сервер:**

   ```bash
   ssh-copy-id ingwvrvs_atomic@ingwvrvs.beget.tech
   ```

3. **Обновите конфиг SFTP:**

   ```json
   {
     "password": "",
     "privateKeyPath": "C:/Users/RobotComp.ru/.ssh/id_rsa"
   }
   ```

4. **Протестируйте подключение:**
   - Command Palette → "SFTP: List All"
   - Должны увидеть файлы на сервере

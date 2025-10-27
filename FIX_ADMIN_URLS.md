# Исправление локальных ссылок в админ-панели

## Проблема

В консоли администратора до сих пор остались локальные ссылки:

```javascript
const API_BASE_URL = "http://localhost:8000/api/v1";
const PROMPTS_API_URL = "http://localhost:8006/api/v1";
const RECOMMENDER_API_URL = "http://localhost:8004/api/v1";
```

## Решение

Исправил все URL в `src/admin/admin.js` на относительные пути для Flask приложения.

## Исправления

### В файле `src/admin/admin.js`:

```javascript
// Было:
const API_BASE_URL = "http://localhost:8000/api/v1";
const PROMPTS_API_URL = "http://localhost:8006/api/v1";
const RECOMMENDER_API_URL = "http://localhost:8004/api/v1";

// Стало:
const API_BASE_URL = "/api/v1";
const PROMPTS_API_URL = "/api/v1";
const RECOMMENDER_API_URL = "/api/v1";
```

## Пошаговая инструкция

### 1. Загрузите исправленный файл через SFTP

- `src/admin/admin.js`

### 2. Проверьте права доступа

```bash
chmod 644 src/admin/admin.js
```

### 3. Тестирование админ-панели

#### Проверьте доступ к админ-панели:

- `https://ingwvrvs.beget.tech/admin/admin.html`

#### Проверьте функции:

- Загрузка списка игр
- Добавление новых игр
- Редактирование игр
- Управление разработчиками
- Управление жанрами
- Управление платформами

### 4. Проверьте консоль браузера

1. Откройте Developer Tools (F12)
2. Перейдите на вкладку Console
3. Обновите страницу админ-панели
4. Убедитесь, что нет ошибок подключения к API

## Проверка всех файлов

### Убедитесь, что нет других локальных ссылок:

```bash
# Проверьте все JavaScript файлы
grep -r "localhost" src/
grep -r "http://" src/
```

### Результат должен быть пустым (нет совпадений)

## Отладка

### Если админ-панель не работает:

#### 1. Проверьте доступ к API эндпоинтам:

- `https://ingwvrvs.beget.tech/api/v1/games`
- `https://ingwvrvs.beget.tech/api/v1/developers`
- `https://ingwvrvs.beget.tech/api/v1/genres`
- `https://ingwvrvs.beget.tech/api/v1/platforms`

#### 2. Проверьте логи ошибок:

```bash
tail -f logs/error.log
```

#### 3. Проверьте права доступа к файлам:

```bash
ls -la src/admin/
chmod -R 644 src/admin/
```

## Альтернативное решение

Если проблемы продолжаются, можно создать простую админ-панель:

### Создайте `src/admin/simple_admin.html`:

```html
<!DOCTYPE html>
<html lang="ru">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Простая админ-панель</title>
    <style>
      body {
        font-family: Arial, sans-serif;
        margin: 20px;
      }
      .section {
        margin: 20px 0;
        padding: 20px;
        border: 1px solid #ccc;
      }
      button {
        padding: 10px 20px;
        margin: 5px;
      }
      .result {
        margin: 10px 0;
        padding: 10px;
        background: #f0f0f0;
      }
    </style>
  </head>
  <body>
    <h1>Простая админ-панель</h1>

    <div class="section">
      <h2>Игры</h2>
      <button onclick="loadGames()">Загрузить игры</button>
      <div id="games-result" class="result"></div>
    </div>

    <div class="section">
      <h2>Разработчики</h2>
      <button onclick="loadDevelopers()">Загрузить разработчиков</button>
      <div id="developers-result" class="result"></div>
    </div>

    <script>
      async function loadGames() {
        try {
          const response = await fetch("/api/v1/games");
          const data = await response.json();
          document.getElementById(
            "games-result"
          ).innerHTML = `<pre>${JSON.stringify(data, null, 2)}</pre>`;
        } catch (error) {
          document.getElementById(
            "games-result"
          ).innerHTML = `Ошибка: ${error.message}`;
        }
      }

      async function loadDevelopers() {
        try {
          const response = await fetch("/api/v1/developers");
          const data = await response.json();
          document.getElementById(
            "developers-result"
          ).innerHTML = `<pre>${JSON.stringify(data, null, 2)}</pre>`;
        } catch (error) {
          document.getElementById(
            "developers-result"
          ).innerHTML = `Ошибка: ${error.message}`;
        }
      }
    </script>
  </body>
</html>
```

## Результат

После исправления:

- ✅ Админ-панель будет использовать правильные API URL
- ✅ Все функции админ-панели будут работать
- ✅ Не будет ошибок подключения в консоли

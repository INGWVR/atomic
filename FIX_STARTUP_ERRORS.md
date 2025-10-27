ex# Исправление ошибок запуска Flask приложения

## Проблемы

1. **Flask-CORS ошибка**: `Unknown option passed to Flask-CORS: allow_credentials`
2. **OpenAI ошибка**: `TypeError: Client.__init__() got an unexpected keyword argument 'proxies'`

## Решения

### 1. Исправление Flask-CORS

**Проблема**: Параметр `allow_credentials=True` не поддерживается в текущей версии Flask-CORS.

**Решение**: Убрать параметр `allow_credentials`:

```python
# Было:
CORS(app, origins=["*"], allow_credentials=True)

# Стало:
CORS(app, origins=["*"])
```

### 2. Исправление OpenAI клиента

**Проблема**: Конфликт версий OpenAI библиотеки или неправильная инициализация клиента.

**Решение**: Добавить обработку ошибок при инициализации OpenAI клиента:

```python
# Настройка OpenAI клиента если доступен
if self.ai_available:
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
    if openrouter_api_key:
        try:
            self.client = openai.OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=openrouter_api_key
            )
        except Exception as e:
            print(f"⚠️ Ошибка инициализации OpenAI клиента: {e}")
            self.ai_available = False
    else:
        self.ai_available = False
        print("⚠️ OPENROUTER_API_KEY не установлен, AI функции недоступны")
```

## Пошаговая инструкция

### 1. Загрузите исправленные файлы через SFTP:

- `app.py` (исправлен CORS)
- `shared_services/recommender_service.py` (исправлена инициализация OpenAI)

### 2. Проверьте права доступа:

```bash
chmod 644 app.py
chmod 644 shared_services/recommender_service.py
```

### 3. Проверьте зависимости:

```bash
pip install --upgrade flask-cors openai
```

### 4. Проверьте переменные окружения:

```bash
echo $OPENROUTER_API_KEY
```

### 5. Тестирование запуска:

#### Проверьте синтаксис Python:

```bash
python3 -m py_compile app.py
python3 -m py_compile shared_services/recommender_service.py
```

#### Проверьте импорты:

```bash
python3 -c "from shared_services import RecommenderService; print('Import OK')"
```

## Альтернативные решения

### Если проблема с OpenAI продолжается:

#### 1. Отключить AI функции полностью:

```python
# В shared_services/recommender_service.py
def __init__(self):
    """Инициализация сервиса."""
    self.ai_available = False  # Принудительно отключить AI
    print("⚠️ AI функции отключены для совместимости")
```

#### 2. Использовать более старую версию OpenAI:

```bash
pip install openai==0.28.0
```

#### 3. Проверить версию httpx:

```bash
pip install --upgrade httpx
```

### Если проблема с Flask-CORS продолжается:

#### 1. Обновить Flask-CORS:

```bash
pip install --upgrade flask-cors
```

#### 2. Использовать альтернативную настройку CORS:

```python
from flask_cors import CORS

# Простая настройка без дополнительных параметров
CORS(app)
```

## Проверка исправлений

### 1. Проверьте логи ошибок:

```bash
tail -f logs/error.log
```

### 2. Проверьте доступность приложения:

```bash
curl -I https://ingwvrvs.beget.tech/
```

### 3. Проверьте API эндпоинты:

```bash
curl "https://ingwvrvs.beget.tech/api/v1/games"
```

## Ожидаемый результат

После исправлений:

- ✅ Flask приложение запускается без ошибок
- ✅ CORS настроен корректно
- ✅ OpenAI клиент инициализируется с обработкой ошибок
- ✅ AI функции работают или gracefully fallback к простым рекомендациям
- ✅ Все API эндпоинты доступны

## Дополнительные рекомендации

### 1. Мониторинг логов:

```bash
# Следите за логами в реальном времени
tail -f /home/i/ingwvrvs/ingwvrvs.beget.tech/logs/error.log
```

### 2. Проверка переменных окружения:

```bash
# Убедитесь, что все необходимые переменные установлены
env | grep -E "(OPENROUTER|FLASK|DATABASE)"
```

### 3. Тестирование AI функций:

```bash
# Проверьте, работают ли AI рекомендации
curl -X POST https://ingwvrvs.beget.tech/api/v1/recommendations/generate \
  -H "Content-Type: application/json" \
  -d '{"query": "шутеры"}'
```

**После применения исправлений приложение должно запуститься успешно!**

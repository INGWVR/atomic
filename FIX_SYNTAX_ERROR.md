# Исправление синтаксической ошибки 'await' outside async function

## Проблема

```
SyntaxError: 'await' outside async function
File "/home/i/ingwvrvs/ingwvrvs.beget.tech/shared_services/prompts_service.py", line 61
    template = await self.get_prompt_by_id(prompt_id)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
```

## Причина

В методе `get_prompt_template` остался `await` после того, как метод был сделан синхронным.

## Решение

Убрал `await` из синхронного метода.

## Исправление

### В файле `shared_services/prompts_service.py`:

```python
# Было:
def get_prompt_template(self, prompt_id: str) -> str:
    template = await self.get_prompt_by_id(prompt_id)
    return template or ""

# Стало:
def get_prompt_template(self, prompt_id: str) -> str:
    template = self.get_prompt_by_id(prompt_id)
    return template or ""
```

## Пошаговая инструкция

### 1. Загрузите исправленный файл через SFTP

- `shared_services/prompts_service.py`

### 2. Проверьте права доступа

```bash
chmod 644 shared_services/prompts_service.py
```

### 3. Проверьте синтаксис Python

```bash
python3 -m py_compile shared_services/prompts_service.py
```

### 4. Тестирование

После загрузки файла приложение должно запуститься без ошибок.

## Проверка всех файлов

### Убедитесь, что нет других async/await проблем:

```bash
# Проверьте синтаксис всех файлов
python3 -m py_compile shared_services/catalog_service.py
python3 -m py_compile shared_services/prompts_service.py
python3 -m py_compile shared_services/cart_service.py

# Проверьте импорты
python3 -c "from shared_services import CatalogService, PromptsService, CartService; print('Все сервисы загружены успешно')"
```

## Результат

После исправления:

- ✅ Приложение запустится без синтаксических ошибок
- ✅ Все API эндпоинты будут работать
- ✅ Сайт будет функционировать корректно

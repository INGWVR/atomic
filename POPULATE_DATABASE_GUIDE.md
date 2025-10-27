# Заполнение базы данных данными

## Существующий скрипт

У вас уже есть готовый скрипт `populate_database.py` для заполнения базы данных тестовыми данными.

### Что создает скрипт:

- **8 разработчиков** (Mundfish, CD Projekt RED, FromSoftware, Valve Corporation, и др.)
- **10 жанров** (Action, RPG, Shooter, Adventure, Strategy, и др.)
- **4 платформы** (PC, PlayStation, Xbox, Nintendo Switch)
- **8 игр** (Atomic Heart, Cyberpunk 2077, Elden Ring, и др.)

## Способы заполнения базы данных

### 1. Использование существующего скрипта (РЕКОМЕНДУЕТСЯ)

#### На локальной машине:

```bash
# Убедитесь, что у вас установлены зависимости
pip install -r requirements_flask.txt

# Запустите скрипт
python populate_database.py
```

#### На сервере beget.com:

```bash
# Подключитесь к серверу
ssh ingwvrvs_atomic@ingwvrvs.beget.tech

# Перейдите в директорию проекта
cd /home/i/ingwvrvs/ingwvrvs.beget.tech/public_html

# Запустите скрипт
python3 populate_database.py
```

### 2. Через админ-панель

После запуска сайта можно использовать админ-панель:

- `https://ingwvrvs.beget.tech/admin/admin.html`
- Добавлять игры, разработчиков, жанры и платформы через веб-интерфейс

### 3. Через API эндпоинты

Можно добавлять данные через API запросы:

#### Добавить разработчика:

```bash
curl -X POST https://ingwvrvs.beget.tech/api/v1/developers \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Новый разработчик",
    "description": "Описание разработчика"
  }'
```

#### Добавить игру:

```bash
curl -X POST https://ingwvrvs.beget.tech/api/v1/games \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Новая игра",
    "description": "Описание игры",
    "price": 999.99,
    "developer_id": "developer-id",
    "genres": ["genre-id-1", "genre-id-2"],
    "platforms": ["platform-id-1"]
  }'
```

## Пошаговая инструкция для beget.com

### Шаг 1: Подготовка

```bash
# Подключитесь к серверу
ssh ingwvrvs_atomic@ingwvrvs.beget.tech

# Перейдите в директорию проекта
cd /home/i/ingwvrvs/ingwvrvs.beget.tech/public_html

# Проверьте, что файл существует
ls -la populate_database.py
```

### Шаг 2: Проверка зависимостей

```bash
# Проверьте Python
python3 --version

# Проверьте установленные пакеты
pip3 list | grep -E "(Flask|SQLAlchemy|pydantic)"
```

### Шаг 3: Запуск скрипта

```bash
# Запустите скрипт заполнения
python3 populate_database.py
```

### Шаг 4: Проверка результата

```bash
# Проверьте, что данные добавились
python3 -c "
from database import get_db_session
from database.models import Game, Developer, Genre, Platform

db = get_db_session()
print(f'Игр: {db.query(Game).count()}')
print(f'Разработчиков: {db.query(Developer).count()}')
print(f'Жанров: {db.query(Genre).count()}')
print(f'Платформ: {db.query(Platform).count()}')
db.close()
"
```

## Альтернативные скрипты

### Создайте `populate_minimal.py` для минимальных данных:

```python
"""
Минимальное заполнение базы данных для тестирования.
"""

import sys
import os
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

from database import init_database, get_db_session
from database.models import Developer, Genre, Platform, Game

def populate_minimal():
    """Минимальное заполнение базы данных."""

    print("🎮 Минимальное заполнение базы данных")

    init_database()

    with get_db_session() as session:
        # Создаем одного разработчика
        developer = Developer("Test Developer", "Тестовый разработчик")
        session.add(developer)
        session.commit()

        # Создаем один жанр
        genre = Genre("Action", "Динамичные игры", "action")
        session.add(genre)
        session.commit()

        # Создаем одну платформу
        platform = Platform("PC", "pc", "Персональные компьютеры")
        session.add(platform)
        session.commit()

        # Создаем одну игру
        game = Game(
            title="Test Game",
            developer_id=developer.id,
            price=Decimal("999.00"),
            description="Тестовая игра для проверки функциональности"
        )
        game.add_genre(genre)
        game.add_platform(platform)
        game.set_as_featured()

        session.add(game)
        session.commit()

        print("✅ Минимальные данные добавлены!")

if __name__ == "__main__":
    populate_minimal()
```

### Создайте `populate_from_csv.py` для импорта из CSV:

```python
"""
Заполнение базы данных из CSV файла.
"""

import csv
import sys
import os
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

from database import init_database, get_db_session
from database.models import Developer, Genre, Platform, Game

def populate_from_csv(csv_file):
    """Заполнение базы данных из CSV файла."""

    print(f"📊 Заполнение базы данных из {csv_file}")

    init_database()

    with get_db_session() as session:
        with open(csv_file, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)

            for row in reader:
                # Создаем разработчика
                developer = Developer(
                    name=row['developer_name'],
                    description=row.get('developer_description', '')
                )
                session.add(developer)
                session.commit()

                # Создаем жанр
                genre = Genre(
                    name=row['genre_name'],
                    description=row.get('genre_description', ''),
                    slug=row['genre_slug']
                )
                session.add(genre)
                session.commit()

                # Создаем игру
                game = Game(
                    title=row['title'],
                    developer_id=developer.id,
                    price=Decimal(row['price']),
                    description=row['description']
                )
                game.add_genre(genre)
                session.add(game)
                session.commit()

                print(f"✅ Добавлена игра: {row['title']}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        populate_from_csv(sys.argv[1])
    else:
        print("Использование: python populate_from_csv.py games.csv")
```

## Создание CSV файла для импорта

### Создайте `games.csv`:

```csv
title,developer_name,developer_description,genre_name,genre_description,genre_slug,price,description
"Atomic Heart","Mundfish","Российская студия","Action","Динамичные игры","action","1999.00","Альтернативная реальность СССР"
"Cyberpunk 2077","CD Projekt RED","Польская студия","RPG","Ролевые игры","rpg","2499.00","Откройте для себя мир Найт-Сити"
"Elden Ring","FromSoftware","Японская студия","RPG","Ролевые игры","rpg","2999.00","НОВАЯ ФЭНТЕЗИЙНАЯ RPG-ИГРА"
```

## Проверка заполнения

### Проверьте через API:

```bash
# Проверьте игры
curl https://ingwvrvs.beget.tech/api/v1/games

# Проверьте рекомендуемые игры
curl https://ingwvrvs.beget.tech/api/v1/games/featured

# Проверьте разработчиков
curl https://ingwvrvs.beget.tech/api/v1/developers
```

### Проверьте через сайт:

- `https://ingwvrvs.beget.tech/` - главная страница с играми
- `https://ingwvrvs.beget.tech/admin/admin.html` - админ-панель

## Отладка

### Если скрипт не работает:

```bash
# Проверьте логи ошибок
python3 populate_database.py 2>&1 | tee populate.log

# Проверьте подключение к БД
python3 -c "from database import get_db_session; print('DB OK')"

# Проверьте модели
python3 -c "from database.models import Game; print('Models OK')"
```

## Результат

После заполнения базы данных:

- ✅ Сайт будет показывать игры
- ✅ API эндпоинты будут возвращать данные
- ✅ Админ-панель будет работать с данными
- ✅ Рекомендации будут функционировать

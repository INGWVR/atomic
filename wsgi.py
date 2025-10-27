"""
WSGI entry point для развертывания Atomic Store Flask App на beget.com.
Оптимизировано для хостинга beget.com.
"""

import os
import sys
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Добавляем пути для beget.com
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Для beget.com может потребоваться добавить путь к домену
# Раскомментируйте следующую строку если возникнут проблемы с импортами
# sys.path.append('/home/u/username/domain.com')

# Импортируем Flask приложение
from app import app, init_app

# Инициализация при импорте (для WSGI)
try:
    init_app()
except Exception as e:
    print(f"Ошибка инициализации: {e}")

# WSGI приложение (обязательно для beget.com)
application = app

if __name__ == "__main__":
    # Для локального тестирования
    app.run(host="0.0.0.0", port=5000, debug=True)

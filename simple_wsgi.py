"""
Простой WSGI entry point для beget.com.
Избегает конфликтов с существующей папкой app/.
"""

import os
import sys
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Добавляем пути
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Импортируем приложение как модуль
exec(open(os.path.join(current_dir, 'app.py')).read())

# WSGI приложение
application = app

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

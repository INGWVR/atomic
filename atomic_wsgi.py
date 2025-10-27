"""
WSGI entry point для развертывания Atomic Store Flask App на beget.com.
Альтернативная версия с другим именем для избежания конфликтов.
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

# Импортируем Flask приложение напрямую из файла
try:
    # Способ 1: Прямой импорт модуля
    import importlib.util
    app_path = os.path.join(current_dir, "app.py")
    spec = importlib.util.spec_from_file_location("atomic_flask_app", app_path)
    flask_app_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(flask_app_module)
    
    app = flask_app_module.app
    init_app = flask_app_module.init_app
    
except Exception as e:
    print(f"Ошибка импорта через importlib: {e}")
    
    # Способ 2: Альтернативный импорт
    try:
        # Переименовываем app.py во время выполнения
        import shutil
        temp_app_path = os.path.join(current_dir, "atomic_app.py")
        shutil.copy2(app_path, temp_app_path)
        
        # Импортируем переименованный файл
        import atomic_app
        app = atomic_app.app
        init_app = atomic_app.init_app
        
        # Удаляем временный файл
        os.remove(temp_app_path)
        
    except Exception as e2:
        print(f"Ошибка альтернативного импорта: {e2}")
        raise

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

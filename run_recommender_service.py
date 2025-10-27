"""
Скрипт для запуска AI Recommendations Service
"""

import os
import sys
import subprocess
from pathlib import Path
from dotenv import load_dotenv

def main():
    """Запуск рекомендательного сервиса"""
    
    # Загрузка переменных окружения из .env файла
    load_dotenv()
    
    # Проверяем наличие переменной окружения
    if not os.getenv("OPENROUTER_API_KEY"):
        print("❌ ОШИБКА: Не установлена переменная окружения OPENROUTER_API_KEY")
        print("Установите ключ API для OpenRouter:")
        print("В PowerShell: $env:OPENROUTER_API_KEY='your_api_key_here'")
        print("Или создайте файл .env с содержимым:")
        print("OPENROUTER_API_KEY=your_api_key_here")
        sys.exit(1)
    
    # Путь к файлу сервиса
    service_path = Path(__file__).parent / "services" / "recommender" / "main.py"
    
    if not service_path.exists():
        print(f"❌ ОШИБКА: Файл сервиса не найден: {service_path}")
        sys.exit(1)
    
    print("🚀 Запуск AI Recommendations Service...")
    print("📍 URL: http://localhost:8004")
    print("📚 API Docs: http://localhost:8004/docs")
    print("🔧 Health Check: http://localhost:8004/health")
    print()
    
    try:
        # Определяем путь к Python в виртуальном окружении
        venv_python = Path(__file__).parent / ".venv" / "Scripts" / "python.exe"
        
        if venv_python.exists():
            print("🔄 Используется виртуальное окружение")
            python_executable = str(venv_python)
        else:
            print("⚠️ Виртуальное окружение не найдено, используется системный Python")
            python_executable = sys.executable
        
        # Запускаем сервис
        subprocess.run([
            python_executable, "-m", "uvicorn", 
            "services.recommender.main:app",
            "--host", "0.0.0.0",
            "--port", "8004",
            "--reload"
        ], cwd=Path(__file__).parent)
        
    except KeyboardInterrupt:
        print("\n🛑 Сервис остановлен пользователем")
    except Exception as e:
        print(f"❌ ОШИБКА при запуске сервиса: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()


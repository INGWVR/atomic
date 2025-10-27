#!/usr/bin/env python3
"""
Скрипт для запуска микросервиса управления промптами.

Запускает сервис управления промптами на порту 8006.
"""

import uvicorn
import sys
import os

# Добавляем корневую директорию в Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    """Запуск сервиса управления промптами."""
    print("🤖 Запуск микросервиса управления промптами...")
    print("📍 URL: http://localhost:8006")
    print("📋 Документация API: http://localhost:8006/docs")
    print("🏥 Health check: http://localhost:8006/health")
    print("-" * 50)
    
    try:
        uvicorn.run(
            "services.prompts-manager.main:app",
            host="0.0.0.0",
            port=8006,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Сервис управления промптами остановлен")
    except Exception as e:
        print(f"❌ Ошибка при запуске сервиса управления промптами: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()


"""
Скрипт запуска сервиса каталога игр.
Порт: 8000
"""

import sys
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Добавляем текущую директорию в Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("CATALOG_PORT", 8000))
    
    print("=" * 60)
    print("🎮 Запуск Catalog Service (Сервис каталога игр)")
    print("=" * 60)
    print(f"📌 Порт: {port}")
    print(f"📖 Документация: http://localhost:{port}/docs")
    print(f"🏥 Health check: http://localhost:{port}/health")
    print("=" * 60)
    print()
    
    uvicorn.run(
        "services.catalog.main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )


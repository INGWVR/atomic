"""
Скрипт запуска микросервиса заказов для Атомной Лавки.
"""

import uvicorn
import sys
import os

# Добавляем родительскую директорию в путь для импорта
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("=" * 60)
    print("⚛️  ЗАПУСК ORDERS SERVICE - Атомная Лавка")
    print("=" * 60)
    print("Порт: 8002")
    print("Docs: http://localhost:8002/docs")
    print("=" * 60)
    
    uvicorn.run(
        "services.orders.main:app",
        host="0.0.0.0",
        port=8002,
        reload=True,
        log_level="info"
    )


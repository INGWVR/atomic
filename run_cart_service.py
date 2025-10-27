"""
Скрипт запуска микросервиса корзины для Атомной Лавки.
"""

import uvicorn
import sys
import os

# Добавляем родительскую директорию в путь для импорта
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("=" * 60)
    print("⚛️  ЗАПУСК CART SERVICE - Атомная Лавка")
    print("=" * 60)
    print("Порт: 8001")
    print("Docs: http://localhost:8001/docs")
    print("=" * 60)
    
    uvicorn.run(
        "services.cart.main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )


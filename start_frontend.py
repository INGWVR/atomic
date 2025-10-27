"""
Скрипт запуска фронтенда (HTTP сервер).
Порт: 8080
"""

import sys
import os
import http.server
import socketserver
from pathlib import Path

if __name__ == "__main__":
    # Переходим в директорию src
    src_dir = Path(__file__).parent / "src"
    os.chdir(src_dir)
    
    PORT = 8080
    
    print("=" * 60)
    print("🌐 Запуск Frontend Server (Веб-сервер)")
    print("=" * 60)
    print(f"📌 Порт: {PORT}")
    print(f"🏠 Главная страница: http://localhost:{PORT}/")
    print(f"🎮 Каталог игр: http://localhost:{PORT}/index.html")
    print(f"🔍 Поиск: http://localhost:{PORT}/search.html")
    print("=" * 60)
    print()
    
    Handler = http.server.SimpleHTTPRequestHandler
    
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"✅ Сервер запущен на порту {PORT}")
        print("⏹️  Для остановки нажмите Ctrl+C")
        print()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n")
            print("🛑 Сервер остановлен")


"""
WSGI entry point для развертывания Atomic Store Flask App на beget.com.
Оптимизировано для хостинга beget.com.
"""

import os
import sys

# Добавляем пути для beget.com
sys.path.append('/home/i/ingwvrvs/atomic.beget.tech')
sys.path.append('/home/i/ingwvrvs/atomic.beget.tech/.local/lib/python3.10/site-packages')

from app import app as application
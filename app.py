"""
Flask приложение для Atomic Store.
Монолитное приложение, объединяющее все сервисы для развертывания на WSGI-хостинге.
"""

import os
import sys
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from werkzeug.exceptions import BadRequest, NotFound, InternalServerError
from contextlib import contextmanager
from sqlalchemy.orm import Session
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Добавляем текущую директорию в Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Импорты для работы с базой данных
from database import init_database, get_db_session
from shared_services import CatalogService, PromptsService, CartService, RecommenderService, AuthService

# Создаем Flask приложение
app = Flask(__name__, 
           static_folder='src',
           static_url_path='',
           template_folder='src')

# ============================================================================
# НАСТРОЙКА ЛОГИРОВАНИЯ
# ============================================================================

# Создаем директорию для логов если её нет
if not os.path.exists('logs'):
    os.makedirs('logs')

# Настройка логирования в файл
file_handler = RotatingFileHandler(
    'logs/app.log',
    maxBytes=10 * 1024 * 1024,  # 10 MB
    backupCount=5,
    encoding='utf-8'
)

# Настройка вывода в консоль
console_handler = logging.StreamHandler()

# Формат логов
formatter = logging.Formatter(
    '[%(asctime)s] %(levelname)s in %(module)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
file_handler.setFormatter(formatter)
file_handler.setLevel(logging.DEBUG)

console_handler.setFormatter(formatter)
console_handler.setLevel(logging.INFO)

# Добавляем обработчики к Flask logger
app.logger.addHandler(file_handler)
app.logger.addHandler(console_handler)
app.logger.setLevel(logging.DEBUG)

# Также настраиваем root logger
root_logger = logging.getLogger()
root_logger.addHandler(file_handler)
root_logger.addHandler(console_handler)
root_logger.setLevel(logging.DEBUG)

# Настраиваем логгер для shared_services (рекомендации, AI)
shared_services_logger = logging.getLogger('shared_services')
shared_services_logger.addHandler(file_handler)
shared_services_logger.addHandler(console_handler)
shared_services_logger.setLevel(logging.DEBUG)

app.logger.info("🚀 Atomic Store запущен! Логирование настроено в logs/app.log")

# Настройка MIME типов для статических файлов
@app.after_request
def after_request(response):
    """Устанавливаем правильные MIME типы для статических файлов."""
    if request.endpoint == 'static':
        if request.path.endswith('.css'):
            response.headers['Content-Type'] = 'text/css'
        elif request.path.endswith('.js'):
            response.headers['Content-Type'] = 'application/javascript'
        elif request.path.endswith('.svg'):
            response.headers['Content-Type'] = 'image/svg+xml'
        elif request.path.endswith(('.png', '.jpg', '.jpeg', '.gif')):
            response.headers['Content-Type'] = f'image/{request.path.split(".")[-1]}'
    return response

# Настройка CORS для фронтенда
CORS(app, origins=["*"])

# Инициализация сервисов
catalog_service = CatalogService()
prompts_service = PromptsService()
cart_service = CartService()
recommender_service = RecommenderService()
auth_service = AuthService()


@contextmanager
def get_db():
    """
    Контекстный менеджер для получения сессии базы данных.
    Аналог Depends(get_db) из FastAPI.
    """
    db = get_db_session()
    try:
        yield db
    finally:
        db.close()


def init_app():
    """Инициализация приложения при запуске."""
    try:
        init_database()
        print("[OK] Flask App: База данных инициализирована")
    except Exception as e:
        print(f"[ERROR] Flask App: Ошибка инициализации БД: {e}")


# ============================================================================
# ОБРАБОТЧИКИ ОШИБОК
# ============================================================================

@app.errorhandler(400)
def bad_request(error):
    return jsonify({
        "error": "BAD_REQUEST",
        "message": str(error.description),
        "timestamp": None
    }), 400


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "NOT_FOUND", 
        "message": "Ресурс не найден",
        "timestamp": None
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "error": "INTERNAL_SERVER_ERROR",
        "message": "Внутренняя ошибка сервера",
        "timestamp": None
    }), 500


# ============================================================================
# СТАТИЧЕСКИЕ ФАЙЛЫ И ШАБЛОНЫ
# ============================================================================

@app.route('/')
def index():
    """Главная страница."""
    return send_from_directory('src', 'index.html')


@app.route('/components/<path:filename>')
def serve_component(filename):
    """Обслуживание компонентов HTML."""
    return send_from_directory(os.path.join('src', 'components'), filename)

@app.route('/<path:filename>')
def static_files(filename):
    """Обслуживание статических файлов."""
    return send_from_directory('src', filename)


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.route('/health')
def health_check():
    """Проверка состояния приложения."""
    return jsonify({
        "status": "healthy",
        "service": "atomic-store-flask",
        "version": "1.0.0",
        "timestamp": None
    })


# ============================================================================
# КАТАЛОГ ИГР - API ЭНДПОИНТЫ
# ============================================================================

@app.route('/api/v1/games', methods=['GET'])
def get_games():
    """Получить список всех игр."""
    try:
        # Получаем параметры запроса
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 50))
        developer_id = request.args.get('developer_id')
        genre_slug = request.args.get('genre_slug')
        platform_slug = request.args.get('platform_slug')
        is_featured = request.args.get('is_featured')
        min_price = request.args.get('min_price')
        max_price = request.args.get('max_price')
        search = request.args.get('search')
        
        # Получаем игры через shared_services
        games = catalog_service.get_games()
        
        # Применяем фильтры (упрощенная версия)
        if developer_id:
            games = [g for g in games if g.get('developer', {}).get('id') == developer_id]
        
        # Фильтрация по жанру
        if genre_slug:
            games = [g for g in games if any(
                genre.get('slug') == genre_slug 
                for genre in g.get('genres', [])
            )]
        
        # Фильтрация по платформе
        if platform_slug:
            games = [g for g in games if any(
                platform.get('slug') == platform_slug 
                for platform in g.get('platforms', [])
            )]
        
        if is_featured is not None:
            featured = is_featured.lower() == 'true'
            games = [g for g in games if g.get('is_featured') == featured]
        if min_price is not None:
            games = [g for g in games if g.get('price', 0) >= float(min_price)]
        if max_price is not None:
            games = [g for g in games if g.get('price', 0) <= float(max_price)]
        if search:
            search_lower = search.lower()
            games = [g for g in games if 
                    search_lower in g.get('title', '').lower() or
                    search_lower in g.get('description', '').lower() or
                    search_lower in g.get('developer', {}).get('name', '').lower()]
        
        # Применяем пагинацию
        total_count = len(games)
        offset = (page - 1) * page_size
        games = games[offset:offset + page_size]
        
        return jsonify({
            "games": games,
            "total_count": total_count,
            "page": page,
            "page_size": page_size,
            "has_next": offset + page_size < total_count,
            "has_previous": page > 1
        })
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения игр: {str(e)}"
        }), 500


@app.route('/api/v1/games/<game_id>', methods=['GET'])
def get_game(game_id):
    """Получить игру по ID."""
    try:
        game = catalog_service.get_game_by_id(game_id)
        
        if not game:
            return jsonify({
                "error": "NOT_FOUND",
                "message": f"Игра с ID {game_id} не найдена"
            }), 404
        
        return jsonify(game)
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения игры: {str(e)}"
        }), 500


@app.route('/api/v1/games/featured', methods=['GET'])
def get_featured_games():
    """Получить рекомендуемые игры."""
    try:
        limit = int(request.args.get('limit', 10))
        
        games = catalog_service.get_games()
        featured_games = [g for g in games if g.get('is_featured', False)][:limit]
        
        return jsonify(featured_games)
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения рекомендуемых игр: {str(e)}"
        }), 500


@app.route('/api/v1/search', methods=['GET'])
def search_games():
    """Поиск игр."""
    try:
        q = request.args.get('q')
        if not q or len(q) < 2:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Поисковый запрос должен содержать минимум 2 символа"
            }), 400
        
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 20))
        
        games = catalog_service.get_games()
        
        # Простой поиск по названию, описанию и разработчику
        search_lower = q.lower()
        filtered_games = [g for g in games if 
                          search_lower in g.get('title', '').lower() or
                          search_lower in g.get('description', '').lower() or
                          search_lower in g.get('developer', {}).get('name', '').lower()]
        
        # Применяем пагинацию
        total_count = len(filtered_games)
        offset = (page - 1) * page_size
        filtered_games = filtered_games[offset:offset + page_size]
        
        return jsonify({
            "games": filtered_games,
            "total_count": total_count,
            "page": page,
            "page_size": page_size,
            "has_next": offset + page_size < total_count,
            "has_previous": page > 1
        })
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка поиска: {str(e)}"
        }), 500


@app.route('/api/v1/genres', methods=['GET'])
def get_genres():
    """Получить список всех жанров."""
    try:
        # Получаем жанры из базы данных через CatalogService
        db = get_db_session()
        try:
            from database.models import Genre
            genres_db = db.query(Genre).filter(
                Genre.is_active == True
            ).order_by(Genre.sort_order, Genre.name).all()
            
            genres = [
                {
                    "id": genre.id,
                    "name": genre.name,
                    "slug": genre.slug,
                    "description": genre.description,
                    "is_active": genre.is_active,
                    "sort_order": genre.sort_order
                }
                for genre in genres_db
            ]
            
            return jsonify(genres)
        finally:
            db.close()
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения жанров: {str(e)}"
        }), 500


@app.route('/api/v1/platforms', methods=['GET'])
def get_platforms():
    """Получить список всех платформ."""
    try:
        # Получаем платформы из базы данных
        db = get_db_session()
        try:
            from database.models import Platform
            platforms_db = db.query(Platform).filter(
                Platform.is_active == True
            ).order_by(Platform.name).all()
            
            platforms = [
                {
                    "id": platform.id,
                    "name": platform.name,
                    "slug": platform.slug
                }
                for platform in platforms_db
            ]
            
            return jsonify(platforms)
        finally:
            db.close()
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения платформ: {str(e)}"
        }), 500


@app.route('/api/v1/games', methods=['POST'])
def create_game():
    """Создать новую игру в каталоге."""
    try:
        data = request.get_json()
        
        if not data or 'title' not in data:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Необходимо указать название игры (title)"
            }), 400
        
        app.logger.info(f"🎮 Создание игры: {data.get('title')}")
        app.logger.debug(f"🔧 DEBUG: Данные игры: {data}")
        
        # Создаем игру через CatalogService
        game = catalog_service.create_game(data)
        
        if not game:
            app.logger.error(f"❌ CatalogService вернул None при создании игры")
            return jsonify({
                "error": "INTERNAL_SERVER_ERROR",
                "message": "Не удалось создать игру"
            }), 500
        
        app.logger.info(f"✅ Игра создана успешно: {game.get('id')}")
        return jsonify(game), 201
        
    except Exception as e:
        app.logger.exception(f"❌ Ошибка создания игры:")
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка создания игры: {str(e)}"
        }), 500


@app.route('/api/v1/games/<game_id>', methods=['PUT'])
def update_game(game_id):
    """Обновить игру в каталоге."""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Отсутствуют данные для обновления"
            }), 400
        
        # Обновляем игру через CatalogService
        game = catalog_service.update_game(game_id, data)
        
        if not game:
            return jsonify({
                "error": "NOT_FOUND",
                "message": f"Игра с ID {game_id} не найдена"
            }), 404
        
        return jsonify(game)
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка обновления игры: {str(e)}"
        }), 500


@app.route('/api/v1/games/<game_id>', methods=['DELETE'])
def delete_game(game_id):
    """Удалить игру из каталога (мягкое удаление)."""
    try:
        # Удаляем игру через CatalogService
        success = catalog_service.delete_game(game_id)
        
        if not success:
            return jsonify({
                "error": "NOT_FOUND",
                "message": f"Игра с ID {game_id} не найдена"
            }), 404
        
        return jsonify({
            "message": f"Игра {game_id} успешно удалена"
        }), 204
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка удаления игры: {str(e)}"
        }), 500


@app.route('/api/v1/developers', methods=['GET'])
def get_developers():
    """Получить список всех разработчиков."""
    try:
        developers = catalog_service.get_all_developers()
        return jsonify(developers)
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения разработчиков: {str(e)}"
        }), 500


@app.route('/api/v1/developers', methods=['POST'])
def create_developer():
    """Создать нового разработчика."""
    try:
        data = request.get_json()
        
        if not data or 'name' not in data:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Необходимо указать имя разработчика (name)"
            }), 400
        
        # Создаем разработчика через CatalogService
        developer = catalog_service.create_developer(data)
        
        if not developer:
            return jsonify({
                "error": "INTERNAL_SERVER_ERROR",
                "message": "Не удалось создать разработчика"
            }), 500
        
        return jsonify(developer), 201
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка создания разработчика: {str(e)}"
        }), 500


# ============================================================================
# КОРЗИНА - API ЭНДПОИНТЫ
# ============================================================================

@app.route('/api/v1/cart/calculate', methods=['POST'])
def calculate_cart():
    """Расчет стоимости корзины."""
    try:
        data = request.get_json()
        
        if not data or 'items' not in data:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Отсутствуют данные корзины"
            }), 400
        
        # Преобразуем данные в формат CartCalculateRequestSchema
        from shared_services.schemas import CartCalculateRequestSchema, CartItemRequestSchema
        
        items = [
            CartItemRequestSchema(game_id=item['game_id'], quantity=item['quantity'])
            for item in data['items']
        ]
        
        cart_request = CartCalculateRequestSchema(items=items)
        
        # Рассчитываем корзину через shared_services
        result = cart_service.calculate_cart(cart_request)
        
        # Преобразуем результат в словарь для JSON
        return jsonify({
            "items": [
                {
                    "game_id": item.game_id,
                    "title": item.title,
                    "price": float(item.price),
                    "quantity": item.quantity,
                    "subtotal": float(item.subtotal)
                }
                for item in result.items
            ],
            "total_price": float(result.total_price),
            "total_items": result.total_items
        })
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка расчета корзины: {str(e)}"
        }), 500


# ============================================================================
# ЗАКАЗЫ - API ЭНДПОИНТЫ
# ============================================================================

@app.route('/api/v1/orders', methods=['POST'])
def create_order():
    """Создание нового заказа."""
    try:
        data = request.get_json()
        
        if not data or 'items' not in data:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Отсутствуют данные заказа"
            }), 400
        
        # Валидируем корзину через cart_service
        from shared_services.schemas import CartCalculateRequestSchema, CartItemRequestSchema
        
        items = [
            CartItemRequestSchema(game_id=item['game_id'], quantity=item['quantity'])
            for item in data['items']
        ]
        
        cart_request = CartCalculateRequestSchema(items=items)
        validated_cart = cart_service.calculate_cart(cart_request)
        
        if not validated_cart.items:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Корзина пуста или не содержит доступных игр"
            }), 400
        
        # Создаем заказ в базе данных
        with get_db() as db:
            from database.models import Order, OrderItem
            
            order = Order(total_price=validated_cart.total_price)
            db.add(order)
            db.flush()  # Получаем ID заказа
            
            # Создаем позиции заказа
            for cart_item in validated_cart.items:
                order_item = OrderItem(
                    order_id=order.id,
                    game_id=cart_item.game_id,
                    title=cart_item.title,
                    price=cart_item.price,
                    quantity=cart_item.quantity
                )
                db.add(order_item)
            
            db.commit()
            db.refresh(order)
            
            return jsonify({
                "order": {
                    "id": order.id,
                    "total_price": float(order.total_price),
                    "created_at": order.created_at.isoformat() if order.created_at else None
                },
                "message": f"Заказ {order.id} успешно создан ⚡"
            }), 201
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка создания заказа: {str(e)}"
        }), 500


@app.route('/api/v1/orders/<order_id>', methods=['GET'])
def get_order(order_id):
    """Получение заказа по ID."""
    try:
        with get_db() as db:
            from database.models import Order
            
            order = db.query(Order).filter(Order.id == order_id).first()
            
            if not order:
                return jsonify({
                    "error": "NOT_FOUND",
                    "message": f"Заказ с ID {order_id} не найден"
                }), 404
            
            return jsonify({
                "id": order.id,
                "total_price": float(order.total_price),
                "created_at": order.created_at.isoformat() if order.created_at else None
            })
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения заказа: {str(e)}"
        }), 500


@app.route('/api/v1/orders', methods=['GET'])
def get_orders():
    """Получение списка заказов."""
    try:
        limit = int(request.args.get('limit', 50))
        offset = int(request.args.get('offset', 0))
        
        with get_db() as db:
            from database.models import Order
            
            orders = db.query(Order).offset(offset).limit(limit).all()
            
            return jsonify([
                {
                    "id": order.id,
                    "total_price": float(order.total_price),
                    "created_at": order.created_at.isoformat() if order.created_at else None
                }
                for order in orders
            ])
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения заказов: {str(e)}"
        }), 500


# ============================================================================
# AI РЕКОМЕНДАЦИИ - API ЭНДПОИНТЫ
# ============================================================================

@app.route('/api/v1/recommendations/generate', methods=['POST'])
def generate_recommendations():
    """Генерация AI рекомендаций."""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Отсутствуют данные запроса"
            }), 400
        
        user_query = data.get('prompt') or data.get('query', '')
        
        if not user_query or not user_query.strip():
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Запрос пользователя не может быть пустым"
            }), 400
        
        # Используем RecommenderService для генерации рекомендаций
        result = recommender_service.generate_ai_recommendations(user_query, limit=5)
        
        return jsonify({
            "recommendations": result.get("recommendations", ""),
            "games": result.get("games", []),
            "timestamp": result.get("timestamp"),
            "catalog_size": len(result.get("games", [])),
            "prompt_source": "recommender-service",
            "query": user_query,
            "ai_powered": result.get("ai_powered", False),
            "fallback": result.get("fallback", False)
        })
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка генерации рекомендаций: {str(e)}"
        }), 500


@app.route('/api/v1/recommendations', methods=['POST'])
def generate_recommendations_alternative():
    """Альтернативный эндпоинт для генерации рекомендаций (короткий URL)."""
    try:
        # Получаем данные из запроса
        data = request.get_json()
        if not data:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Необходимо передать данные в JSON формате"
            }), 400
        
        user_query = data.get('query') or data.get('prompt', '')
        
        if not user_query or not user_query.strip():
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Запрос пользователя не может быть пустым"
            }), 400
        
        # Используем RecommenderService для генерации рекомендаций
        result = recommender_service.generate_ai_recommendations(user_query, limit=4)
        
        return jsonify({
            "recommendations": result.get("recommendations", ""),
            "games": result.get("games", []),
            "timestamp": result.get("timestamp"),
            "catalog_size": len(result.get("games", [])),
            "query": user_query,
            "ai_powered": result.get("ai_powered", False),
            "fallback": result.get("fallback", False)
        })
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка генерации рекомендаций: {str(e)}"
        }), 500


@app.route('/api/v1/recommendations/top-featured', methods=['GET'])
def get_top_featured_games():
    """Получение ТОП-4 игр, рекомендованных AI."""
    try:
        # Используем RecommenderService для получения ТОП игр
        result = recommender_service.get_top_featured_games(limit=4)
        
        return jsonify({
            "games": result.get("games", []),
            "total_count": result.get("total_count", 0),
            "ai_powered": result.get("ai_powered", False),
            "timestamp": result.get("timestamp"),
            "from_cache": False
        })
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения рекомендаций: {str(e)}"
        }), 500


# ============================================================================
# ПРОМПТЫ - API ЭНДПОИНТЫ
# ============================================================================

@app.route('/api/v1/prompts', methods=['GET'])
def get_all_prompts():
    """Получить список всех промптов из базы данных."""
    try:
        prompts = prompts_service.get_all_prompts()
        
        return jsonify({
            "prompts": prompts,
            "total": len(prompts)
        })
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения промптов: {str(e)}"
        }), 500


@app.route('/api/v1/prompts/<prompt_id>', methods=['GET'])
def get_prompt_by_id(prompt_id):
    """Получить промпт по ID."""
    try:
        template = prompts_service.get_prompt_template(prompt_id)
        
        if not template:
            return jsonify({
                "error": "NOT_FOUND",
                "message": f"Промпт с ID '{prompt_id}' не найден"
            }), 404
        
        return jsonify({
            "id": prompt_id,
            "name": f"Промпт {prompt_id}",
            "template": template,
            "created_at": None,
            "updated_at": None
        })
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения промпта: {str(e)}"
        }), 500


@app.route('/api/v1/prompts/<prompt_id>', methods=['PUT'])
def update_prompt(prompt_id):
    """Обновить промпт по ID."""
    try:
        data = request.get_json()
        
        if not data or 'template' not in data:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Отсутствует поле 'template' в запросе"
            }), 400
        
        success = prompts_service.update_prompt(prompt_id, data['template'])
        
        if not success:
            return jsonify({
                "error": "NOT_FOUND",
                "message": f"Промпт с ID '{prompt_id}' не найден"
            }), 404
        
        # Получаем обновленный промпт
        updated_template = prompts_service.get_prompt_template(prompt_id)
        
        return jsonify({
            "id": prompt_id,
            "template": updated_template,
            "message": "Промпт успешно обновлен"
        })
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка обновления промпта: {str(e)}"
        }), 500


@app.route('/api/v1/recommendations/generate-description/<product_id>', methods=['POST'])
def generate_description_orchestrator(product_id):
    """Оркестратор для процесса AI-генерации описания игры."""
    try:
        # Используем RecommenderService для генерации описания
        result = recommender_service.generate_game_description(product_id)
        
        if "error" in result:
            return jsonify(result), 404 if result["error"] == "NOT_FOUND" else 500
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка генерации описания: {str(e)}"
        }), 500


# ============================================================================
# АУТЕНТИФИКАЦИЯ - API ЭНДПОИНТЫ
# ============================================================================

@app.route('/api/v1/auth/register', methods=['POST'])
def register_user():
    """Регистрация нового пользователя."""
    try:
        data = request.get_json()
        
        if not data or 'email' not in data or 'password' not in data:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Необходимо указать email и password"
            }), 400
        
        email = data.get('email')
        password = data.get('password')
        
        # Валидация пройдена, продолжаем регистрацию
        
        # Валидация email
        if not email or '@' not in email:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Некорректный email адрес"
            }), 400
        
        # Валидация пароля
        if not password or len(password) < 6:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Пароль должен содержать минимум 6 символов"
            }), 400
        
        # Проверка максимальной длины пароля (bcrypt ограничение)
        if len(password.encode('utf-8')) > 72:
            app.logger.warning(f"⚠️ Пароль слишком длинный: {len(password.encode('utf-8'))} байт")
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Пароль слишком длинный (максимум 72 байта)"
            }), 400
        
        # Регистрируем пользователя
        # ВАЖНО: Дополнительная проверка на случай если старая версия auth_service используется
        password_bytes_check = password.encode('utf-8')
        
        if len(password_bytes_check) > 72:
            app.logger.error(f"❌ КРИТИЧНО: Пароль > 72 байт но прошел валидацию!")
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Пароль слишком длинный (максимум 72 байта)"
            }), 400
        
        try:
            user = auth_service.register_user(email, password)
            app.logger.info(f"✅ Пользователь успешно зарегистрирован: {email}")
        except RuntimeError as e:
            error_msg = str(e)
            app.logger.error(f"❌ RuntimeError от auth_service: {error_msg}")
            
            # Если это ошибка bcrypt о длине - применяем workaround
            if "72 bytes" in error_msg or "72 byte" in error_msg:
                app.logger.critical("🚨 WORKAROUND: Регистрируем пользователя напрямую из app.py")
                
                # Импортируем что нужно
                from database.models import User
                from passlib.context import CryptContext
                
                # Создаем контекст bcrypt с правильными настройками
                pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
                
                # Хешируем пароль напрямую
                try:
                    # ВАРИАНТ 1: Через bcrypt напрямую (обходим passlib)
                    try:
                        import bcrypt
                        password_bytes = password.encode('utf-8')
                        salt = bcrypt.gensalt()
                        hashed_bytes = bcrypt.hashpw(password_bytes, salt)
                        hashed = hashed_bytes.decode('utf-8')
                        app.logger.info(f"✅ Пароль захеширован через bcrypt (workaround)")
                    except Exception as bcrypt_error:
                        app.logger.error(f"❌ bcrypt workaround failed: {bcrypt_error}")
                        # ВАРИАНТ 2: Через CryptContext
                        hashed = pwd_ctx.hash(password)
                        app.logger.info(f"✅ Пароль захеширован через CryptContext (workaround)")
                    
                    # Создаем пользователя напрямую в БД
                    db = get_db_session()
                    try:
                        new_user = User(
                            email=email.lower().strip(),
                            hashed_password=hashed
                        )
                        db.add(new_user)
                        db.commit()
                        db.refresh(new_user)
                        
                        app.logger.info(f"✅ Пользователь зарегистрирован через workaround: {email}")
                        
                        return jsonify({
                            "id": new_user.id,
                            "email": new_user.email,
                            "created_at": new_user.created_at.isoformat(),
                            "message": "Пользователь успешно зарегистрирован"
                        }), 201
                    finally:
                        db.close()
                        
                except Exception as workaround_error:
                    app.logger.error(f"❌ Workaround failed: {workaround_error}")
                    return jsonify({
                        "error": "INTERNAL_SERVER_ERROR",
                        "message": "Не удалось зарегистрировать пользователя"
                    }), 500
            raise
        except Exception as e:
            app.logger.error(f"❌ Ошибка при вызове auth_service.register_user(): {type(e).__name__}: {e}")
            raise
        
        return jsonify({
            "id": user["id"],
            "email": user["email"],
            "created_at": user["created_at"],
            "message": "Пользователь успешно зарегистрирован"
        }), 201
        
    except ValueError as e:
        app.logger.warning(f"⚠️ ValueError: {e}")
        # ValueError = пользователь с таким email уже существует
        return jsonify({
            "error": "CONFLICT",
            "message": str(e)
        }), 409
    except RuntimeError as e:
        error_msg = str(e)
        app.logger.error(f"❌ RuntimeError: {error_msg}")
        # RuntimeError может быть либо валидацией пароля, либо недоступностью сервиса
        if "Security модуль недоступен" in error_msg:
            return jsonify({
                "error": "SERVICE_UNAVAILABLE",
                "message": error_msg
            }), 503
        else:
            # Ошибка валидации пароля (слишком длинный и т.д.)
            return jsonify({
                "error": "BAD_REQUEST",
                "message": error_msg
            }), 400
    except Exception as e:
        app.logger.exception(f"❌ Неожиданная ошибка регистрации:")
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка регистрации: {str(e)}"
        }), 500


@app.route('/api/v1/auth/token', methods=['POST'])
def login_user():
    """Аутентификация пользователя и получение токена."""
    try:
        data = request.get_json()
        
        if not data or 'email' not in data or 'password' not in data:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Необходимо указать email и password"
            }), 400
        
        email = data.get('email')
        password = data.get('password')
        
        # Пытаемся аутентифицировать через auth_service
        try:
            user = auth_service.authenticate_user(email, password)
            
            if not user:
                return jsonify({
                    "error": "UNAUTHORIZED",
                    "message": "Неверный email или пароль"
                }), 401
            
            # Создаем токен доступа
            access_token = auth_service.create_access_token(user)
            
            return jsonify({
                "access_token": access_token,
                "token_type": "bearer"
            })
            
        except Exception as auth_error:
            error_msg = str(auth_error)
            
            # Если это ошибка bcrypt о длине - применяем workaround
            if "72 bytes" in error_msg or "72 byte" in error_msg:
                app.logger.critical("🚨 WORKAROUND LOGIN: Проверяем пароль напрямую через bcrypt")
                
                from database.models import User
                import bcrypt
                
                # Получаем пользователя из БД напрямую
                db = get_db_session()
                try:
                    user = db.query(User).filter(User.email == email.lower().strip()).first()
                    
                    if not user:
                        return jsonify({
                            "error": "UNAUTHORIZED",
                            "message": "Неверный email или пароль"
                        }), 401
                    
                    # Проверяем пароль через bcrypt напрямую
                    password_bytes = password.encode('utf-8')
                    hashed_bytes = user.hashed_password.encode('utf-8')
                    
                    if bcrypt.checkpw(password_bytes, hashed_bytes):
                        app.logger.info(f"✅ Пользователь аутентифицирован через workaround: {email}")
                        
                        # Преобразуем User объект в словарь для create_access_token
                        user_dict = {
                            "id": user.id,
                            "email": user.email,
                            "created_at": user.created_at.isoformat() if user.created_at else None
                        }
                        
                        # Создаем токен доступа
                        access_token = auth_service.create_access_token(user_dict)
                        
                        return jsonify({
                            "access_token": access_token,
                            "token_type": "bearer"
                        })
                    else:
                        return jsonify({
                            "error": "UNAUTHORIZED",
                            "message": "Неверный email или пароль"
                        }), 401
                        
                finally:
                    db.close()
            
            # Если это не ошибка bcrypt - пробрасываем дальше
            raise
        
    except RuntimeError as e:
        return jsonify({
            "error": "SERVICE_UNAVAILABLE",
            "message": str(e)
        }), 503
    except Exception as e:
        app.logger.exception("❌ Ошибка при входе:")
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка аутентификации: {str(e)}"
        }), 500


@app.route('/api/v1/auth/me', methods=['GET'])
def get_current_user():
    """Получение информации о текущем пользователе."""
    try:
        # Получаем токен из заголовка Authorization
        auth_header = request.headers.get('Authorization')
        
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({
                "error": "UNAUTHORIZED",
                "message": "Отсутствует токен аутентификации"
            }), 401
        
        token = auth_header.split(' ')[1]
        
        # Получаем пользователя по токену
        user = auth_service.get_current_user(token)
        
        if not user:
            return jsonify({
                "error": "UNAUTHORIZED",
                "message": "Невалидный токен аутентификации"
            }), 401
        
        return jsonify({
            "id": user["id"],
            "email": user["email"],
            "created_at": user["created_at"]
        })
        
    except RuntimeError as e:
        return jsonify({
            "error": "SERVICE_UNAVAILABLE",
            "message": str(e)
        }), 503
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения пользователя: {str(e)}"
        }), 500


# ============================================================================
# КЭШИРОВАНИЕ - API ЭНДПОИНТЫ
# ============================================================================

@app.route('/api/v1/cache/clear', methods=['POST'])
def clear_cache():
    """Очистка кэша AI рекомендаций."""
    try:
        # Используем RecommenderService для очистки кэша
        result = recommender_service.clear_cache()
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка очистки кэша: {str(e)}"
        }), 500


# ============================================================================
# ОТЗЫВЫ - API ЭНДПОИНТЫ
# ============================================================================

@app.route('/api/v1/reviews/generate', methods=['POST'])
def generate_reviews():
    """Генерация отзывов для игры."""
    try:
        # Получаем данные из запроса
        game_id = None
        
        # Пробуем получить game_id из JSON тела запроса
        if request.is_json:
            data = request.get_json()
            if data:
                game_id = data.get('game_id')
        
        # Если не получили из JSON, пробуем из параметров URL
        if not game_id:
            game_id = request.args.get('game_id')
        
        if not game_id:
            response = jsonify({
                "error": "BAD_REQUEST",
                "message": "Необходимо указать game_id в JSON теле запроса или в параметрах URL"
            })
            response.status_code = 400
            # Отключаем кэширование
            response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'
            return response
        
        # Используем RecommenderService для генерации отзывов
        result = recommender_service.generate_game_reviews(game_id)
        
        if "error" in result:
            response = jsonify(result)
            response.status_code = 404 if result["error"] == "NOT_FOUND" else 500
            # Отключаем кэширование
            response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'
            return response
        
        response = jsonify(result)
        # Отключаем кэширование для AI-генерированного контента
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
        
    except Exception as e:
        response = jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка генерации отзывов: {str(e)}"
        })
        response.status_code = 500
        # Отключаем кэширование даже для ошибок
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response


@app.route('/api/v1/reviews/generate', methods=['GET'])
def generate_reviews_get():
    """Генерация отзывов для игры (GET версия)."""
    try:
        game_id = request.args.get('game_id')
        
        if not game_id:
            response = jsonify({
                "error": "BAD_REQUEST",
                "message": "Необходимо указать game_id в параметрах запроса"
            })
            response.status_code = 400
            # Отключаем кэширование
            response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'
            return response
        
        # Используем RecommenderService для генерации отзывов
        result = recommender_service.generate_game_reviews(game_id)
        
        if "error" in result:
            response = jsonify(result)
            response.status_code = 404 if result["error"] == "NOT_FOUND" else 500
            # Отключаем кэширование
            response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'
            return response
        
        response = jsonify(result)
        # Отключаем кэширование для AI-генерированного контента
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
        
    except Exception as e:
        response = jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка генерации отзывов: {str(e)}"
        })
        response.status_code = 500
        # Отключаем кэширование даже для ошибок
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response


# ============================================================================
# ЗАПУСК ПРИЛОЖЕНИЯ
# ============================================================================

if __name__ == "__main__":
    # Инициализация при запуске
    init_app()
    
    # Настройки для разработки
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    port = int(os.getenv("FLASK_PORT", 5000))
    
    print("=" * 60)
    print("🚀 Запуск Atomic Store Flask App")
    print("=" * 60)
    print(f"📌 Порт: {port}")
    print(f"🏠 Главная страница: http://localhost:{port}/")
    print(f"🏥 Health check: http://localhost:{port}/health")
    print(f"📖 API документация: http://localhost:{port}/api/v1/")
    print("=" * 60)
    print()
    
    app.run(host="0.0.0.0", port=port, debug=debug)

"""
Flask приложение для Atomic Store.
Монолитное приложение, объединяющее все сервисы для развертывания на WSGI-хостинге.
"""

import os
import sys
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
from shared_services import CatalogService, PromptsService, CartService, RecommenderService

# Создаем Flask приложение
app = Flask(__name__, 
           static_folder='src',
           static_url_path='',
           template_folder='src')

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
        # Упрощенная реализация - возвращаем статический список
        genres = [
            {"id": "action", "name": "Экшен", "slug": "action"},
            {"id": "rpg", "name": "RPG", "slug": "rpg"},
            {"id": "strategy", "name": "Стратегия", "slug": "strategy"},
            {"id": "simulation", "name": "Симулятор", "slug": "simulation"},
            {"id": "adventure", "name": "Приключения", "slug": "adventure"}
        ]
        return jsonify(genres)
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения жанров: {str(e)}"
        }), 500


@app.route('/api/v1/platforms', methods=['GET'])
def get_platforms():
    """Получить список всех платформ."""
    try:
        # Упрощенная реализация - возвращаем статический список
        platforms = [
            {"id": "pc", "name": "PC", "slug": "pc"},
            {"id": "playstation", "name": "PlayStation", "slug": "playstation"},
            {"id": "xbox", "name": "Xbox", "slug": "xbox"},
            {"id": "nintendo", "name": "Nintendo Switch", "slug": "nintendo"}
        ]
        return jsonify(platforms)
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка получения платформ: {str(e)}"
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
    """Получить список всех промптов."""
    try:
        # Упрощенная реализация - возвращаем статический список
        prompts = [
            {
                "id": "recommendation_prompt",
                "name": "Промпт для рекомендаций игр",
                "template": "Ты - эксперт по рекомендации компьютерных игр...",
                "created_at": None,
                "updated_at": None
            },
            {
                "id": "description_prompt", 
                "name": "Промпт для генерации описаний игр",
                "template": "Ты - профессиональный копирайтер...",
                "created_at": None,
                "updated_at": None
            }
        ]
        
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
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Необходимо указать game_id в JSON теле запроса или в параметрах URL"
            }), 400
        
        # Используем RecommenderService для генерации отзывов
        result = recommender_service.generate_game_reviews(game_id)
        
        if "error" in result:
            return jsonify(result), 404 if result["error"] == "NOT_FOUND" else 500
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка генерации отзывов: {str(e)}"
        }), 500


@app.route('/api/v1/reviews/generate', methods=['GET'])
def generate_reviews_get():
    """Генерация отзывов для игры (GET версия)."""
    try:
        game_id = request.args.get('game_id')
        
        if not game_id:
            return jsonify({
                "error": "BAD_REQUEST",
                "message": "Необходимо указать game_id в параметрах запроса"
            }), 400
        
        # Используем RecommenderService для генерации отзывов
        result = recommender_service.generate_game_reviews(game_id)
        
        if "error" in result:
            return jsonify(result), 404 if result["error"] == "NOT_FOUND" else 500
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            "error": "INTERNAL_SERVER_ERROR",
            "message": f"Ошибка генерации отзывов: {str(e)}"
        }), 500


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

"""
Скрипт для наполнения базы данных тестовыми данными.

Создает:
- Разработчиков игр
- Жанры
- Платформы
- Игры с различными характеристиками
"""

import sys
import os
from decimal import Decimal

# Добавляем текущую директорию в Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

from database import init_database, get_db_session
from database.models import Developer, Genre, Platform, Game


def populate_database():
    """Заполнение базы данных тестовыми данными."""
    
    print("=" * 60)
    print("🎮 Заполнение базы данных тестовыми данными")
    print("=" * 60)
    
    # Инициализируем базу данных
    print("\n📊 Инициализация базы данных...")
    init_database()
    
    with get_db_session() as session:
        
        # Создаем разработчиков
        print("\n👥 Создание разработчиков...")
        developers = [
            Developer("Mundfish", "Российская студия, создатель Atomic Heart"),
            Developer("CD Projekt RED", "Польская студия, известная Ведьмаком и Cyberpunk"),
            Developer("FromSoftware", "Японская студия, создатель Dark Souls и Elden Ring"),
            Developer("Valve Corporation", "Американская компания, создатель Half-Life и Portal"),
            Developer("Bethesda Game Studios", "Создатель серий Fallout и The Elder Scrolls"),
            Developer("Rockstar Games", "Известны сериями GTA и Red Dead Redemption"),
            Developer("Naughty Dog", "Студия Sony, создатель The Last of Us и Uncharted"),
            Developer("Insomniac Games", "Создатели Marvel's Spider-Man и Ratchet & Clank"),
        ]
        
        for dev in developers:
            session.add(dev)
        session.commit()
        print(f"✅ Создано {len(developers)} разработчиков")
        
        # Создаем жанры
        print("\n🎯 Создание жанров...")
        genres = [
            Genre("Action", "Динамичные игры с активным геймплеем", "action"),
            Genre("RPG", "Ролевые игры с развитием персонажа", "rpg"),
            Genre("Shooter", "Игры от первого/третьего лица с огнестрельным оружием", "shooter"),
            Genre("Adventure", "Приключенческие игры с исследованием мира", "adventure"),
            Genre("Strategy", "Стратегические игры", "strategy"),
            Genre("Horror", "Игры в жанре ужасов", "horror"),
            Genre("Open World", "Игры с открытым миром", "open-world"),
            Genre("Simulation", "Симуляторы", "simulation"),
            Genre("Puzzle", "Головоломки", "puzzle"),
            Genre("Sports", "Спортивные игры", "sports"),
        ]
        
        for genre in genres:
            session.add(genre)
        session.commit()
        print(f"✅ Создано {len(genres)} жанров")
        
        # Создаем платформы
        print("\n🎮 Создание платформ...")
        platforms = [
            Platform("PC", "pc", "Персональные компьютеры"),
            Platform("PlayStation", "playstation", "Консоли Sony PlayStation"),
            Platform("Xbox", "xbox", "Консоли Microsoft Xbox"),
            Platform("Nintendo Switch", "nintendo", "Консоль Nintendo Switch"),
        ]
        
        for platform in platforms:
            session.add(platform)
        session.commit()
        print(f"✅ Создано {len(platforms)} платформ")
        
        # Получаем ID созданных сущностей
        dev_mundfish = session.query(Developer).filter_by(name="Mundfish").first()
        dev_cdpr = session.query(Developer).filter_by(name="CD Projekt RED").first()
        dev_from = session.query(Developer).filter_by(name="FromSoftware").first()
        dev_valve = session.query(Developer).filter_by(name="Valve Corporation").first()
        dev_bethesda = session.query(Developer).filter_by(name="Bethesda Game Studios").first()
        dev_rockstar = session.query(Developer).filter_by(name="Rockstar Games").first()
        
        genre_action = session.query(Genre).filter_by(slug="action").first()
        genre_rpg = session.query(Genre).filter_by(slug="rpg").first()
        genre_shooter = session.query(Genre).filter_by(slug="shooter").first()
        genre_adventure = session.query(Genre).filter_by(slug="adventure").first()
        genre_open_world = session.query(Genre).filter_by(slug="open-world").first()
        genre_horror = session.query(Genre).filter_by(slug="horror").first()
        
        platform_pc = session.query(Platform).filter_by(slug="pc").first()
        platform_ps = session.query(Platform).filter_by(slug="playstation").first()
        platform_xbox = session.query(Platform).filter_by(slug="xbox").first()
        platform_nintendo = session.query(Platform).filter_by(slug="nintendo").first()
        
        # Создаем игры
        print("\n🎮 Создание игр...")
        
        games = [
            {
                "title": "Atomic Heart",
                "developer_id": dev_mundfish.id,
                "price": Decimal("1999.00"),
                "description": "Альтернативная реальность СССР. Вы – агент спецотряда П-3, отправленный на секретную советскую базу №3826 для расследования восстания роботов. Захватывающий шутер от первого лица с элементами RPG и уникальной атмосферой советского футуризма.",
                "cover_image_url": "https://images.unsplash.com/photo-1552820728-8b83bb6b773f",
                "release_year": 2023,
                "publisher": "Focus Entertainment",
                "steam_app_id": "668580",
                "metacritic_score": 75,
                "is_featured": True,
                "genres": [genre_action, genre_shooter, genre_adventure],
                "platforms": [platform_pc, platform_ps, platform_xbox]
            },
            {
                "title": "Cyberpunk 2077",
                "developer_id": dev_cdpr.id,
                "price": Decimal("2499.00"),
                "description": "Откройте для себя мир Найт-Сити — мегаполиса, в котором власть, роскошь и изменение тела ценятся превыше всего. Вы играете за V, наёмника в поисках уникального имплантата — ключа к бессмертию.",
                "cover_image_url": "https://images.unsplash.com/photo-1542751371-adc38448a05e",
                "release_year": 2020,
                "publisher": "CD Projekt",
                "steam_app_id": "1091500",
                "metacritic_score": 86,
                "is_featured": True,
                "genres": [genre_rpg, genre_action, genre_open_world],
                "platforms": [platform_pc, platform_ps, platform_xbox]
            },
            {
                "title": "Elden Ring",
                "developer_id": dev_from.id,
                "price": Decimal("2999.00"),
                "description": "НОВАЯ ФЭНТЕЗИЙНАЯ RPG-ИГРА. Восстань, погасшая душа! Междуземье ждёт своего повелителя. Пусть благодать приведёт тебя к Кольцу Элден.",
                "cover_image_url": "https://images.unsplash.com/photo-1511512578047-dfb367046420",
                "release_year": 2022,
                "publisher": "Bandai Namco Entertainment",
                "steam_app_id": "1245620",
                "metacritic_score": 96,
                "is_featured": True,
                "genres": [genre_rpg, genre_action, genre_adventure],
                "platforms": [platform_pc, platform_ps, platform_xbox]
            },
            {
                "title": "Half-Life: Alyx",
                "developer_id": dev_valve.id,
                "price": Decimal("1299.00"),
                "description": "Half-Life: Alyx — это возвращение Valve в мир игр серии Half-Life, в котором вы сражаетесь с инопланетной расой Альянс в виртуальной реальности.",
                "cover_image_url": "https://images.unsplash.com/photo-1538481199705-c710c4e965fc",
                "release_year": 2020,
                "publisher": "Valve",
                "steam_app_id": "546560",
                "metacritic_score": 93,
                "is_featured": False,
                "genres": [genre_shooter, genre_action, genre_adventure],
                "platforms": [platform_pc]
            },
            {
                "title": "The Elder Scrolls V: Skyrim",
                "developer_id": dev_bethesda.id,
                "price": Decimal("399.00"),
                "description": "Эпическая фэнтезийная RPG с открытым миром. Исследуйте огромный мир Скайрима, станьте драконорождённым и спасите мир от древнего зла.",
                "cover_image_url": "https://images.unsplash.com/photo-1550745165-9bc0b252726f",
                "release_year": 2011,
                "publisher": "Bethesda Softworks",
                "steam_app_id": "72850",
                "metacritic_score": 94,
                "is_featured": True,
                "genres": [genre_rpg, genre_open_world, genre_adventure],
                "platforms": [platform_pc, platform_ps, platform_xbox, platform_nintendo]
            },
            {
                "title": "Red Dead Redemption 2",
                "developer_id": dev_rockstar.id,
                "price": Decimal("2699.00"),
                "description": "Америка, 1899 год. Эра Дикого Запада близится к концу. После неудачного ограбления Артур Морган и банда Ван дер Линде вынуждены скрываться от федералов.",
                "cover_image_url": "https://images.unsplash.com/photo-1587095951604-b9d924a3fda0",
                "release_year": 2019,
                "publisher": "Rockstar Games",
                "steam_app_id": "1174180",
                "metacritic_score": 97,
                "is_featured": True,
                "genres": [genre_action, genre_adventure, genre_open_world],
                "platforms": [platform_pc, platform_ps, platform_xbox]
            },
            {
                "title": "Portal 2",
                "developer_id": dev_valve.id,
                "price": Decimal("419.00"),
                "description": "Культовая головоломка от первого лица. Используйте портальную пушку для решения головоломок и прохождения испытательных камер.",
                "cover_image_url": "https://images.unsplash.com/photo-1511512578047-dfb367046420",
                "release_year": 2011,
                "publisher": "Valve",
                "steam_app_id": "620",
                "metacritic_score": 95,
                "is_featured": False,
                "genres": [genre_adventure, genre_action],
                "platforms": [platform_pc, platform_ps, platform_xbox]
            },
            {
                "title": "Fallout 4",
                "developer_id": dev_bethesda.id,
                "price": Decimal("599.00"),
                "description": "Постапокалиптическая RPG в открытом мире. Выживайте в пустошах Бостона после ядерной войны, стройте поселения и принимайте решения, влияющие на судьбу региона.",
                "cover_image_url": "https://images.unsplash.com/photo-1518709268805-4e9042af9f23",
                "release_year": 2015,
                "publisher": "Bethesda Softworks",
                "steam_app_id": "377160",
                "metacritic_score": 87,
                "is_featured": False,
                "genres": [genre_rpg, genre_action, genre_open_world],
                "platforms": [platform_pc, platform_ps, platform_xbox]
            },
        ]
        
        for game_data in games:
            genres = game_data.pop("genres")
            platforms = game_data.pop("platforms")
            
            # Поля, которые не принимаются конструктором
            release_year = game_data.pop("release_year", None)
            publisher = game_data.pop("publisher", None)
            steam_app_id = game_data.pop("steam_app_id", None)
            metacritic_score = game_data.pop("metacritic_score", None)
            is_featured = game_data.pop("is_featured", False)
            
            # Создаем игру с основными полями
            game = Game(**game_data)
            
            # Устанавливаем дополнительные поля
            if release_year:
                game.release_year = release_year
            if steam_app_id:
                game.steam_app_id = steam_app_id
            if is_featured:
                game.set_as_featured()
            
            # Добавляем жанры и платформы
            for genre in genres:
                game.add_genre(genre)
            for platform in platforms:
                game.add_platform(platform)
            
            session.add(game)
        
        session.commit()
        print(f"✅ Создано {len(games)} игр")
        
        print("\n" + "=" * 60)
        print("✅ База данных успешно заполнена!")
        print("=" * 60)
        print("\n📊 Статистика:")
        print(f"  👥 Разработчиков: {session.query(Developer).count()}")
        print(f"  🎯 Жанров: {session.query(Genre).count()}")
        print(f"  🎮 Платформ: {session.query(Platform).count()}")
        print(f"  🎮 Игр: {session.query(Game).count()}")
        print()


if __name__ == "__main__":
    try:
        populate_database()
    except Exception as e:
        print(f"\n❌ Ошибка при заполнении базы данных: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


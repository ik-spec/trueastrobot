#!/usr/bin/env python3
"""
Скрипт миграции данных пользователей из таблицы users в user_settings.
Решает проблему: данные после онбординга не сохраняются в настройках.
"""
import asyncio
import aiosqlite
import logging
from pathlib import Path

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Путь к БД
DB_PATH = Path(__file__).resolve().parent.parent / "astrobot.db"
if not DB_PATH.exists():
    DB_PATH = Path("astrobot.db")

async def migrate_user_languages():
    """Миграция языков из users.language в user_settings.lang"""
    
    logger.info(f"Открываем БД: {DB_PATH}")
    
    if not DB_PATH.exists():
        logger.error(f"База данных не найдена: {DB_PATH}")
        return
    
    async with aiosqlite.connect(DB_PATH) as db:
        # 1. Создаём таблицу user_settings если её нет
        logger.info("Создаём таблицу user_settings (если не существует)...")
        await db.execute("""
            CREATE TABLE IF NOT EXISTS user_settings(
                user_id INTEGER PRIMARY KEY,
                lang TEXT DEFAULT 'en'
            )
        """)
        await db.commit()
        
        # 2. Получаем всех пользователей с языком
        logger.info("Загружаем пользователей из таблицы users...")
        async with db.execute("""
            SELECT tg_user_id, language 
            FROM users 
            WHERE language IS NOT NULL AND language != ''
        """) as cursor:
            users = await cursor.fetchall()
        
        logger.info(f"Найдено пользователей с языком: {len(users)}")
        
        # 3. Мигрируем данные
        migrated = 0
        skipped = 0
        
        for tg_user_id, language in users:
            # Нормализуем язык
            lang = (language or "").split("-")[0].lower()
            if lang not in {"en", "ru", "de", "es", "pt", "id"}:
                lang = "en"
            
            # Проверяем, есть ли уже запись в user_settings
            async with db.execute("""
                SELECT lang FROM user_settings WHERE user_id = ?
            """, (tg_user_id,)) as cursor:
                existing = await cursor.fetchone()
            
            if existing:
                logger.info(f"Пользователь {tg_user_id}: язык уже есть в user_settings ({existing[0]}), пропускаем")
                skipped += 1
                continue
            
            # Добавляем в user_settings
            try:
                await db.execute("""
                    INSERT OR REPLACE INTO user_settings (user_id, lang)
                    VALUES (?, ?)
                """, (tg_user_id, lang))
                logger.info(f"Пользователь {tg_user_id}: мигрирован язык '{lang}'")
                migrated += 1
            except Exception as e:
                logger.error(f"Ошибка при миграции пользователя {tg_user_id}: {e}")
        
        await db.commit()
        
        logger.info("=" * 60)
        logger.info(f"Миграция завершена!")
        logger.info(f"Всего обработано: {len(users)}")
        logger.info(f"Мигрировано: {migrated}")
        logger.info(f"Пропущено (уже есть): {skipped}")
        logger.info("=" * 60)

async def verify_migration():
    """Проверка результатов миграции"""
    logger.info("\nПроверка результатов миграции...")
    
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        
        # Статистика по users
        async with db.execute("SELECT COUNT(*) as cnt FROM users WHERE language IS NOT NULL") as cursor:
            row = await cursor.fetchone()
            users_with_lang = row['cnt']
        
        # Статистика по user_settings
        async with db.execute("SELECT COUNT(*) as cnt FROM user_settings") as cursor:
            row = await cursor.fetchone()
            settings_count = row['cnt']
        
        logger.info(f"В таблице users с языком: {users_with_lang} пользователей")
        logger.info(f"В таблице user_settings: {settings_count} записей")
        
        # Показываем несколько примеров
        logger.info("\nПримеры данных:")
        async with db.execute("""
            SELECT u.tg_user_id, u.username, u.language as users_lang, us.lang as settings_lang
            FROM users u
            LEFT JOIN user_settings us ON u.tg_user_id = us.user_id
            LIMIT 5
        """) as cursor:
            rows = await cursor.fetchall()
            for row in rows:
                logger.info(f"  User {row['tg_user_id']} ({row['username']}): users.language={row['users_lang']}, user_settings.lang={row['settings_lang']}")

async def main():
    """Главная функция"""
    logger.info("=" * 60)
    logger.info("МИГРАЦИЯ ДАННЫХ ПОЛЬЗОВАТЕЛЕЙ")
    logger.info("=" * 60)
    
    try:
        await migrate_user_languages()
        await verify_migration()
    except Exception as e:
        logger.error(f"Ошибка при миграции: {e}", exc_info=True)
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)

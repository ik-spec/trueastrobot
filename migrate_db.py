"""
Скрипт миграции базы данных для добавления полей trial и premium
Запустите один раз: python migrate_db.py
"""
import asyncio
import aiosqlite
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent / "astrobot.db"

async def migrate():
    print("🔄 Начинаем миграцию базы данных...")
    
    async with aiosqlite.connect(DB_PATH) as db:
        # Список новых колонок для добавления
        migrations = [
            ("trial_started_at", "ALTER TABLE users ADD COLUMN trial_started_at TEXT"),
            ("trial_notified", "ALTER TABLE users ADD COLUMN trial_notified INTEGER DEFAULT 0"),
            ("is_premium", "ALTER TABLE users ADD COLUMN is_premium INTEGER DEFAULT 0"),
            ("premium_expires_at", "ALTER TABLE users ADD COLUMN premium_expires_at TEXT"),
        ]
        
        for column_name, sql in migrations:
            try:
                await db.execute(sql)
                print(f"✅ Добавлена колонка: {column_name}")
            except Exception as e:
                if "duplicate column name" in str(e).lower():
                    print(f"⏭️  Колонка {column_name} уже существует, пропускаем")
                else:
                    print(f"❌ Ошибка при добавлении {column_name}: {e}")
        
        await db.commit()
        
        # Устанавливаем trial_started_at для всех существующих пользователей
        now = datetime.now(timezone.utc).isoformat()
        try:
            result = await db.execute(
                "UPDATE users SET trial_started_at = ? WHERE trial_started_at IS NULL",
                (now,)
            )
            await db.commit()
            print(f"✅ Установлен trial_started_at для существующих пользователей")
        except Exception as e:
            print(f"⚠️  Предупреждение при обновлении trial_started_at: {e}")
    
    print("🎉 Миграция завершена!")
    print("\n📝 Теперь можно запустить бота: python -m app.main")

if __name__ == "__main__":
    asyncio.run(migrate())

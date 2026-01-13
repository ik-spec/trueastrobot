#!/usr/bin/env python3
"""Проверяет какой язык в БД у пользователя"""

import asyncio
import aiosqlite

async def check_user_language():
    USER_ID = 568359  # твой ID
    
    print(f"🔍 Проверяю язык пользователя {USER_ID}...\n")
    
    # Проверяем таблицу users
    try:
        async with aiosqlite.connect("astrobot.db") as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute("SELECT language, birth_name FROM users WHERE tg_user_id = ?", (USER_ID,))
            row = await cur.fetchone()
            if row:
                print(f"✅ Таблица users:")
                print(f"   language: {row['language']}")
                print(f"   birth_name: {row['birth_name']}")
            else:
                print(f"❌ Пользователь не найден в таблице users")
    except Exception as e:
        print(f"❌ Ошибка чтения users: {e}")
    
    print()
    
    # Проверяем таблицу user_settings
    try:
        async with aiosqlite.connect("astrobot.db") as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute("SELECT lang, birth_name FROM user_settings WHERE user_id = ?", (USER_ID,))
            row = await cur.fetchone()
            if row:
                print(f"✅ Таблица user_settings:")
                print(f"   lang: {row['lang']}")
                print(f"   birth_name: {row['birth_name']}")
            else:
                print(f"❌ Пользователь не найден в таблице user_settings")
    except Exception as e:
        print(f"❌ Ошибка чтения user_settings: {e}")

if __name__ == "__main__":
    asyncio.run(check_user_language())

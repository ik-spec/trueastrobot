#!/usr/bin/env python3
"""Устанавливает язык для пользователя в обе таблицы"""

import asyncio
import aiosqlite

async def set_user_language(user_id: int, language: str):
    print(f"🌍 Устанавливаю язык '{language}' для пользователя {user_id}...\n")
    
    # Обновляем таблицу users
    try:
        async with aiosqlite.connect("astrobot.db") as db:
            await db.execute("UPDATE users SET language = ? WHERE tg_user_id = ?", (language, user_id))
            await db.commit()
            print(f"✅ Таблица users обновлена: language = {language}")
    except Exception as e:
        print(f"❌ Ошибка обновления users: {e}")
    
    # Обновляем таблицу user_settings
    try:
        async with aiosqlite.connect("astrobot.db") as db:
            await db.execute("UPDATE user_settings SET lang = ? WHERE user_id = ?", (language, user_id))
            await db.commit()
            print(f"✅ Таблица user_settings обновлена: lang = {language}")
    except Exception as e:
        print(f"❌ Ошибка обновления user_settings: {e}")
    
    print(f"\n✅ Готово! Перезапусти бота.")

if __name__ == "__main__":
    USER_ID = 568359  # твой ID
    
    print("Доступные языки:")
    print("  ru - Русский")
    print("  en - English")
    print("  de - Deutsch")
    print("  es - Español")
    print("  pt - Português")
    print("  id - Bahasa Indonesia")
    print()
    
    lang = input("Выбери язык (ru/en/de/es/pt/id): ").strip().lower()
    
    if lang not in ['ru', 'en', 'de', 'es', 'pt', 'id']:
        print("❌ Неверный язык! Используй: ru, en, de, es, pt, id")
    else:
        asyncio.run(set_user_language(USER_ID, lang))

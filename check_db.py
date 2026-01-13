#!/usr/bin/env python3
import asyncio
import aiosqlite

async def check():
    async with aiosqlite.connect("astrobot.db") as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT tg_user_id, language, birth_name FROM users WHERE tg_user_id = 568359")
        row = await cur.fetchone()
        if row:
            print(f"USER ID: {row['tg_user_id']}")
            print(f"LANGUAGE: {row['language']}")
            print(f"NAME: {row['birth_name']}")
        else:
            print("User not found")

asyncio.run(check())

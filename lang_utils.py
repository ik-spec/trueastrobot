import aiosqlite
import os
from pathlib import Path

SUPPORTED = {"en","ru","de","es","pt","id"}

def _norm(code: str|None) -> str:
    c = (code or "").split("-")[0].lower()
    return c if c in SUPPORTED else "en"

_DEFAULT_DB_PATH = Path(__file__).resolve().parent / "astrobot.db"
DB_PATH = Path(os.getenv("DB_PATH", str(_DEFAULT_DB_PATH)))

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS user_settings(
  user_id INTEGER PRIMARY KEY,
  lang TEXT DEFAULT 'en'
);
"""

async def _ensure():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(CREATE_SQL)
        await db.commit()

async def get_user_language(user_id: int) -> str:
    await _ensure()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT lang FROM user_settings WHERE user_id=?", (user_id,)) as cur:
            row = await cur.fetchone()
        if row and row["lang"]:
            return _norm(row["lang"])
        # fallback к старой таблице (если есть)
        try:
            async with db.execute("SELECT language FROM users WHERE tg_user_id=?", (user_id,)) as cur2:
                row2 = await cur2.fetchone()
            if row2 and (row2[0] or row2["language"]):
                return _norm(row2[0] if 0 in row2.keys() else row2["language"])
        except Exception:
            pass
        await db.execute("INSERT OR IGNORE INTO user_settings(user_id,lang) VALUES(?,?)", (user_id, "en"))
        await db.commit()
        return "en"

async def save_user_language(user_id: int, lang_code: str) -> None:
    lang = _norm(lang_code)
    await _ensure()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR IGNORE INTO user_settings(user_id,lang) VALUES(?,?)", (user_id, lang))
        await db.execute("UPDATE user_settings SET lang=? WHERE user_id=?", (lang, user_id))
        try:
            await db.execute("UPDATE users SET language=? WHERE tg_user_id=?", (lang, user_id))
        except Exception:
            pass
        await db.commit()

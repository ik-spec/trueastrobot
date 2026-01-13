import os
import aiosqlite
from pathlib import Path
from datetime import datetime, timezone, timedelta

_DEFAULT_DB_PATH = Path(__file__).resolve().parent / "astrobot.db"
DB_PATH = Path(os.getenv("DB_PATH", str(_DEFAULT_DB_PATH)))

DDL = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  tg_user_id INTEGER UNIQUE NOT NULL,
  username TEXT,
  first_name TEXT,
  last_name TEXT,
  language TEXT,
  birth_name TEXT,
  state TEXT,
  created_at TEXT DEFAULT (datetime('now')),
  updated_at TEXT DEFAULT (datetime('now'))
);
"""

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(DDL)
        for sql in [
            "ALTER TABLE users ADD COLUMN user_tz TEXT",
            "ALTER TABLE users ADD COLUMN consent INTEGER",
            "ALTER TABLE users ADD COLUMN profile_mode TEXT",
            "ALTER TABLE users ADD COLUMN zodiac_sign TEXT",
            "ALTER TABLE users ADD COLUMN birth_date TEXT",
            "ALTER TABLE users ADD COLUMN birth_time_bucket TEXT",
            "ALTER TABLE users ADD COLUMN birth_city TEXT",
            "ALTER TABLE users ADD COLUMN step_ver INTEGER DEFAULT 0",
            "ALTER TABLE users ADD COLUMN gender TEXT",
            "ALTER TABLE users ADD COLUMN categories TEXT",
            "ALTER TABLE users ADD COLUMN delivery_time TEXT",
            "ALTER TABLE users ADD COLUMN premium_interest INTEGER",
            "ALTER TABLE users ADD COLUMN birth_time_exact TEXT",
            "ALTER TABLE users ADD COLUMN birth_lat REAL",
            "ALTER TABLE users ADD COLUMN birth_lon REAL",
            "ALTER TABLE users ADD COLUMN birth_tz TEXT",
            # НОВЫЕ ПОЛЯ ДЛЯ TRIAL И PREMIUM
            "ALTER TABLE users ADD COLUMN trial_started_at TEXT",  # Дата начала trial
            "ALTER TABLE users ADD COLUMN trial_notified INTEGER DEFAULT 0",  # Отправлено ли уведомление о скором окончании
            "ALTER TABLE users ADD COLUMN is_premium INTEGER DEFAULT 0",  # Премиум статус
            "ALTER TABLE users ADD COLUMN premium_expires_at TEXT",  # Дата окончания премиума
        ]:
            try:
                await db.execute(sql)
            except Exception:
                pass
        await db.commit()

async def upsert_user(tg_user_id: int, username: str|None, first_name: str|None, last_name: str|None):
    async with aiosqlite.connect(DB_PATH) as db:
        # Проверяем, есть ли уже пользователь
        cur = await db.execute("SELECT trial_started_at FROM users WHERE tg_user_id=?", (tg_user_id,))
        existing = await cur.fetchone()
        
        # Если пользователя нет, устанавливаем trial_started_at при создании
        if not existing:
            trial_start = datetime.now(timezone.utc).isoformat()
            await db.execute("""
                INSERT INTO users (tg_user_id, username, first_name, last_name, trial_started_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(tg_user_id) DO UPDATE SET
                  username=excluded.username,
                  first_name=excluded.first_name,
                  last_name=excluded.last_name,
                  updated_at=datetime('now')
            """, (tg_user_id, username, first_name, last_name, trial_start))
        else:
            # Если пользователь уже есть, просто обновляем данные
            await db.execute("""
                INSERT INTO users (tg_user_id, username, first_name, last_name)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(tg_user_id) DO UPDATE SET
                  username=excluded.username,
                  first_name=excluded.first_name,
                  last_name=excluded.last_name,
                  updated_at=datetime('now')
            """, (tg_user_id, username, first_name, last_name))
        
        await db.commit()

async def set_language(tg_user_id: int, lang_code: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET language=?, updated_at=datetime('now') WHERE tg_user_id=?", (lang_code, tg_user_id))
        await db.commit()

async def set_birth_name(tg_user_id: int, birth_name: str | None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET birth_name=?, updated_at=datetime('now') WHERE tg_user_id=?", (birth_name.strip() if birth_name else None, tg_user_id))
        await db.commit()

async def set_consent(tg_user_id: int, is_personal: bool):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET consent=?, updated_at=datetime('now') WHERE tg_user_id=?", ((1 if is_personal else 0), tg_user_id))
        await db.commit()

async def set_profile_mode(tg_user_id: int, mode: str | None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET profile_mode=?, updated_at=datetime('now') WHERE tg_user_id=?", (mode, tg_user_id))
        await db.commit()

async def set_zodiac_sign(tg_user_id: int, sign_code: str | None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET zodiac_sign=?, updated_at=datetime('now') WHERE tg_user_id=?", (sign_code, tg_user_id))
        await db.commit()

async def set_birth_date(tg_user_id: int, birth_date_iso: str | None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET birth_date=?, updated_at=datetime('now') WHERE tg_user_id=?", (birth_date_iso, tg_user_id))
        await db.commit()

async def set_birth_time_bucket(tg_user_id: int, bucket: str | None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET birth_time_bucket=?, updated_at=datetime('now') WHERE tg_user_id=?", (bucket, tg_user_id))
        await db.commit()

async def set_birth_city(tg_user_id: int, city: str | None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET birth_city=?, updated_at=datetime('now') WHERE tg_user_id=?", (city, tg_user_id))
        await db.commit()

async def set_birth_geo(tg_user_id: int, lat: float|None, lon: float|None, tz: str|None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET birth_lat=?, birth_lon=?, birth_tz=?, updated_at=datetime('now') WHERE tg_user_id=?",
                         (lat, lon, tz, tg_user_id))
        await db.commit()

async def set_birth_time_exact(tg_user_id: int, hhmm: str|None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET birth_time_exact=?, updated_at=datetime('now') WHERE tg_user_id=?", (hhmm, tg_user_id))
        await db.commit()

async def set_gender(tg_user_id: int, gender: str | None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET gender=?, updated_at=datetime('now') WHERE tg_user_id=?", (gender, tg_user_id))
        await db.commit()

async def set_categories(tg_user_id: int, categories_csv: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET categories=?, updated_at=datetime('now') WHERE tg_user_id=?", (categories_csv, tg_user_id))
        await db.commit()

async def set_delivery_time(tg_user_id: int, hhmm: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET delivery_time=?, updated_at=datetime('now') WHERE tg_user_id=?", (hhmm, tg_user_id))
        await db.commit()

async def set_premium_interest(tg_user_id: int, interested: bool):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET premium_interest=?, updated_at=datetime('now') WHERE tg_user_id=?", (1 if interested else 0, tg_user_id))
        await db.commit()

async def set_state(tg_user_id: int, state: str|None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET state=?, updated_at=datetime('now') WHERE tg_user_id=?", (state, tg_user_id))
        await db.commit()

async def get_user(tg_user_id: int) -> dict|None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM users WHERE tg_user_id=?", (tg_user_id,))
        row = await cur.fetchone()
        return dict(row) if row else None

# ---- Версионирование шага времени ----
async def get_step_ver(tg_user_id: int) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT step_ver FROM users WHERE tg_user_id=?", (tg_user_id,))
        row = await cur.fetchone()
        return int(row["step_ver"]) if row and row["step_ver"] is not None else 0

async def bump_step_ver(tg_user_id: int) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET step_ver=COALESCE(step_ver,0)+1, updated_at=datetime('now') WHERE tg_user_id=?", (tg_user_id,))
        await db.commit()
    return await get_step_ver(tg_user_id)

async def set_user_tz(tg_user_id: int, tzname: str|None):
    import aiosqlite
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET user_tz=?, updated_at=datetime('now') WHERE tg_user_id=?",
            (tzname, tg_user_id)
        )
        await db.commit()

async def get_users_with_delivery():
    import aiosqlite
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT tg_user_id, language, delivery_time, user_tz, birth_tz FROM users "
            "WHERE delivery_time IS NOT NULL AND delivery_time <> ''"
        )
        return await cur.fetchall()

# ============= НОВЫЕ ФУНКЦИИ ДЛЯ TRIAL И PREMIUM =============

async def mark_trial_notified(tg_user_id: int):
    """Отмечаем, что пользователю отправлено уведомление о скором окончании trial"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET trial_notified=1, updated_at=datetime('now') WHERE tg_user_id=?",
            (tg_user_id,)
        )
        await db.commit()

async def set_premium_status(tg_user_id: int, days: int):
    """Устанавливаем премиум статус на определенное количество дней"""
    expires_at = datetime.now(timezone.utc) + timedelta(days=days)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """UPDATE users 
               SET is_premium=1, 
                   premium_expires_at=?, 
                   updated_at=datetime('now') 
               WHERE tg_user_id=?""",
            (expires_at.isoformat(), tg_user_id)
        )
        await db.commit()

async def check_access(tg_user_id: int) -> dict:
    """
    Проверяет доступ пользователя к различным функциям.
    Возвращает словарь с информацией о доступе.
    """
    user = await get_user(tg_user_id)
    if not user:
        return {
            "has_trial": False,
            "trial_days_left": 0,
            "has_premium": False,
            "can_use_today": False,
            "can_use_week": False,
            "can_use_month": False,
            "can_use_compat": False,
        }
    
    now = datetime.now(timezone.utc)
    
    # Проверяем премиум статус
    is_premium = user.get("is_premium", 0) == 1
    premium_expires_at = user.get("premium_expires_at")
    
    if is_premium and premium_expires_at:
        try:
            expires = datetime.fromisoformat(premium_expires_at)
            if expires < now:
                # Премиум истек
                is_premium = False
        except:
            is_premium = False
    
    # Если есть премиум - полный доступ
    if is_premium:
        return {
            "has_trial": False,
            "trial_days_left": 0,
            "has_premium": True,
            "premium_expires_at": premium_expires_at,
            "can_use_today": True,
            "can_use_week": True,
            "can_use_month": True,
            "can_use_compat": True,
        }
    
    # Проверяем trial
    trial_started_at = user.get("trial_started_at")
    if not trial_started_at:
        # У пользователя нет trial - даем только гороскоп дня
        return {
            "has_trial": False,
            "trial_days_left": 0,
            "has_premium": False,
            "can_use_today": True,
            "can_use_week": False,
            "can_use_month": False,
            "can_use_compat": False,
        }
    
    try:
        trial_start = datetime.fromisoformat(trial_started_at)
        trial_end = trial_start + timedelta(days=7)
        trial_days_left = (trial_end - now).days
        
        # Если trial активен (меньше 7 дней с регистрации)
        if now < trial_end:
            return {
                "has_trial": True,
                "trial_days_left": max(0, trial_days_left),
                "trial_notified": user.get("trial_notified", 0) == 1,
                "has_premium": False,
                "can_use_today": True,
                "can_use_week": False,  # Неделя всегда только для premium
                "can_use_month": False,  # Месяц всегда только для premium
                "can_use_compat": True,  # Совместимость доступна в trial
            }
        else:
            # Trial закончился
            return {
                "has_trial": False,
                "trial_days_left": 0,
                "has_premium": False,
                "can_use_today": False,  # Даже гороскоп дня недоступен
                "can_use_week": False,
                "can_use_month": False,
                "can_use_compat": False,
            }
    except:
        # Ошибка парсинга даты - даем только гороскоп дня
        return {
            "has_trial": False,
            "trial_days_left": 0,
            "has_premium": False,
            "can_use_today": True,
            "can_use_week": False,
            "can_use_month": False,
            "can_use_compat": False,
        }

async def get_users_needing_trial_notification():
    """
    Возвращает пользователей, которым нужно отправить уведомление 
    о скором окончании trial (осталось меньше 24 часов)
    """
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        
        # Получаем пользователей у которых:
        # 1. trial_started_at установлен
        # 2. trial_notified = 0 (уведомление еще не отправлено)
        # 3. is_premium = 0 (нет премиума)
        cur = await db.execute("""
            SELECT tg_user_id, language, trial_started_at 
            FROM users 
            WHERE trial_started_at IS NOT NULL 
              AND trial_notified = 0
              AND (is_premium = 0 OR is_premium IS NULL)
        """)
        rows = await cur.fetchall()
        
        now = datetime.now(timezone.utc)
        users_to_notify = []
        
        for row in rows:
            try:
                trial_start = datetime.fromisoformat(row["trial_started_at"])
                trial_end = trial_start + timedelta(days=7)
                hours_left = (trial_end - now).total_seconds() / 3600
                
                # Если осталось от 18 до 30 часов - отправляем уведомление
                if 18 <= hours_left <= 30:
                    users_to_notify.append(dict(row))
            except:
                continue
        
        return users_to_notify

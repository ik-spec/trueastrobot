"""
Professional Settings Module for Telegram Bot
"""
from __future__ import annotations
import asyncio
import inspect
import re
from typing import Any, Dict, Optional
from datetime import datetime

from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.i18n import t as _t, cat_title

# Единая система управления языками
from app.lang_utils import get_user_language, save_user_language

try:
    from app.scheduler import schedule_for_user
except Exception:
    schedule_for_user = None

# Геокодинг для валидации городов
try:
    from geopy.geocoders import Nominatim
    from geopy.exc import GeocoderTimedOut, GeocoderServiceError
    GEOCODER = Nominatim(user_agent="astro_bot_settings", timeout=5)
except Exception:
    GEOCODER = None

__store = None
__legacy = None

try:
    from app.services.settings_store import store as __store
except Exception:
    pass

try:
    from app.store import store as __legacy
except Exception:
    pass

_MEMORY_STORE: Dict[int, Dict[str, Any]] = {}


async def _maybe_await(obj: Any) -> Any:
    return await obj if inspect.isawaitable(obj) else obj


async def store_get(uid: int) -> Dict[str, Any]:
    """
    ИСПРАВЛЕННАЯ ВЕРСИЯ: Правильная загрузка данных из всех источников
    Приоритет: язык из get_user_language, остальное из users + store
    """
    import logging
    result = {}
    
    # 1. ПРИОРИТЕТ: Загружаем язык через get_user_language (из user_settings)
    try:
        lang = await get_user_language(uid)
        result['lang'] = lang
        result['language'] = lang
        logging.info(f"[SETTINGS] store_get: loaded lang={lang} from get_user_language")
    except Exception as e:
        logging.error(f"[SETTINGS] Failed to load language: {e}")
        result['lang'] = 'en'
        result['language'] = 'en'
    
    # 2. Загружаем данные из таблицы users (если есть)
    try:
        # Сначала пробуем через get_user (если есть)
        db_user = None
        try:
            from app.db import get_user
            db_user = await get_user(uid)
        except (ImportError, AttributeError):
            # Если функции нет - загружаем напрямую через SQL
            logging.info(f"[SETTINGS] store_get: get_user not found, using direct SQL")
            try:
                from app.db import get_connection
                async with get_connection() as conn:
                    async with conn.cursor() as cur:
                        await cur.execute("""
                            SELECT 
                                birth_name, birth_date, birth_city, birth_time_exact, 
                                birth_time_bucket, user_tz, gender, zodiac_sign, 
                                categories, delivery_time, profile_mode, consent,
                                birth_lat, birth_lon, birth_tz
                            FROM users 
                            WHERE tg_user_id = %s
                        """, (uid,))
                        row = await cur.fetchone()
                        if row:
                            db_user = {
                                'birth_name': row[0],
                                'birth_date': row[1],
                                'birth_city': row[2],
                                'birth_time_exact': row[3],
                                'birth_time_bucket': row[4],
                                'user_tz': row[5],
                                'gender': row[6],
                                'zodiac_sign': row[7],
                                'categories': row[8],
                                'delivery_time': row[9],
                                'profile_mode': row[10],
                                'consent': row[11],
                                'birth_lat': row[12],
                                'birth_lon': row[13],
                                'birth_tz': row[14]
                            }
                            logging.info(f"[SETTINGS] store_get: loaded user data via SQL")
            except Exception as sql_err:
                logging.error(f"[SETTINGS] Failed to load via SQL: {sql_err}")
        
        if db_user:
            logging.info(f"[SETTINGS] store_get: found user in DB")
            # НЕ используем result.update чтобы не перезаписать язык!
            
            # Маппинг полей БД -> store
            if 'birth_name' in db_user and db_user['birth_name']:
                result['name'] = db_user['birth_name']
                result['birth_name'] = db_user['birth_name']
            if 'birth_city' in db_user and db_user['birth_city']:
                result['birth_place'] = db_user['birth_city']
                result['birth_city'] = db_user['birth_city']
            if 'birth_time_exact' in db_user and db_user['birth_time_exact']:
                result['birth_time'] = db_user['birth_time_exact']
                result['birth_time_exact'] = db_user['birth_time_exact']
            if 'birth_time_bucket' in db_user and db_user['birth_time_bucket']:
                result['birth_time_bucket'] = db_user['birth_time_bucket']
            if 'user_tz' in db_user and db_user['user_tz']:
                result['tz'] = db_user['user_tz']
                result['user_tz'] = db_user['user_tz']
            if 'gender' in db_user and db_user['gender']:
                result['gender'] = db_user['gender']
            if 'zodiac_sign' in db_user and db_user['zodiac_sign']:
                result['sun_sign'] = db_user['zodiac_sign']
                result['zodiac_sign'] = db_user['zodiac_sign']
            if 'birth_date' in db_user and db_user['birth_date']:
                result['birth_date'] = db_user['birth_date']
            if 'categories' in db_user and db_user['categories']:
                result['categories'] = db_user['categories']
            if 'delivery_time' in db_user and db_user['delivery_time']:
                result['delivery_time'] = db_user['delivery_time']
            if 'profile_mode' in db_user and db_user['profile_mode']:
                result['profile_mode'] = db_user['profile_mode']
                result['mode'] = db_user['profile_mode']
            if 'consent' in db_user:
                result['consent'] = db_user['consent']
            if 'birth_lat' in db_user:
                result['birth_lat'] = db_user['birth_lat']
            if 'birth_lon' in db_user:
                result['birth_lon'] = db_user['birth_lon']
            if 'birth_tz' in db_user:
                result['birth_tz'] = db_user['birth_tz']
            
            # Копируем остальные поля кроме language
            for key in db_user:
                if key not in result and key not in ('language', 'lang', 'id', 'tg_user_id'):
                    result[key] = db_user[key]
            
            logging.info(f"[SETTINGS] store_get: mapped fields - name={result.get('name')}, birth_date={result.get('birth_date')}, birth_place={result.get('birth_place')}")
        else:
            logging.warning(f"[SETTINGS] store_get: user {uid} NOT found in users table")
    except Exception as e:
        logging.error(f"[SETTINGS] Failed to load from DB: {e}")
        import traceback
        logging.error(traceback.format_exc())
    
    # 3. Дополняем из store (если есть)
    for candidate in (__store, __legacy):
        if candidate and hasattr(candidate, "get_or_create"):
            try:
                store_data = await _maybe_await(candidate.get_or_create(uid))
                # Объединяем, НО язык НЕ перезаписываем
                for key, value in store_data.items():
                    if key in ("lang", "language"):
                        continue  # Пропускаем язык - уже загружен
                    elif key not in result or result[key] is None:
                        result[key] = value
            except Exception:
                continue
    
    # 4. Заполняем дефолтами
    result.setdefault("delivery_time", "09:00")
    result.setdefault("delivery_freq", "daily")
    result.setdefault("tz", "UTC")
    result.setdefault("notify_daily", True)
    result.setdefault("notify_events", True)
    
    # 5. Преобразуем categories в topics
    if "categories" in result and result["categories"]:
        if isinstance(result["categories"], str):
            result["topics"] = [x.strip() for x in result["categories"].split(",") if x.strip()]
    elif "topics" not in result:
        result["topics"] = ["love", "career", "daily", "events"]
    
    # 6. Дополнительные маппинги
    if "birth_time_bucket" in result and result["birth_time_bucket"] and not result.get("birth_time"):
        result["birth_time"] = result["birth_time_bucket"]
    if "user_tz" in result and result["user_tz"] and not result.get("tz"):
        result["tz"] = result["user_tz"]
    
    logging.info(f"[SETTINGS] store_get: final lang={result.get('lang')}, name={result.get('name')}, birth_date={result.get('birth_date')}")
    return result


async def store_update(uid: int, **fields) -> None:
    import logging
    _MEMORY_STORE.setdefault(uid, {}).update(fields)
    
    # 1. Сохраняем в store
    for candidate in (__store, __legacy):
        if candidate and hasattr(candidate, "update"):
            try:
                await _maybe_await(candidate.update(uid=uid, **fields))
            except Exception:
                continue
    
    # 2. Сохраняем в БД
    from app import db
    for key, value in fields.items():
        try:
            if key == "name" or key == "birth_name":
                await db.set_birth_name(uid, value)
            elif key == "birth_date":
                await db.set_birth_date(uid, value)
            elif key == "birth_time" or key == "birth_time_exact":
                await db.set_birth_time_exact(uid, value)
            elif key == "birth_place" or key == "birth_city":
                await db.set_birth_city(uid, value)
            elif key == "gender":
                await db.set_gender(uid, value)
            elif key == "categories" or key == "topics":
                # topics - это список, нужно преобразовать в CSV
                if isinstance(value, list):
                    value = ",".join(value)
                await db.set_categories(uid, value)
            elif key == "delivery_time":
                await db.set_delivery_time(uid, value)
            elif key == "tz" or key == "user_tz":
                await db.set_user_tz(uid, value)
            elif key == "lang" or key == "language":
                from app.lang_utils import save_user_language
                await save_user_language(uid, value)
        except Exception as e:
            logging.error(f"[SETTINGS] Failed to save {key}={value} to DB: {e}")


class Validator:
    @staticmethod
    def name(text: str) -> Optional[str]:
        text = text.strip()
        return text if 2 <= len(text) <= 40 else None
    
    @staticmethod
    def date(text: str) -> Optional[str]:
        text = text.strip().replace("/", ".")
        if m := re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", text):
            day, month, year = m.groups()
            try:
                datetime(int(year), int(month), int(day))
                return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
            except ValueError:
                return None
        if m := re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", text):
            year, month, day = m.groups()
            try:
                datetime(int(year), int(month), int(day))
                return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
            except ValueError:
                return None
        return None
    
    @staticmethod
    def time(text: str, allow_unknown: bool = False) -> Optional[str]:
        text = text.strip().lower()
        if allow_unknown and text in {"не знаю", "dont know", "don't know", "unknown", "unk", "?"}:
            return "unknown"
        if m := re.fullmatch(r"([01]?\d|2[0-3]):([0-5]\d)", text):
            hour, minute = m.groups()
            return f"{hour.zfill(2)}:{minute}"
        return None
    
    @staticmethod
    def place(text: str) -> Optional[str]:
        text = text.strip()
        return text if len(text) >= 2 else None


# -------- ASYNC ВАЛИДАЦИЯ ГОРОДА ДЛЯ SETTINGS --------
async def validate_city_async(city_name: str):
    """
    Асинхронная проверка существования города через Nominatim.
    Возвращает: (найден: bool, полное_имя: str)
    """
    if not GEOCODER or len(city_name) < 2:
        return False, None
    
    try:
        # Запускаем синхронный вызов в executor
        import asyncio
        loop = asyncio.get_event_loop()
        location = await loop.run_in_executor(
            None,
            lambda: GEOCODER.geocode(
                city_name, 
                exactly_one=True,
                addressdetails=True,
                language="en"
            )
        )
        
        if location:
            address = location.raw.get("address", {})
            is_city = any(key in address for key in ["city", "town", "village", "municipality"])
            
            if is_city:
                return True, location.address
        
        return False, None
        
    except Exception:
        # При ошибке принимаем город
        return True, city_name


PENDING_INPUTS: Dict[int, Dict[str, Any]] = {}


async def clear_pending_prompt(bot: types.Bot, uid: int) -> None:
    if info := PENDING_INPUTS.pop(uid, None):
        try:
            if info.get("msg_id") and info.get("chat_id"):
                await bot.delete_message(info["chat_id"], info["msg_id"])
        except Exception:
            pass


async def show_toast(message: types.Message, text: str, duration: float = 2.5) -> None:
    try:
        msg = await message.answer(text, parse_mode="HTML")
        async def auto_delete():
            await asyncio.sleep(duration)
            try:
                await msg.delete()
            except Exception:
                pass
        asyncio.create_task(auto_delete())
    except Exception:
        pass


async def get_lang_async(uid: int) -> str:
    """Асинхронная функция получения языка из БД (всегда свежий)"""
    return await get_user_language(uid)


def get_lang(settings: Dict[str, Any]) -> str:
    """Синхронная функция получения языка из settings словаря"""
    lang = settings.get("lang") or settings.get("language")
    if lang:
        return str(lang).lower().split("-")[0]
    return "en"


def format_bool(value: Any) -> str:
    return "✅" if value else "▫️"


def render_settings_overview(settings: Dict[str, Any]) -> str:
    """Render main settings overview"""
    lang = get_lang(settings)
    not_set = _t("profile.not_set", lang)
    
    # Profile data
    name = settings.get("name") or not_set
    birth_date = settings.get("birth_date") or not_set
    # Birth time с эмоджи для buckets
    birth_time_raw = settings.get("birth_time") or settings.get("birth_time_exact") or settings.get("birth_time_bucket") or not_set
    birth_time_bucket_map = {
        "morning": "🌅 Morning",
        "day": "☀️ Day", 
        "evening": "🌇 Evening",
        "night": "🌙 Night"
    }
    if lang == "ru":
        birth_time_bucket_map = {
            "morning": "🌅 Утро",
            "day": "☀️ День",
            "evening": "🌇 Вечер", 
            "night": "🌙 Ночь"
        }
    elif lang == "es":
        birth_time_bucket_map = {
            "morning": "🌅 Mañana",
            "day": "☀️ Día",
            "evening": "🌇 Tarde",
            "night": "🌙 Noche"
        }
    elif lang == "de":
        birth_time_bucket_map = {
            "morning": "🌅 Morgen",
            "day": "☀️ Tag",
            "evening": "🌇 Abend",
            "night": "🌙 Nacht"
        }
    elif lang == "pt":
        birth_time_bucket_map = {
            "morning": "🌅 Manhã",
            "day": "☀️ Dia",
            "evening": "🌇 Noite",
            "night": "🌙 Madrugada"
        }
    elif lang == "id":
        birth_time_bucket_map = {
            "morning": "🌅 Pagi",
            "day": "☀️ Siang",
            "evening": "🌇 Sore",
            "night": "🌙 Malam"
        }
    birth_time = birth_time_bucket_map.get(birth_time_raw, birth_time_raw)
    birth_place = settings.get("birth_place") or settings.get("birth_city") or not_set
    # Gender с эмоджи
    gender_code = settings.get("gender")
    gender_map = {
        "f": "👩 Female", "m": "👨 Male", "nb": "🌈 Non-binary",
        "any": "👥 Any", "skip": not_set
    }
    if lang == "ru":
        gender_map = {
            "f": "👩 Женский", "m": "👨 Мужской", "nb": "🌈 Небинарный",
            "any": "👥 Неважно", "skip": not_set
        }
    elif lang == "es":
        gender_map = {
            "f": "👩 Femenino", "m": "👨 Masculino", "nb": "🌈 No binario",
            "any": "👥 No importa", "skip": not_set
        }
    elif lang == "de":
        gender_map = {
            "f": "👩 Weiblich", "m": "👨 Männlich", "nb": "🌈 Nichtbinär",
            "any": "👥 Egal", "skip": not_set
        }
    elif lang == "pt":
        gender_map = {
            "f": "👩 Feminino", "m": "👨 Masculino", "nb": "🌈 Não binário",
            "any": "👥 Tanto faz", "skip": not_set
        }
    elif lang == "id":
        gender_map = {
            "f": "👩 Perempuan", "m": "👨 Laki-laki", "nb": "🌈 Non-binary",
            "any": "👥 Tidak penting", "skip": not_set
        }
    gender = gender_map.get(gender_code, not_set) if gender_code else not_set
    
    # Delivery settings with emojis
    delivery_time = settings.get("delivery_time", "09:00")
    current_tz = settings.get("tz", "UTC")
    
    # Эмоджи и названия для часовых поясов
    tz_display_map = {
        "Pacific/Midway": "🏝 Midway (GMT-11)",
        "Pacific/Honolulu": "🌺 Honolulu (GMT-10)",
        "America/Anchorage": "🐻 Anchorage (GMT-9)",
        "America/Los_Angeles": "🌉 Los Angeles (GMT-8)",
        "America/Denver": "🏔 Denver (GMT-7)",
        "America/Chicago": "🌽 Chicago (GMT-6)",
        "America/New_York": "🗽 New York (GMT-5)",
        "America/Caracas": "🇻🇪 Caracas (GMT-4)",
        "America/Sao_Paulo": "🇧🇷 São Paulo (GMT-3)",
        "Atlantic/South_Georgia": "🐧 South Georgia (GMT-2)",
        "Atlantic/Azores": "🇵🇹 Azores (GMT-1)",
        "UTC": "🌐 UTC (GMT+0)",
        "Europe/London": "🇬🇧 London (GMT+0)",
        "Europe/Paris": "🇫🇷 Paris (GMT+1)",
        "Europe/Athens": "🇬🇷 Athens (GMT+2)",
        "Europe/Moscow": "🇷🇺 Moscow (GMT+3)",
        "Asia/Dubai": "🇦🇪 Dubai (GMT+4)",
        "Asia/Karachi": "🇵🇰 Karachi (GMT+5)",
        "Asia/Dhaka": "🇧🇩 Dhaka (GMT+6)",
        "Asia/Bangkok": "🇹🇭 Bangkok (GMT+7)",
        "Asia/Shanghai": "🇨🇳 Shanghai (GMT+8)",
        "Asia/Tokyo": "🇯🇵 Tokyo (GMT+9)",
        "Australia/Sydney": "🦘 Sydney (GMT+10)",
        "Pacific/Noumea": "🏝 Noumea (GMT+11)",
        "Pacific/Auckland": "🥝 Auckland (GMT+12)",
    }
    # Добавляем offset-based timezones
    offset_tz_map = {
        "-11:00": "🏝 Midway (GMT-11)",
        "-10:00": "🌺 Honolulu (GMT-10)",
        "-09:00": "🐻 Anchorage (GMT-9)",
        "-08:00": "🌉 Los Angeles (GMT-8)",
        "-07:00": "🏔 Denver (GMT-7)",
        "-06:00": "🌽 Chicago (GMT-6)",
        "-05:00": "🗽 New York (GMT-5)",
        "-04:00": "🇻🇪 Caracas (GMT-4)",
        "-03:00": "🇧🇷 São Paulo (GMT-3)",
        "-02:00": "🐧 South Georgia (GMT-2)",
        "-01:00": "🇵🇹 Azores (GMT-1)",
        "+00:00": "🌐 UTC (GMT+0)",
        "+01:00": "🇫🇷 Paris (GMT+1)",
        "+02:00": "🇬🇷 Athens (GMT+2)",
        "+03:00": "🇷🇺 Moscow (GMT+3)",
        "+04:00": "🇦🇪 Dubai (GMT+4)",
        "+05:00": "🇵🇰 Karachi (GMT+5)",
        "+06:00": "🇧🇩 Dhaka (GMT+6)",
        "+07:00": "🇹🇭 Bangkok (GMT+7)",
        "+08:00": "🇨🇳 Shanghai (GMT+8)",
        "+09:00": "🇯🇵 Tokyo (GMT+9)",
        "+10:00": "🦘 Sydney (GMT+10)",
        "+11:00": "🏝 Noumea (GMT+11)",
        "+12:00": "🥝 Auckland (GMT+12)",
    }
    tz_display_map.update(offset_tz_map)
    tz_display = tz_display_map.get(current_tz, f"🌍 {current_tz}")
    
    # Темы - используем переводы и маппим старые коды
    topics_raw = settings.get("topics", ["love", "career", "daily", "events"])
    if isinstance(topics_raw, str):
        # Если topics пришли как CSV-строка, разбиваем
        topics_raw = [t.strip() for t in topics_raw.split(",") if t.strip()]
    
    topics_display_map = {
        "love": _t("topic.love_display", lang),
        "career": _t("topic.career_display", lang),
        "daily": _t("topic.daily_display", lang),
        "events": _t("topic.events_display", lang),
        # Маппинг старых кодов из onboarding
        "advice": _t("topic.daily_display", lang),
        "gen": _t("topic.daily_display", lang),  # general → daily
        "general": _t("topic.daily_display", lang),
        "work": _t("topic.career_display", lang),  # work → career
    }
    # Фильтруем и маппим
    topics_list = []
    for t in topics_raw:
        display = topics_display_map.get(t)
        if display and display not in topics_list:  # Убираем дубликаты
            topics_list.append(display)
    topics_str = ", ".join(topics_list) if topics_list else _t("topic.daily_display", lang)
    
    # Время - с эмоджи
    time_display_map = {
        "07:30": "🌅 07:30",
        "09:00": "☀️ 09:00",
        "12:00": "🌤 12:00",
        "21:00": "🌙 21:00",
    }
    time_display = time_display_map.get(delivery_time, f"⏱️ {delivery_time}")
    
    # Notifications
    notify_daily = format_bool(settings.get("notify_daily"))
    notify_events = format_bool(settings.get("notify_events"))
    
    return (
        f"⚙️ <b>{_t('overview.settings', lang)}</b>\n\n"
        f"🪐 <b>{_t('overview.profile', lang)}</b>\n"
        f"• {_t('profile.name', lang)}: <code>{name}</code>\n"
        f"• {_t('profile.birth_date', lang)}: <code>{birth_date}</code>\n"
        f"• {_t('profile.birth_time', lang)}: <code>{birth_time}</code>\n"
        f"• {_t('profile.birth_place', lang)}: <code>{birth_place}</code>\n"
        f"• {_t('profile.gender', lang)}: <code>{gender}</code>\n\n"
        f"🚀 <b>{_t('overview.horoscope_delivery', lang)}</b>\n"
        f"• {_t('overview.time', lang)}: {time_display}\n"
        f"• {_t('overview.timezone', lang)}: {tz_display}\n"
        f"• {_t('overview.topics', lang)}: {topics_str}\n\n"
        f"⭐ <b>{_t('overview.notifications', lang)}</b>\n"
        f"• {_t('freq.daily', lang)}: {notify_daily}\n"
        f"• {_t('freq.events', lang)}: {notify_events}"
    )



def kb_main_menu(lang: str) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    
    kb.button(text=_t("menu.profile", lang), callback_data="st:profile")
    kb.button(text=_t("menu.delivery", lang), callback_data="st:delivery")
    kb.button(text=_t("menu.notifications", lang), callback_data="st:notifs")
    kb.button(text=_t("menu.language", lang), callback_data="st:lang")
    kb.button(text=_t("menu.main", lang), callback_data="main:menu")
    kb.adjust(2, 2, 1)
    return kb.as_markup()


def kb_profile_menu(lang: str) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text=f"✍️ {_t('profile.name', lang)}", callback_data="st:edit:name")
    kb.button(text=f"📅 {_t('profile.birth_date', lang)}", callback_data="st:edit:birth_date")
    kb.button(text=f"⌚ {_t('profile.birth_time', lang)}", callback_data="st:edit:birth_time")
    kb.button(text=f"📍 {_t('profile.birth_place', lang)}", callback_data="st:edit:birth_place")
    kb.button(text=f"🎭 {_t('profile.gender', lang)}", callback_data="st:edit:gender")
    kb.button(text=_t('btn.back', lang), callback_data="st:back")
    kb.adjust(2, 2, 1, 1)
    return kb.as_markup()


def kb_gender_select(lang: str) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    print(f"DEBUG kb_gender_select: lang={lang}, nb={_t('gender.nb', lang)}")
    kb.button(text=_t('gender.f', lang), callback_data="st:set:gender:f")
    kb.button(text=_t('gender.m', lang), callback_data="st:set:gender:m")
    kb.button(text=_t('gender.nb', lang), callback_data="st:set:gender:nb")
    kb.button(text=_t('gender.na', lang), callback_data="st:set:gender:na")
    kb.button(text=_t('btn.back', lang), callback_data="st:profile")
    kb.adjust(2, 2, 1)
    return kb.as_markup()


def kb_language_select(lang: str) -> types.InlineKeyboardMarkup:
    languages = [
        ("🇬🇧 English", "en"), ("🇷🇺 Русский", "ru"), ("🇪🇸 Español", "es"),
        ("🇩🇪 Deutsch", "de"), ("🇵🇹 Português", "pt"), ("🇮🇩 Indonesia", "id"),
    ]
    kb = InlineKeyboardBuilder()
    for title, code in languages:
        kb.button(text=title, callback_data=f"st:set:lang:{code}")
    kb.button(text=_t('btn.back', lang), callback_data="st:back")
    kb.adjust(2, 2, 2, 1)
    return kb.as_markup()


def kb_delivery_menu(lang: str, settings: Dict[str, Any]) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    quick_times = ["07:00", "08:00", "09:00", "10:00", "12:00", "18:00", "21:00"]
    # Current time for comparison: '{}'
    for time in quick_times:
        kb.button(text=f"⏰ {time}", callback_data=f"st:set:time:{time}")
    kb.adjust(4, 3)
    kb.button(text=_t('btn.custom', lang), callback_data="st:ask:time_custom")
    kb.adjust(1)
    freq = settings.get("delivery_freq", "daily")
    kb.button(text=f"{'✅' if freq == 'daily' else '▫️'} {_t('freq.daily', lang)}", callback_data="st:set:freq:daily")
    kb.button(text=f"{'✅' if freq == 'events' else '▫️'} {_t('freq.events', lang)}", callback_data="st:set:freq:events")
    kb.adjust(2)
    timezones = ["UTC", "Europe/London", "Europe/Madrid", "Europe/Moscow", "Europe/Kyiv", "Asia/Dubai", "Asia/Almaty", "America/New_York"]
    for tz in timezones:
        kb.button(text=f"🕰 {tz}", callback_data=f"st:set:tz:{tz}")
    kb.adjust(2, 2, 2, 2)
    kb.button(text=_t('btn.back', lang), callback_data="st:back")
    return kb.as_markup()


def kb_notifications_menu(lang: str, settings: Dict[str, Any]) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    daily_status = format_bool(settings.get("notify_daily"))
    events_status = format_bool(settings.get("notify_events"))
    kb.button(text=f"{daily_status} {_t('freq.daily', lang)}", callback_data="st:toggle:daily")
    kb.button(text=f"{events_status} {_t('freq.events', lang)}", callback_data="st:toggle:events")
    kb.button(text=_t('btn.back', lang), callback_data="st:back")
    kb.adjust(2, 1)
    return kb.as_markup()


router = Router(name="settings_professional")


@router.message(Command("settings"))
async def cmd_settings(message: types.Message):
    uid = message.from_user.id
    settings = await store_get(uid)
    # Получаем свежий язык из БД
    lang = await get_lang_async(uid)
    await message.answer(render_settings_overview(settings), reply_markup=kb_main_menu(lang), parse_mode="HTML")


@router.callback_query(F.data == "main:settings")
async def nav_open_settings(callback: types.CallbackQuery):
    uid = callback.from_user.id
    await clear_pending_prompt(callback.bot, uid)
    settings = await store_get(uid)
    # Получаем свежий язык из БД
    lang = await get_lang_async(uid)
    try:
        await callback.message.edit_text(render_settings_overview(settings), reply_markup=kb_main_menu(lang), parse_mode="HTML")
    except Exception:
        await callback.message.answer(render_settings_overview(settings), reply_markup=kb_main_menu(lang), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "st:back")
async def nav_back_to_main(callback: types.CallbackQuery):
    uid = callback.from_user.id
    await clear_pending_prompt(callback.bot, uid)
    settings = await store_get(uid)
    # Получаем свежий язык из БД
    lang = await get_lang_async(uid)
    try:
        await callback.message.edit_text(render_settings_overview(settings), reply_markup=kb_main_menu(lang), parse_mode="HTML")
    except Exception:
        await callback.message.answer(render_settings_overview(settings), reply_markup=kb_main_menu(lang), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "st:profile")
async def section_profile(callback: types.CallbackQuery):
    uid = callback.from_user.id
    await clear_pending_prompt(callback.bot, uid)
    settings = await store_get(uid)
    lang = get_lang(settings)
    text = f"{_t('profile.title', lang)}\n\n{_t('profile.intro', lang)}"
    try:
        await callback.message.edit_text(text, reply_markup=kb_profile_menu(lang), parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=kb_profile_menu(lang), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("st:edit:"))
async def edit_profile_field(callback: types.CallbackQuery):
    uid = callback.from_user.id
    await clear_pending_prompt(callback.bot, uid)
    field = callback.data.split(":")[-1]
    settings = await store_get(uid)
    lang = get_lang(settings)
    
    if field == "gender":
        try:
            await callback.message.edit_text("🔭 <b>" + ("Чтобы точнее рассчитать натальную карту, укажи твой пол. Но можно пропустить." if lang == "ru" else "To calculate your natal chart more accurately, specify your gender. But you can skip it.") + "</b>", reply_markup=kb_gender_select(lang), parse_mode="HTML")
        except Exception:
            await callback.message.answer("🔭 <b>" + ("Чтобы точнее рассчитать натальную карту, укажи твой пол. Но можно пропустить." if lang == "ru" else "To calculate your natal chart more accurately, specify your gender. But you can skip it.") + "</b>", reply_markup=kb_gender_select(lang), parse_mode="HTML")
        await callback.answer()
        return
    
    prompt_keys = {"name": "ask.name", "birth_date": "ask.birth_date", "birth_time": "ask.birth_time", "birth_place": "ask.birth_place"}
    prompt = _t(prompt_keys.get(field, "ask.name"), lang)
    
    try:
        msg = await callback.message.edit_text(prompt, parse_mode="HTML")
        msg_id, chat_id = msg.message_id, msg.chat.id
    except Exception:
        msg = await callback.message.answer(prompt, parse_mode="HTML")
        msg_id, chat_id = msg.message_id, msg.chat.id
    
    PENDING_INPUTS[uid] = {"field": field, "msg_id": msg_id, "chat_id": chat_id}
    await callback.answer()


@router.callback_query(F.data.startswith("st:set:gender:"))
async def set_gender(callback: types.CallbackQuery):
    uid = callback.from_user.id
    code = callback.data.split(":")[-1]
    gender_map = {"f": ("👩", "gender.f"), "m": ("👨", "gender.m"), "nb": ("🧑", "gender.nb"), "na": ("🙈", "gender.na")}
    if code not in gender_map:
        await callback.answer("❌")
        return
    emoji, trans_key = gender_map[code]
    settings = await store_get(uid)
    lang = get_lang(settings)
    # ИСПРАВЛЕНО: сохраняем код, а не эмоджи
    await store_update(uid, gender=code)
    # Toast removed)
    settings = await store_get(uid)
    try:
        await callback.message.edit_text(render_settings_overview(settings), reply_markup=kb_main_menu(lang), parse_mode="HTML")
    except Exception:
        await callback.message.answer(render_settings_overview(settings), reply_markup=kb_main_menu(lang), parse_mode="HTML")
    await callback.answer()



@router.callback_query(F.data == "st:delivery")
async def section_delivery(callback: types.CallbackQuery):
    uid = callback.from_user.id
    await clear_pending_prompt(callback.bot, uid)
    settings = await store_get(uid)
    lang = get_lang(settings)
    current_time = settings.get("delivery_time", "09:00")
    current_tz = settings.get("tz", "UTC")
    
    # Получаем темы и используем переводы
    topics = settings.get("topics", ["love", "career", "daily", "events"])
    if isinstance(topics, str):
        topics = [t.strip() for t in topics.split(",") if t.strip()]
    
    # Маппинг старых названий в новые
    topic_map = {
        "love": "love", "career": "career", "daily": "daily", "events": "events",
        "advice": "daily", "gen": "daily", "general": "daily", "work": "career"
    }
    normalized_topics = []
    for t in topics:
        normalized = topic_map.get(t, t)
        if normalized not in normalized_topics:
            normalized_topics.append(normalized)
    
    topics_list = [_t(f"topic.{t}_display", lang) for t in normalized_topics]
    topics_str = ", ".join(topics_list)
    
    # Эмоджи для часовых поясов
    tz_emoji_map = {
        "Pacific/Midway": "🏝", "Pacific/Honolulu": "🌺", "America/Anchorage": "🐻",
        "America/Los_Angeles": "🌉", "America/Denver": "🏔", "America/Chicago": "🌽",
        "America/New_York": "🗽", "America/Caracas": "🇻🇪", "America/Sao_Paulo": "🇧🇷",
        "Atlantic/South_Georgia": "🐧", "Atlantic/Azores": "🇵🇹", "UTC": "🌐",
        "Europe/London": "🇬🇧", "Europe/Paris": "🇫🇷", "Europe/Athens": "🇬🇷",
        "Europe/Moscow": "🇷🇺", "Asia/Dubai": "🇦🇪", "Asia/Karachi": "🇵🇰",
        "Asia/Dhaka": "🇧🇩", "Asia/Bangkok": "🇹🇭", "Asia/Shanghai": "🇨🇳",
        "Asia/Tokyo": "🇯🇵", "Australia/Sydney": "🦘", "Pacific/Noumea": "🏝",
        "Pacific/Auckland": "🥝"
    }
    tz_emoji = tz_emoji_map.get(current_tz, "🌍")
    
    text = (
        f"{_t('delivery.title', lang)}\n\n"
        f"{_t('delivery.intro', lang)}\n\n"
        f"{_t('delivery.time', lang)}: <code>{current_time}</code>\n"
        f"{tz_emoji} <b>{_t('overview.timezone', lang)}:</b> <code>{current_tz}</code>\n"
        f"{_t('delivery.topics', lang)}: <code>{topics_str}</code>"
    )
    try:
        await callback.message.edit_text(text, reply_markup=kb_delivery_menu_v2(lang, settings), parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=kb_delivery_menu_v2(lang, settings), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("st:set:time:"))
async def set_delivery_time(callback: types.CallbackQuery):
    uid = callback.from_user.id
    # Правильно извлекаем время (например, "st:set:time:09:00" -> "09:00")
    time = ":".join(callback.data.split(":")[3:])
    
    # Сохраняем
    await store_update(uid, delivery_time=time)
    
    # Перепланируем уведомления
    if schedule_for_user:
        try:
            await schedule_for_user(uid)
        except Exception as e:
            print(f"[SCHEDULER] Ошибка при перепланировании для {uid}: {e}")
    
    # Получаем настройки
    settings = await store_get(uid)
    lang = get_lang(settings)
    
    # Обновляем клавиатуру с галочкой
    try:
        new_markup = kb_time_select(lang, time)
        await callback.message.edit_reply_markup(reply_markup=new_markup)
    except Exception as e:
        print(f"ERROR updating time keyboard: {e}")
    
    await callback.answer()


@router.callback_query(F.data == "st:ask:time_custom")
async def ask_custom_time(callback: types.CallbackQuery):
    uid = callback.from_user.id
    await clear_pending_prompt(callback.bot, uid)
    settings = await store_get(uid)
    lang = get_lang(settings)
    
    text = ("⌨️ <b>Введите своё время</b>\n\nФормат: <code>ЧЧ:ММ</code>\nПример: <code>14:30</code> или <code>09:00</code>" if lang == "ru" else "⌨️ <b>Enter your time</b>\n\nFormat: <code>HH:MM</code>\nExample: <code>14:30</code> or <code>09:00</code>")

    try:
        msg = await callback.message.edit_text(text, parse_mode="HTML")
        msg_id, chat_id = msg.message_id, msg.chat.id
    except Exception:
        msg = await callback.message.answer(text, parse_mode="HTML")
        msg_id, chat_id = msg.message_id, msg.chat.id
    
    PENDING_INPUTS[uid] = {"field": "delivery_time", "msg_id": msg_id, "chat_id": chat_id}
    await callback.answer()


@router.callback_query(F.data.startswith("st:set:freq:"))
async def set_frequency(callback: types.CallbackQuery):
    uid = callback.from_user.id
    freq = callback.data.split(":")[-1]
    await store_update(uid, delivery_freq=freq)
    settings = await store_get(uid)
    lang = get_lang(settings)
    
    try:
        await callback.message.edit_reply_markup(
            reply_markup=kb_delivery_menu_v2(lang, settings)
        )
    except Exception:
        pass
    
    await callback.answer()


@router.callback_query(F.data.startswith("st:set:tz:"))
async def set_timezone(callback: types.CallbackQuery):
    uid = callback.from_user.id
    tz = callback.data.replace("st:set:tz:", "")
    
    await store_update(uid, tz=tz)
    
    # Перепланируем уведомления с новым часовым поясом
    if schedule_for_user:
        try:
            await schedule_for_user(uid)
        except Exception as e:
            print(f"[SCHEDULER] Ошибка при перепланировании для {uid}: {e}")
    
    settings = await store_get(uid)
    lang = get_lang(settings)
    
    # Обновляем только клавиатуру с галочкой
    try:
        await callback.message.edit_reply_markup(
            reply_markup=kb_timezone_select(lang, tz)
        )
    except Exception:
        pass
    
    await callback.answer()


@router.callback_query(F.data == "st:notifs")
async def section_notifications(callback: types.CallbackQuery):
    uid = callback.from_user.id
    await clear_pending_prompt(callback.bot, uid)
    settings = await store_get(uid)
    lang = get_lang(settings)
    text = f"{_t('notifs.title', lang)}"
    try:
        await callback.message.edit_text(text, reply_markup=kb_notifications_menu_v2(lang, settings), parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=kb_notifications_menu_v2(lang, settings), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.in_({"st:toggle:daily", "st:toggle:events"}))
async def toggle_notification(callback: types.CallbackQuery):
    uid = callback.from_user.id
    notif_type = "notify_daily" if callback.data.endswith("daily") else "notify_events"
    settings = await store_get(uid)
    current_value = settings.get(notif_type, False)
    new_value = not current_value
    await store_update(uid, **{notif_type: new_value})
    settings = await store_get(uid)
    lang = get_lang(settings)
    
    try:
        await callback.message.edit_reply_markup(
            reply_markup=kb_notifications_menu_v2(lang, settings)
        )
    except Exception:
        pass
    
    await callback.answer()


@router.callback_query(F.data == "st:lang")
async def section_language(callback: types.CallbackQuery):
    uid = callback.from_user.id
    await clear_pending_prompt(callback.bot, uid)
    settings = await store_get(uid)
    lang = get_lang(settings)
    text = f"{_t('lang.title', lang)}"
    try:
        await callback.message.edit_text(text, reply_markup=kb_language_select(lang), parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=kb_language_select(lang), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("st:set:lang:"))
async def set_language(callback: types.CallbackQuery):
    import logging
    import asyncio
    uid = callback.from_user.id
    lang_code = callback.data.split(":")[-1].lower()
    logging.info(f"[SETTINGS] set_language: user {uid}, changing to lang={lang_code}")
    
    # Сохраняем через store_update (который обновит _MEMORY_STORE, store и БД)
    await store_update(uid, lang=lang_code, language=lang_code)
    logging.info(f"[SETTINGS] set_language: saved lang={lang_code} to DB and store")
    
    # Очищаем кеш чтобы гарантировать загрузку свежих данных из БД
    if uid in _MEMORY_STORE:
        del _MEMORY_STORE[uid]
    logging.info(f"[SETTINGS] set_language: cleared cache for user {uid}")
    
    # Небольшая задержка чтобы БД успела обновиться
    await asyncio.sleep(0.1)
    
    # Получаем обновлённые settings (теперь точно из БД с новым языком)
    settings = await store_get(uid)
    logging.info(f"[SETTINGS] set_language: reloaded settings, lang={get_lang(settings)}")
    lang = get_lang(settings)
    
    # Обновляем интерфейс на новом языке
    try:
        await callback.message.edit_text(
            render_settings_overview(settings), 
            reply_markup=kb_main_menu(lang), 
            parse_mode="HTML"
        )
    except Exception:
        await callback.message.answer(
            render_settings_overview(settings), 
            reply_markup=kb_main_menu(lang), 
            parse_mode="HTML"
        )
    await callback.answer()


@router.message(F.text)
async def handle_text_input(message: types.Message):
    uid = message.from_user.id
    if uid not in PENDING_INPUTS:
        return
    pending = PENDING_INPUTS[uid]
    field = pending.get("field")
    text = (message.text or "").strip()
    if text.startswith("/"):
        return
    
    settings = await store_get(uid)
    lang = get_lang(settings)
    
    validation_result = None
    error_key = None
    success_key = None
    
    if field == "name":
        validation_result = Validator.name(text)
        error_key = "err.short"
        success_key = "ok.name"
    elif field == "birth_date":
        validation_result = Validator.date(text)
        error_key = "err.date"
        success_key = "ok.birth_date"
    elif field == "birth_time":
        validation_result = Validator.time(text, allow_unknown=True)
        error_key = "err.time_or_unknown"
        success_key = "ok.birth_time"
    elif field == "birth_place":
        # Async валидация города
        is_valid, full_name = await validate_city_async(text)
        
        if not is_valid:
            await message.reply(
                _t("err.city_not_found", lang) if _t("err.city_not_found", lang) 
                else "🤔 City not found. Try again? Example: London, Paris, Moscow",
                parse_mode="HTML"
            )
            return
        
        validation_result = full_name or text
        error_key = "err.short"
        success_key = "ok.birth_place"
    elif field == "delivery_time":
        validation_result = Validator.time(text, allow_unknown=False)
        error_key = "err.time"
        success_key = "ok.delivery_time"
    
    if validation_result is None:
        await message.reply(_t(error_key, lang), parse_mode="HTML")
        return
    
    await store_update(uid, **{field: validation_result})
    # Получаем имя для сообщения
    name_for_message = settings.get("name") or settings.get("birth_name") or "Friend"
    # Для delivery_time передаём также параметр time
    if field == "delivery_time":
        await show_toast(message, _t(success_key, lang, name=name_for_message, time=validation_result))
    else:
        await show_toast(message, _t(success_key, lang, v=validation_result, name=name_for_message))
    await clear_pending_prompt(message.bot, uid)
    settings = await store_get(uid)
    
    try:
        await message.bot.edit_message_text(
            render_settings_overview(settings),
            chat_id=pending["chat_id"],
            message_id=pending["msg_id"],
            reply_markup=kb_main_menu(lang),
            parse_mode="HTML"
        )
    except Exception:
        await message.answer(render_settings_overview(settings), reply_markup=kb_main_menu(lang), parse_mode="HTML")


# УЛУЧШЕННЫЕ КЛАВИАТУРЫ V2
def kb_delivery_menu_v2(lang: str, settings: Dict[str, Any]) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    
    # 4 основные кнопки
    kb.button(
        text=_t("delivery.notification_time_btn", lang),
        callback_data="st:delivery:time"
    )
    kb.button(
        text=_t("delivery.topics_btn", lang),
        callback_data="st:delivery:topics"
    )
    kb.button(
        text=_t("delivery.timezone_btn", lang),
        callback_data="st:delivery:tz"
    )
    kb.button(
        text=_t("btn.back", lang),
        callback_data="st:back"
    )
    kb.adjust(2, 2)
    
    return kb.as_markup()

def kb_time_select(lang: str, current: str = "09:00") -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    
    # 4 популярных времени с выделением текущего
    times = [
        ("07:30", "🌅 07:30"),
        ("09:00", "☀️ 09:00"),
        ("12:00", "🌤 12:00"),
        ("21:00", "🌙 21:00"),
    ]
    
    for time_val, time_label in times:
        # Выделяем выбранное
        if str(time_val) == str(current):
            text = f"✅ {time_label}"
        else:
            text = time_label
        kb.button(text=text, callback_data=f"st:set:time:{time_val}")
    kb.adjust(2, 2)
    
    # Своё время
    kb.button(
        text=_t("delivery.enter_custom_time", lang),
        callback_data="st:ask:time_custom"
    )
    kb.adjust(1)
    
    kb.button(text=_t("btn.back", lang), callback_data="st:delivery")
    return kb.as_markup()

def kb_timezone_select(lang: str, current: str = "UTC") -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    
    # 24 часовых пояса по порядку от -12 до +12
    timezones = [
        ("Pacific/Midway", "🏝 Midway (GMT-11)"),
        ("Pacific/Honolulu", "🌺 Honolulu (GMT-10)"),
        ("America/Anchorage", "🐻 Anchorage (GMT-9)"),
        ("America/Los_Angeles", "🌉 Los Angeles (GMT-8)"),
        ("America/Denver", "🏔 Denver (GMT-7)"),
        ("America/Chicago", "🌽 Chicago (GMT-6)"),
        ("America/New_York", "🗽 New York (GMT-5)"),
        ("America/Caracas", "🇻🇪 Caracas (GMT-4)"),
        ("America/Sao_Paulo", "🇧🇷 São Paulo (GMT-3)"),
        ("Atlantic/South_Georgia", "🐧 South Georgia (GMT-2)"),
        ("Atlantic/Azores", "🇵🇹 Azores (GMT-1)"),
        ("UTC", "🌐 UTC (GMT+0)"),
        ("Europe/London", "🇬🇧 London (GMT+0)"),
        ("Europe/Paris", "🇫🇷 Paris (GMT+1)"),
        ("Europe/Athens", "🇬🇷 Athens (GMT+2)"),
        ("Europe/Moscow", "🇷🇺 Moscow (GMT+3)"),
        ("Asia/Dubai", "🇦🇪 Dubai (GMT+4)"),
        ("Asia/Karachi", "🇵🇰 Karachi (GMT+5)"),
        ("Asia/Dhaka", "🇧🇩 Dhaka (GMT+6)"),
        ("Asia/Bangkok", "🇹🇭 Bangkok (GMT+7)"),
        ("Asia/Shanghai", "🇨🇳 Shanghai (GMT+8)"),
        ("Asia/Tokyo", "🇯🇵 Tokyo (GMT+9)"),
        ("Australia/Sydney", "🦘 Sydney (GMT+10)"),
        ("Pacific/Noumea", "🏝 Noumea (GMT+11)"),
        ("Pacific/Auckland", "🥝 Auckland (GMT+12)"),
    ]
    
    for tz_id, tz_label in timezones:
        # Выделяем текущий
        if tz_id == current:
            text = f"✅ {tz_label}"
        else:
            text = tz_label
        kb.button(text=text, callback_data=f"st:set:tz:{tz_id}")
    
    kb.adjust(2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1)  # 12 рядов по 2 кнопки + широкая кнопка назад
    
    kb.button(text=_t("btn.back", lang), callback_data="st:delivery")
    return kb.as_markup()

def kb_notifications_menu_v2(lang: str, settings: Dict[str, Any]) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    
    kb.button(text=_t("notifs.select_types", lang), callback_data="st:noop")
    kb.adjust(1)
    
    daily_status = format_bool(settings.get("notify_daily"))
    events_status = format_bool(settings.get("notify_events"))
    lunar_status = format_bool(settings.get("notify_lunar", False))
    retro_status = format_bool(settings.get("notify_retrograde", False))
    
    kb.button(
        text=f"{daily_status} " + _t("notifs.daily_horoscope", lang),
        callback_data="st:toggle:daily"
    )
    kb.button(
        text=f"{events_status} " + _t("notifs.important_events", lang),
        callback_data="st:toggle:events"
    )
    kb.button(
        text=f"{lunar_status} " + _t("notifs.lunar_calendar", lang),
        callback_data="st:toggle:lunar"
    )
    kb.button(
        text=f"{retro_status} " + _t("notifs.mercury_retro", lang),
        callback_data="st:toggle:retrograde"
    )
    kb.adjust(1, 1, 1, 1)
    
    # Тихий режим
    kb.button(
        text=_t("notifs.quiet_mode", lang),
        callback_data="st:quiet_mode"
    )
    kb.adjust(1)
    
    kb.button(text=_t("btn.back", lang), callback_data="st:back")
    return kb.as_markup()


def kb_topics_select(lang: str, settings: Dict[str, Any]) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    
    # Получаем выбранные темы
    topics = settings.get("topics", ["love", "career", "daily", "events"])
    # DEBUG
    print(f"DEBUG kb_topics_select: current topics = {topics}")
    
    # 4 темы
    topics_list = [
        ("love", _t("topic.love_display", lang)),
        ("career", _t("topic.career_display", lang)),
        ("daily", _t("topic.daily_display", lang)),
        ("events", _t("topic.events_display", lang)),
    ]
    
    for topic_id, topic_label in topics_list:
        # Выделяем выбранные
        if topic_id in topics:
            text = f"✅ {topic_label}"
        else:
            text = f"▫️ {topic_label}"
        kb.button(text=text, callback_data=f"st:toggle:topic:{topic_id}")
    kb.adjust(2, 2)  # 4 темы в 2 колонки
    
    kb.button(text=_t('btn.back', lang), callback_data="st:delivery")
    kb.adjust(2, 2, 1)  # 2 ряда по 2 кнопки, потом 1 широкая кнопка
    return kb.as_markup()

@router.callback_query(F.data == "st:delivery:time")
async def show_time_select(callback: types.CallbackQuery):
    uid = callback.from_user.id
    settings = await store_get(uid)
    lang = get_lang(settings)
    current_time = settings.get("delivery_time", "09:00")
    
    # Тексты на всех языках
    texts = {
        "ru": "💫 <b>Выбери своё звездное время</b>\n\nНастрой минуту и час — и Вселенная постучится мягко и вовремя 🚀",
        "en": "💫 <b>Choose your stellar time</b>\n\nSet the minute and hour — and the Universe will knock gently and on time 🚀",
        "es": "💫 <b>Elige tu hora estelar</b>\n\nConfigura el minuto y la hora — y el Universo llamará suavemente y a tiempo 🚀",
        "de": "💫 <b>Wähle deine Sternenzeit</b>\n\nStelle Minute und Stunde ein — und das Universum klopft sanft und pünktlich 🚀",
        "pt": "💫 <b>Escolhe a tua hora estelar</b>\n\nConfigura o minuto e a hora — e o Universo baterá suavemente e a tempo 🚀",
        "id": "💫 <b>Pilih waktu bintangmu</b>\n\nAtur menit dan jam — dan Alam Semesta akan mengetuk dengan lembut dan tepat waktu 🚀"
    }
    text = texts.get(lang, texts["en"])

    try:
        await callback.message.edit_text(text, reply_markup=kb_time_select(lang, current_time), parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=kb_time_select(lang, current_time), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "st:delivery:tz")
async def show_tz_select(callback: types.CallbackQuery):
    uid = callback.from_user.id
    settings = await store_get(uid)
    lang = get_lang(settings)
    current_tz = settings.get("tz", "UTC")
    
    # Тексты на всех языках
    texts = {
        "ru": f"🪐 <b>Настрой часовой пояс</b>\n\nСинхронизируемся с твоим ритмом Вселенной 🌙\n\nТекущий: <code>{current_tz}</code>",
        "en": f"🪐 <b>Set your time zone</b>\n\nSynchronizing with your Universe rhythm 🌙\n\nCurrent: <code>{current_tz}</code>",
        "es": f"🪐 <b>Configura tu zona horaria</b>\n\nSincronizando con tu ritmo del Universo 🌙\n\nActual: <code>{current_tz}</code>",
        "de": f"🪐 <b>Stelle deine Zeitzone ein</b>\n\nSynchronisierung mit deinem Universumsrhythmus 🌙\n\nAktuell: <code>{current_tz}</code>",
        "pt": f"🪐 <b>Configura o teu fuso horário</b>\n\nSincronizando com o teu ritmo do Universo 🌙\n\nAtual: <code>{current_tz}</code>",
        "id": f"🪐 <b>Atur zona waktumu</b>\n\nMenyinkronkan dengan ritme Alam Semestamu 🌙\n\nSaat ini: <code>{current_tz}</code>"
    }
    text = texts.get(lang, texts["en"])
    try:
        await callback.message.edit_text(text, reply_markup=kb_timezone_select(lang, current_tz), parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=kb_timezone_select(lang, current_tz), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "st:noop")
async def noop_handler(callback: types.CallbackQuery):
    await callback.answer()

@router.callback_query(F.data.in_({"st:toggle:lunar", "st:toggle:retrograde"}))
async def toggle_new_notifs(callback: types.CallbackQuery):
    uid = callback.from_user.id
    notif_type = "notify_lunar" if callback.data.endswith("lunar") else "notify_retrograde"
    settings = await store_get(uid)
    current_value = settings.get(notif_type, False)
    new_value = not current_value
    await store_update(uid, **{notif_type: new_value})
    settings = await store_get(uid)
    lang = get_lang(settings)
    
    try:
        await callback.message.edit_reply_markup(
            reply_markup=kb_notifications_menu_v2(lang, settings)
        )
    except Exception:
        pass
    
    await callback.answer()



@router.callback_query(F.data == "st:delivery:topics")
async def show_topics_select(callback: types.CallbackQuery):
    uid = callback.from_user.id
    settings = await store_get(uid)
    lang = get_lang(settings)
    
    # Тексты на всех языках
    texts = {
        "ru": "🪐 <b>Выбери интересующие темы</b>\n\nЯ отфильтрую космический шум 🔭, а ты будешь получать только то, что реально интересно ✨",
        "en": "🪐 <b>Select topics of interest</b>\n\nI'll filter out the cosmic noise 🔭, and you'll get only what's really interesting ✨",
        "es": "🪐 <b>Selecciona temas de interés</b>\n\nFiltraré el ruido cósmico 🔭, y recibirás solo lo que realmente te interesa ✨",
        "de": "🪐 <b>Wähle interessante Themen</b>\n\nIch filtere das kosmische Rauschen 🔭, und du erhältst nur das, was wirklich interessiert ✨",
        "pt": "🪐 <b>Seleciona tópicos de interesse</b>\n\nVou filtrar o ruído cósmico 🔭, e receberás apenas o que realmente interessa ✨",
        "id": "🪐 <b>Pilih topik yang menarik</b>\n\nAku akan menyaring kebisingan kosmik 🔭, dan kamu akan menerima hanya yang benar-benar menarik ✨"
    }
    text = texts.get(lang, texts["en"])
    try:
        await callback.message.edit_text(text, reply_markup=kb_topics_select(lang, settings), parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=kb_topics_select(lang, settings), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("st:toggle:topic:"))
async def toggle_topic(callback: types.CallbackQuery):
    uid = callback.from_user.id
    topic = callback.data.split(":")[-1]
    settings = await store_get(uid)
    lang = get_lang(settings)
    
    # Получаем текущие темы
    topics = settings.get("topics", ["love", "career", "daily", "events"])
    
    # Переключаем тему
    if topic in topics:
        topics.remove(topic)
    else:
        topics.append(topic)
    
    # Сохраняем
    await store_update(uid, topics=topics)
    # Принудительно обновляем memory store
    if uid in _MEMORY_STORE:
        _MEMORY_STORE[uid]["topics"] = topics
    
    # ВАЖНО: Получаем свежие данные
    settings = await store_get(uid)
    
    # Обновляем клавиатуру с новыми данными
    try:
        new_markup = kb_topics_select(lang, settings)
        await callback.message.edit_reply_markup(reply_markup=new_markup)
    except Exception:
        pass
    
    await callback.answer()

@router.callback_query(F.data == "st:quiet_mode")
async def quiet_mode_placeholder(callback: types.CallbackQuery):
    settings = await store_get(callback.from_user.id)
    lang = get_lang(settings)
    await callback.answer("🔜 Скоро!", show_alert=True)

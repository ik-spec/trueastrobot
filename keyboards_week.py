from __future__ import annotations
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def _t_or(key: str, lang: str, default: str) -> str:
    """
    Возвращаем перевод, а если его нет (пусто ИЛИ вернулся сам ключ),
    подставляем дефолтную подпись.
    """
    try:
        from app.i18n import t as _t
        val = _t(key, lang)
        if not val:
            return default
        val = str(val).strip()
        if val == "" or val == key:
            return default
        return val
    except Exception:
        return default

def kb_week(lang: str = "ru") -> InlineKeyboardMarkup:
    title   = _t_or("week.header",      lang, "🌸 Гороскоп на неделю")
    b_luna  = _t_or("week.btn.luna",    lang, "🌙 Луна")
    b_facts = _t_or("week.btn.facts",   lang, "✨ Факты")
    b_career= _t_or("week.btn.career",  lang, "💼 Карьера")
    b_love  = _t_or("week.btn.love",    lang, "❤️ Любовь")
    b_health= _t_or("week.btn.health",  lang, "🌿 Здоровье")
    b_advice= _t_or("week.btn.advice",  lang, "🔮 Совет")
    b_back  = _t_or("week.btn.back",    lang, "⬅️ Назад")

    rows = [
        [InlineKeyboardButton(text=title, callback_data="week:overview")],
        [InlineKeyboardButton(text=b_luna,  callback_data="week:section:luna"),
         InlineKeyboardButton(text=b_facts, callback_data="week:section:facts")],
        [InlineKeyboardButton(text=b_career, callback_data="week:section:career"),
         InlineKeyboardButton(text=b_love,   callback_data="week:section:love")],
        [InlineKeyboardButton(text=b_health, callback_data="week:section:health"),
         InlineKeyboardButton(text=b_advice, callback_data="week:section:advice")],
        [InlineKeyboardButton(text=b_back, callback_data="main:menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)

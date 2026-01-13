from __future__ import annotations
import logging
from datetime import datetime, timezone

from aiogram import Router, F
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery

from app.features.horoscope_week import (
    render_week_horoscope, render_week_section
)
from app.keyboards_week import kb_week

router = Router(name="week")

def _lang(cb: CallbackQuery) -> str:
    try:
        code = (getattr(getattr(cb, "from_user", None), "language_code", "") or "en").split("-")[0].lower()
        return code
    except Exception:
        return "en"

def _user_profile(cb: CallbackQuery) -> dict:
    u = cb.from_user
    return {
        "user_id": u.id,
        "name": (u.first_name or "")[:64],
        "timezone": "Europe/Madrid",
        "zodiac_sign": (getattr(u, "zodiac_sign", None) or "").lower(),
        "birth_date": getattr(u, "birth_date", None),
    }

async def _edit(cb: CallbackQuery, text: str, lang: str):
    markup = kb_week(lang)
    try:
        await cb.message.edit_text(text, parse_mode="Markdown", disable_web_page_preview=True, reply_markup=markup)
        return True
    except TelegramBadRequest as e:
        if "message is not modified" in str(e).lower():
            try: await cb.answer()
            except Exception: pass
            return False
        try:
            await cb.message.answer(text, parse_mode="Markdown", disable_web_page_preview=True, reply_markup=markup)
            return True
        except Exception:
            logging.exception("week::_edit fallback failed")
            return False

@router.callback_query(F.data == "main:week")
async def open_week(cb: CallbackQuery):
    lang = _lang(cb)
    u = _user_profile(cb)
    text = render_week_horoscope(u, datetime.now(timezone.utc))
    await _edit(cb, text, lang)
    try: await cb.answer()
    except Exception: pass

@router.callback_query(F.data == "week:overview")
async def week_overview(cb: CallbackQuery):
    lang = _lang(cb)
    u = _user_profile(cb)
    text = render_week_horoscope(u, datetime.now(timezone.utc))
    await _edit(cb, text, lang)
    try: await cb.answer()
    except Exception: pass

@router.callback_query(F.data.regexp(r"^week:section:(luna|facts|career|love|health|advice)$"))
async def week_section(cb: CallbackQuery):
    lang = _lang(cb)
    u = _user_profile(cb)
    section = cb.data.split(":")[-1]
    text = render_week_section(u, section, datetime.now(timezone.utc))
    await _edit(cb, text, lang)
    try: await cb.answer()
    except Exception: pass

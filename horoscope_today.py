# -*- coding: utf-8 -*-
from aiogram import Router, F, types
from aiogram.filters import Command
from datetime import datetime, timezone

from app.features.horoscope_today import render_today_horoscope, UserOnboarding
from app.services.onboarding import get_user_profile
from app.store import uget  # <-- берём онбординг из памяти

router = Router()

def _pick(u: dict, prof: dict, key: str, default=None):
    v = u.get(key)
    if v is None or v == "" or v == []:
        v = prof.get(key, default)
    return v

async def _build_user(user_id: int, first_name: str | None) -> UserOnboarding:
    u = uget(user_id) or {}
    prof = await get_user_profile(user_id)
    name = _pick(u, prof, "birth_name") or _pick(u, prof, "name") or (first_name or "Гость")
    return UserOnboarding(
        user_id=user_id,
        name=name,
        language=_pick(u, prof, "language", "ru"),
        timezone=_pick(u, prof, "timezone", "Europe/Madrid"),
        zodiac_sign=_pick(u, prof, "zodiac_sign"),
        birth_date=_pick(u, prof, "birth_date"),
        birth_time=_pick(u, prof, "birth_time"),
        birth_place=_pick(u, prof, "birth_city") or _pick(u, prof, "birth_place"),
    )

@router.message(Command("today"))
@router.message(F.text == "🔮 Гороскоп на сегодня")
@router.message(F.text == "Гороскоп на сегодня")
@router.message(F.text.func(lambda t: t and "гороскоп" in t.lower() and "сегодня" in t.lower()))
async def on_today_message(msg: types.Message):
    user = await _build_user(msg.from_user.id, msg.from_user.first_name)
    text, kb = render_today_horoscope(user=user, now_utc=datetime.now(timezone.utc))
    await msg.answer(text, reply_markup=kb, parse_mode="Markdown")

@router.callback_query(F.data == "horoscope:today")
@router.callback_query(F.data == "today")
@router.callback_query(F.data.func(lambda d: d and "horoscope" in d and "today" in d))
async def on_today_callback(cq: types.CallbackQuery):
    user = await _build_user(cq.from_user.id, cq.from_user.first_name)
    text, kb = render_today_horoscope(user=user, now_utc=datetime.now(timezone.utc))
    await cq.message.answer(text, reply_markup=kb, parse_mode="Markdown")
    await cq.answer()

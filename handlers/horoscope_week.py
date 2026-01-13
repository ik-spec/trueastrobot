# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import datetime
from aiogram.types import CallbackQuery

# Ре-экспорт нового функционала из features-модуля
from app.features.week import (  # type: ignore
    render_week_horoscope as _render_week_horoscope,
    router as week_router,
    UserOnboarding,
)

def render_week_horoscope(user: UserOnboarding, now_utc: datetime):
    return _render_week_horoscope(user, now_utc)

async def _build_user(*args, **kwargs) -> UserOnboarding:
    """
    Совместим два вызова:
      1) _build_user(cb: CallbackQuery)
      2) _build_user(user_id: int, name: str)  # старый стиль из menu.py
    Доп. kwargs: lang='ru', timezone='UTC'
    """
    # Новый стиль: один аргумент — CallbackQuery
    if args and hasattr(args[0], "from_user"):
        cb: CallbackQuery = args[0]  # type: ignore
        lang = (getattr(cb.from_user, "language_code", "") or "ru").split("-")[0]
        name = cb.from_user.first_name or "Друг"
        user_id = cb.from_user.id
    else:
        # Старый стиль: (user_id, name)
        user_id = int(args[0]) if len(args) >= 1 else int(kwargs.get("user_id", 0))
        name = str(args[1]) if len(args) >= 2 else str(kwargs.get("name", "Друг"))
        lang = str(kwargs.get("lang", "ru"))

    tz_name = str(kwargs.get("timezone", "UTC"))
    return UserOnboarding(
        user_id=user_id,
        name=name,
        language=lang,
        timezone=tz_name,
        zodiac_sign="Aquarius",
    )

# Чтобы можно было include_router(week_router) из этого пути при желании
router = week_router

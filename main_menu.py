# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import datetime

from aiogram import Router, F, types

router = Router()

# ВАЖНО: Обработчики main:today, main:week, main:month удалены отсюда!
# Они теперь в app.features.day.handlers, app.features.week.handlers, app.features.month.handlers
# main:compat и main:premium теперь в app.menu

@router.callback_query(F.data.regexp(r"(?:^|:)settings(?:$|:)") | (F.data == "main:settings"))
async def cb_settings(cq: types.CallbackQuery):
    try:
        from app.handlers.settings import cmd_settings
        await cmd_settings(cq.message)
    except Exception:
        try:
            from app.handlers.settings import root_text, kb_settings_root, _L
            from app.store import store
            st = await store.get_or_create(cq.from_user.id)
            await cq.message.answer(root_text(st), reply_markup=kb_settings_root(_L(st), st))
        except Exception as e:
            await cq.message.answer(f"Settings error: {e}")
    await cq.answer()

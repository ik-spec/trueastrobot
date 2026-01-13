from aiogram import Router, F
from aiogram.types import CallbackQuery
from app.premium import show_premium_intro_for

router = Router()

# Частые точные варианты
@router.callback_query(F.data == "main:premium")
async def _premium_main(cq: CallbackQuery):
    await show_premium_intro_for(cq)

@router.callback_query(F.data == "premium")
async def _premium_plain(cq: CallbackQuery):
    await show_premium_intro_for(cq)

@router.callback_query(F.data == "menu:premium")
async def _premium_menu(cq: CallbackQuery):
    await show_premium_intro_for(cq)

@router.callback_query(F.data == "open_premium")
async def _premium_open(cq: CallbackQuery):
    await show_premium_intro_for(cq)

@router.callback_query(F.data == "show_premium")
async def _premium_show(cq: CallbackQuery):
    await show_premium_intro_for(cq)

# И подстраховка: любые callback'и, где встречается слово premium
@router.callback_query(F.data.regexp(r"premium"))
async def _premium_any(cq: CallbackQuery):
    await show_premium_intro_for(cq)

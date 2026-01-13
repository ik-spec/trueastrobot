
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message

router = Router(name="_debug")

@router.callback_query()
async def _any_cb(cb: CallbackQuery):
    try:
        print(f"[DEBUG] callback: data={getattr(cb,'data',None)!r}, from={cb.from_user.id}")
        # короткий ответ, чтобы Telegram убрал «часики»
        await cb.answer("✔")
    except Exception as e:
        print(f"[DEBUG] callback ERROR: {e!r}")

@router.message()
async def _any_msg(m: Message):
    try:
        print(f"[DEBUG] message: text={getattr(m,'text',None)!r}, from={m.from_user.id}")
    except Exception as e:
        print(f"[DEBUG] message ERROR: {e!r}")

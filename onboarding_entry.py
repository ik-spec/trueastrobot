from aiogram.types import Message
from app.handlers.onboarding import router  # re-export so main.py keeps working

# Backward-compat proxy to avoid circular recursion:
async def start(msg: Message):
    # lazy import breaks the circular chain at import time
    from app.handlers.onboarding import start as real_start
    return await real_start(msg)

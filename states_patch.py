from aiogram.fsm.state import State
try:
    # твои реальные состояния
    from app.states import S
except Exception:
    S = None

# набор часто встречающихся шагов онбординга — создадим, если вдруг их нет
NEEDED = [
    "ASK_BIRTH_NAME", "ASK_BIRTH_DATE", "ASK_BIRTH_TIME", "ASK_BIRTH_PLACE",
    "ASK_LANG", "ASK_GENDER", "ASK_TOPICS",
    "ASK_DELIVERY_TIME", "ASK_TIMEZONE", "ASK_CITY",
]
if S is not None:
    for name in NEEDED:
        if not hasattr(S, name):
            setattr(S, name, State())

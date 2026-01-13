import os, asyncio, logging
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

# Routers
from app.features.week.handlers import router as week_router
from app.features.day.handlers import router as day_router
from app.features.month.handlers import router as month_router
from app.menu import router as menu_router
from app.onboarding import router as onboarding_router
from app.handlers.main_menu import router as main_menu_router
# ВАЖНО: НЕ импортируем app.handlers.week - это старый файл!
# Используем только app.features.week.handlers выше
from app.handlers.compat import router as compat_router
from app.premium import router as premium_router, init_db as premium_init_db
from app.scheduler import init_scheduler, schedule_all_users

# Опциональные роутеры — не падаем, если их нет
try:
    from app.handlers.settings import router as settings_router
except Exception:
    settings_router = None

try:
    from app.handlers._debug_callbacks import router as debug_router
except Exception:
    debug_router = None

# Универсальный вход в премиум (любой callback со словом premium)
try:
    from app.premium_entry import router as premium_entry_router
except Exception:
    premium_entry_router = None


async def main():
    logging.basicConfig(level=logging.INFO)
    
    # Проверяем загрузку переменных окружения
    cryptopay_token = os.getenv("CRYPTOPAY_API_TOKEN", "")
    if cryptopay_token:
        logging.info(f"[ENV] CRYPTOPAY_API_TOKEN загружен (длина: {len(cryptopay_token)})")
    else:
        logging.warning("[ENV] CRYPTOPAY_API_TOKEN не найден!")
    
    bot = Bot(token=os.environ["BOT_TOKEN"], default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    
    # КРИТИЧЕСКИ ВАЖНО: Гороскопы ПЕРВЫМИ!
    dp.include_router(day_router)
    dp.include_router(week_router)
    dp.include_router(month_router)
    
    # ВАЖНО: Специфичные обработчики (compat, premium) ПЕРЕД общими меню!
    dp.include_router(compat_router)
    dp.include_router(premium_router)
    if premium_entry_router:
        dp.include_router(premium_entry_router)
    
    # Теперь онбординг и настройки
    dp.include_router(onboarding_router)
    if settings_router:
        dp.include_router(settings_router)
    if debug_router:
        dp.include_router(debug_router)
    
    # Основное меню - ПОСЛЕ специфичных обработчиков!
    dp.include_router(menu_router)
    dp.include_router(main_menu_router)

    logging.getLogger(__name__).info("Bot is starting polling...")
    await premium_init_db()
    
    # Инициализация планировщика уведомлений
    init_scheduler(bot)
    logging.info("[SCHEDULER] Планировщик инициализирован")
    
    # Планируем уведомления для всех пользователей
    await schedule_all_users()
    logging.info("[SCHEDULER] Уведомления запланированы для всех пользователей")
    
    # НОВЫЙ: Инициализация trial scheduler
    from app.trial_scheduler import init_trial_scheduler, schedule_trial_notifications
    init_trial_scheduler(bot)
    await schedule_trial_notifications()
    logging.info("[TRIAL_SCHEDULER] Trial уведомления запланированы")
    
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

"""
Планировщик уведомлений о скором окончании trial периода
(trial_scheduler.py - не конфликтует с существующим scheduler.py)
"""
import logging
import asyncio
from datetime import datetime, timezone, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from app.db import get_users_needing_trial_notification, mark_trial_notified

# Глобальный планировщик для trial
trial_scheduler = None
trial_bot_instance = None

# Тексты уведомлений о скором окончании trial
TRIAL_ENDING_TEXTS = {
    "ru": (
        "⏰ <b>Твой пробный период заканчивается завтра!</b>\n\n"
        "🌟 Сегодня последний день, когда ты можешь использовать гороскоп дня бесплатно.\n\n"
        "💫 <b>Что будет завтра?</b>\n"
        "После окончания пробного периода доступ к гороскопам будет доступен только по Premium подписке.\n\n"
        "👑 Оформи Premium прямо сейчас и получи:\n"
        "• 📅 Гороскоп дня\n"
        "• 📆 Прогноз на неделю\n"
        "• 🗓 Прогноз на месяц\n"
        "• 💞 Совместимость с партнёром\n\n"
        "✨ Не упусти момент!"
    ),
    "en": (
        "⏰ <b>Your trial period ends tomorrow!</b>\n\n"
        "🌟 Today is the last day you can use daily horoscope for free.\n\n"
        "💫 <b>What happens tomorrow?</b>\n"
        "After trial ends, horoscopes will only be available with Premium subscription.\n\n"
        "👑 Get Premium now and unlock:\n"
        "• 📅 Daily horoscope\n"
        "• 📆 Weekly forecast\n"
        "• 🗓 Monthly forecast\n"
        "• 💞 Partner compatibility\n\n"
        "✨ Don't miss out!"
    ),
    "es": (
        "⏰ <b>¡Tu período de prueba termina mañana!</b>\n\n"
        "🌟 Hoy es el último día que puedes usar el horóscopo diario gratis.\n\n"
        "💫 <b>¿Qué pasa mañana?</b>\n"
        "Después del período de prueba, los horóscopos solo estarán disponibles con suscripción Premium.\n\n"
        "👑 Obtén Premium ahora y desbloquea:\n"
        "• 📅 Horóscopo diario\n"
        "• 📆 Pronóstico semanal\n"
        "• 🗓 Pronóstico mensual\n"
        "• 💞 Compatibilidad de pareja\n\n"
        "✨ ¡No te lo pierdas!"
    ),
    "de": (
        "⏰ <b>Deine Testphase endet morgen!</b>\n\n"
        "🌟 Heute ist der letzte Tag, an dem du das Tageshoroskop kostenlos nutzen kannst.\n\n"
        "💫 <b>Was passiert morgen?</b>\n"
        "Nach der Testphase sind Horoskope nur mit Premium-Abo verfügbar.\n\n"
        "👑 Hol dir jetzt Premium und schalte frei:\n"
        "• 📅 Tageshoroskop\n"
        "• 📆 Wochenprognose\n"
        "• 🗓 Monatsprognose\n"
        "• 💞 Partner-Kompatibilität\n\n"
        "✨ Verpasse es nicht!"
    ),
    "pt": (
        "⏰ <b>Seu período de teste termina amanhã!</b>\n\n"
        "🌟 Hoje é o último dia que você pode usar o horóscopo diário gratuitamente.\n\n"
        "💫 <b>O que acontece amanhã?</b>\n"
        "Após o período de teste, os horóscopos só estarão disponíveis com assinatura Premium.\n\n"
        "👑 Obtenha Premium agora e desbloqueie:\n"
        "• 📅 Horóscopo diário\n"
        "• 📆 Previsão semanal\n"
        "• 🗓 Previsão mensal\n"
        "• 💞 Compatibilidade com parceiro\n\n"
        "✨ Não perca!"
    ),
    "id": (
        "⏰ <b>Masa uji coba Anda berakhir besok!</b>\n\n"
        "🌟 Hari ini adalah hari terakhir Anda dapat menggunakan horoskop harian secara gratis.\n\n"
        "💫 <b>Apa yang terjadi besok?</b>\n"
        "Setelah uji coba berakhir, horoskop hanya tersedia dengan langganan Premium.\n\n"
        "👑 Dapatkan Premium sekarang dan buka:\n"
        "• 📅 Horoskop harian\n"
        "• 📆 Ramalan mingguan\n"
        "• 🗓 Ramalan bulanan\n"
        "• 💞 Kecocokan pasangan\n\n"
        "✨ Jangan lewatkan!"
    ),
}

BUTTON_TEXTS = {
    "ru": {
        "get_premium": "👑 Оформить Premium",
        "later": "Позже",
    },
    "en": {
        "get_premium": "👑 Get Premium",
        "later": "Later",
    },
    "es": {
        "get_premium": "👑 Obtener Premium",
        "later": "Más tarde",
    },
    "de": {
        "get_premium": "👑 Premium holen",
        "later": "Später",
    },
    "pt": {
        "get_premium": "👑 Assinar Premium",
        "later": "Depois",
    },
    "id": {
        "get_premium": "👑 Dapatkan Premium",
        "later": "Nanti",
    },
}


def get_trial_ending_keyboard(lang: str) -> InlineKeyboardMarkup:
    """Создает клавиатуру для уведомления о скором окончании trial"""
    lang = lang if lang in BUTTON_TEXTS else "en"
    texts = BUTTON_TEXTS[lang]
    
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=texts["get_premium"], callback_data="premium_methods")],
        [InlineKeyboardButton(text=texts["later"], callback_data="main:menu")],
    ])


async def check_and_notify_trial_ending():
    """
    Проверяет пользователей и отправляет уведомления тем,
    у кого trial заканчивается через ~24 часа
    """
    if not trial_bot_instance:
        logging.error("[TRIAL_SCHEDULER] Bot instance not set!")
        return
    
    try:
        users = await get_users_needing_trial_notification()
        logging.info(f"[TRIAL_SCHEDULER] Found {len(users)} users needing trial notification")
        
        for user in users:
            try:
                user_id = user["tg_user_id"]
                lang = user.get("language", "en") or "en"
                
                # Нормализуем язык
                lang = lang.lower().split("-")[0]
                if lang not in TRIAL_ENDING_TEXTS:
                    lang = "en"
                
                text = TRIAL_ENDING_TEXTS[lang]
                keyboard = get_trial_ending_keyboard(lang)
                
                # Отправляем уведомление
                await trial_bot_instance.send_message(
                    chat_id=user_id,
                    text=text,
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
                
                # Отмечаем, что уведомление отправлено
                await mark_trial_notified(user_id)
                
                logging.info(f"[TRIAL_SCHEDULER] Trial notification sent to user {user_id}")
                
                # Небольшая задержка между отправками
                await asyncio.sleep(0.5)
                
            except Exception as e:
                logging.error(f"[TRIAL_SCHEDULER] Error sending trial notification to user {user.get('tg_user_id')}: {e}")
                continue
        
    except Exception as e:
        logging.error(f"[TRIAL_SCHEDULER] Error in check_and_notify_trial_ending: {e}", exc_info=True)


def init_trial_scheduler(bot: Bot):
    """
    Инициализирует планировщик уведомлений о trial.
    Должен быть вызван при запуске бота.
    
    Args:
        bot: экземпляр Bot для отправки уведомлений
    """
    global trial_scheduler, trial_bot_instance
    
    trial_bot_instance = bot
    trial_scheduler = AsyncIOScheduler(timezone="UTC")
    
    # Проверяем каждые 6 часов
    trial_scheduler.add_job(
        check_and_notify_trial_ending,
        trigger=IntervalTrigger(hours=6),
        id="trial_ending_notifications",
        name="Check and send trial ending notifications",
        replace_existing=True,
    )
    
    trial_scheduler.start()
    logging.info("[TRIAL_SCHEDULER] Trial notification scheduler initialized")


async def schedule_trial_notifications():
    """
    Запускает первую проверку сразу после старта бота
    (с небольшой задержкой чтобы бот успел инициализироваться)
    """
    await asyncio.sleep(10)  # Ждем 10 секунд после старта
    await check_and_notify_trial_ending()


def stop_trial_scheduler():
    """Останавливает планировщик trial (для корректного завершения бота)"""
    global trial_scheduler
    if trial_scheduler:
        trial_scheduler.shutdown()
        logging.info("[TRIAL_SCHEDULER] Trial scheduler stopped")

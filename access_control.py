"""
Модуль контроля доступа к функциям бота на основе trial и premium статуса
"""
import logging
from functools import wraps
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton
from app.db import check_access

# Тексты для блокировки функций (локализованные)
PREMIUM_REQUIRED_TEXTS = {
    "ru": {
        "week": "📅 <b>Гороскоп недели</b> — только для Premium-подписчиков\n\n"
                "✨ Получи доступ к прогнозам на неделю, месяц и совместимости",
        "month": "📆 <b>Гороскоп месяца</b> — только для Premium-подписчиков\n\n"
                 "✨ Получи доступ к прогнозам на неделю, месяц и совместимости",
        "compat": "💞 <b>Совместимость</b> — только для Premium-подписчиков\n\n"
                  "✨ Получи доступ к прогнозам на неделю, месяц и совместимости",
        "today_expired": "🗓 <b>Твой пробный период закончился</b>\n\n"
                        "Для продолжения использования гороскопа оформи Premium подписку",
    },
    "en": {
        "week": "📅 <b>Weekly Horoscope</b> — Premium subscribers only\n\n"
                "✨ Get access to weekly, monthly forecasts and compatibility",
        "month": "📆 <b>Monthly Horoscope</b> — Premium subscribers only\n\n"
                 "✨ Get access to weekly, monthly forecasts and compatibility",
        "compat": "💞 <b>Compatibility</b> — Premium subscribers only\n\n"
                  "✨ Get access to weekly, monthly forecasts and compatibility",
        "today_expired": "🗓 <b>Your trial period has ended</b>\n\n"
                        "Subscribe to Premium to continue using the horoscope",
    },
    "es": {
        "week": "📅 <b>Horóscopo Semanal</b> — Solo para suscriptores Premium\n\n"
                "✨ Obtén acceso a pronósticos semanales, mensuales y compatibilidad",
        "month": "📆 <b>Horóscopo Mensual</b> — Solo para suscriptores Premium\n\n"
                 "✨ Obtén acceso a pronósticos semanales, mensuales y compatibilidad",
        "compat": "💞 <b>Compatibilidad</b> — Solo para suscriptores Premium\n\n"
                  "✨ Obtén acceso a pronósticos semanales, mensuales y compatibilidad",
        "today_expired": "🗓 <b>Tu período de prueba ha terminado</b>\n\n"
                        "Suscríbete a Premium para continuar usando el horóscopo",
    },
    "de": {
        "week": "📅 <b>Wochenhoroskop</b> — Nur für Premium-Abonnenten\n\n"
                "✨ Erhalte Zugang zu Wochen-, Monatsprognosen und Kompatibilität",
        "month": "📆 <b>Monatshoroskop</b> — Nur für Premium-Abonnenten\n\n"
                 "✨ Erhalte Zugang zu Wochen-, Monatsprognosen und Kompatibilität",
        "compat": "💞 <b>Kompatibilität</b> — Nur für Premium-Abonnenten\n\n"
                  "✨ Erhalte Zugang zu Wochen-, Monatsprognosen und Kompatibilität",
        "today_expired": "🗓 <b>Deine Testphase ist abgelaufen</b>\n\n"
                        "Abonniere Premium, um das Horoskop weiter zu nutzen",
    },
    "pt": {
        "week": "📅 <b>Horóscopo Semanal</b> — Apenas para assinantes Premium\n\n"
                "✨ Obtenha acesso a previsões semanais, mensais e compatibilidade",
        "month": "📆 <b>Horóscopo Mensal</b> — Apenas para assinantes Premium\n\n"
                 "✨ Obtenha acesso a previsões semanais, mensais e compatibilidade",
        "compat": "💞 <b>Compatibilidade</b> — Apenas para assinantes Premium\n\n"
                  "✨ Obtenha acesso a previsões semanais, mensais e compatibilidade",
        "today_expired": "🗓 <b>Seu período de teste terminou</b>\n\n"
                        "Assine o Premium para continuar usando o horóscopo",
    },
    "id": {
        "week": "📅 <b>Horoskop Mingguan</b> — Hanya untuk pelanggan Premium\n\n"
                "✨ Dapatkan akses ke ramalan mingguan, bulanan dan kecocokan",
        "month": "📆 <b>Horoskop Bulanan</b> — Hanya untuk pelanggan Premium\n\n"
                 "✨ Dapatkan akses ke ramalan mingguan, bulanan dan kecocokan",
        "compat": "💞 <b>Kecocokan</b> — Hanya untuk pelanggan Premium\n\n"
                  "✨ Dapatkan akses ke ramalan mingguan, bulanan dan kecocokan",
        "today_expired": "🗓 <b>Masa uji coba Anda telah berakhir</b>\n\n"
                        "Berlangganan Premium untuk terus menggunakan horoskop",
    },
}

BUTTON_TEXTS = {
    "ru": {
        "get_premium": "👑 Оформить Premium",
        "back": "⬅️ Назад",
    },
    "en": {
        "get_premium": "👑 Get Premium",
        "back": "⬅️ Back",
    },
    "es": {
        "get_premium": "👑 Obtener Premium",
        "back": "⬅️ Atrás",
    },
    "de": {
        "get_premium": "👑 Premium holen",
        "back": "⬅️ Zurück",
    },
    "pt": {
        "get_premium": "👑 Assinar Premium",
        "back": "⬅️ Voltar",
    },
    "id": {
        "get_premium": "👑 Dapatkan Premium",
        "back": "⬅️ Kembali",
    },
}


def get_premium_keyboard(lang: str) -> InlineKeyboardMarkup:
    """Создает клавиатуру с кнопками Premium и Назад"""
    lang = lang if lang in BUTTON_TEXTS else "en"
    texts = BUTTON_TEXTS[lang]
    
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=texts["get_premium"], callback_data="premium_methods")],
        [InlineKeyboardButton(text=texts["back"], callback_data="main:menu")],
    ])


async def get_user_language_safe(user_id: int) -> str:
    """Безопасно получает язык пользователя"""
    try:
        from app.lang_utils import get_user_language
        return await get_user_language(user_id)
    except Exception:
        return "en"


def require_access(feature: str):
    """
    Декоратор для проверки доступа к функциям.
    
    Args:
        feature: тип функции ("today", "week", "month", "compat")
    
    Usage:
        @require_access("week")
        async def show_week_horoscope(callback: CallbackQuery):
            ...
    """
    def decorator(handler):
        @wraps(handler)
        async def wrapper(event, *args, **kwargs):
            # Определяем user_id в зависимости от типа события
            if isinstance(event, CallbackQuery):
                user_id = event.from_user.id
                message = event.message
            elif isinstance(event, Message):
                user_id = event.from_user.id
                message = event
            else:
                # Неизвестный тип события, пропускаем проверку
                return await handler(event, *args, **kwargs)
            
            # Проверяем доступ
            access = await check_access(user_id)
            lang = await get_user_language_safe(user_id)
            
            # Проверяем доступ к запрашиваемой функции
            feature_access_key = f"can_use_{feature}"
            has_access = access.get(feature_access_key, False)
            
            if not has_access:
                # Доступа нет - показываем сообщение о необходимости Premium
                texts = PREMIUM_REQUIRED_TEXTS.get(lang, PREMIUM_REQUIRED_TEXTS["en"])
                
                # Выбираем правильный текст в зависимости от функции
                if feature == "today" and not access.get("has_trial"):
                    text = texts.get("today_expired", texts["week"])
                else:
                    text = texts.get(feature, texts["week"])
                
                keyboard = get_premium_keyboard(lang)
                
                # Отправляем сообщение
                try:
                    if isinstance(event, CallbackQuery):
                        await event.answer()
                        await message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
                    else:
                        await message.answer(text, reply_markup=keyboard, parse_mode="HTML")
                except Exception as e:
                    logging.error(f"[ACCESS] Error showing premium message: {e}")
                
                return None  # Прерываем выполнение оригинального handler'а
            
            # Доступ есть - выполняем оригинальный handler
            return await handler(event, *args, **kwargs)
        
        return wrapper
    return decorator


async def show_premium_required(
    callback_or_message,
    feature: str,
    lang: str = "en"
):
    """
    Вспомогательная функция для показа сообщения о необходимости Premium.
    Можно вызывать вручную в любом месте кода.
    
    Args:
        callback_or_message: CallbackQuery или Message
        feature: тип функции ("week", "month", "compat", "today_expired")
        lang: язык пользователя
    """
    texts = PREMIUM_REQUIRED_TEXTS.get(lang, PREMIUM_REQUIRED_TEXTS["en"])
    text = texts.get(feature, texts["week"])
    keyboard = get_premium_keyboard(lang)
    
    try:
        if isinstance(callback_or_message, CallbackQuery):
            await callback_or_message.answer()
            await callback_or_message.message.edit_text(
                text, 
                reply_markup=keyboard, 
                parse_mode="HTML"
            )
        else:
            await callback_or_message.answer(
                text, 
                reply_markup=keyboard, 
                parse_mode="HTML"
            )
    except Exception as e:
        logging.error(f"[ACCESS] Error showing premium message: {e}")

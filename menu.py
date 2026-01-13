from aiogram import Router, F, types
import logging

from app.lang_utils import get_user_language

router = Router(name="menu")
from app.i18n import get_user_lang

# Тексты главного меню на всех языках - ПРАВИЛЬНЫЕ ТЕКСТЫ!
MENU_TEXTS = {
    "ru": "🔮 Ты в главном астрологическое меню!\n\n🪐 Пожалуйста, выбери интересующий раздел.\n\n💫💫💫",
    "en": "🔮 You're in the main astrology menu!\n\n🪐 Please choose the section of interest.\n\n💫💫💫",
    "es": "🔮 ¡Estás en el menú principal de astrología!\n\n🪐 Por favor, elige la sección de interés.\n\n💫💫💫",
    "id": "🔮 Kamu di menu astrologi utama!\n\n🪐 Silakan pilih bagian yang diminati.\n\n💫💫💫",
    "de": "🔮 Du bist im Hauptmenü der Astrologie!\n\n🪐 Bitte wähle den Bereich von Interesse.\n\n💫💫💫",
    "pt": "🔮 Você está no menu principal de astrologia!\n\n🪐 Por favor, escolha a seção de interesse.\n\n💫💫💫",
}

from app.i18n import get_user_lang
@router.callback_query(F.data == "main:menu")
async def show_main_menu(cq: types.CallbackQuery):
    """Показывает основное меню с правильным текстом"""
    logging.info(f"[MENU] show_main_menu called, callback_data: {cq.data}")
    
    # Получаем язык пользователя из БД используя единую функцию
    lang = await get_user_language(cq.from_user.id)
    
    # Используем правильную функцию из keyboards.py которая учитывает язык
    from app.keyboards import kb_main_menu
    
    # ИСПОЛЬЗУЕМ ПРАВИЛЬНЫЙ ТЕКСТ ИЗ MENU_TEXTS
    text = MENU_TEXTS.get(lang, MENU_TEXTS["en"])
    kb = kb_main_menu(lang)
    
    logging.info(f"[MENU] Sending menu with lang={lang}, text starts with: {text[:50]}")
    
    try:
        await cq.message.edit_text(text, reply_markup=kb)
        logging.info(f"[MENU] Message edited successfully")
    except Exception as e:
        logging.info(f"[MENU] Could not edit message, sending new one. Error: {e}")
        # Если не получилось отредактировать, отправим новое сообщение
        await cq.message.answer(text, reply_markup=kb)
    await cq.answer()

# ВНИМАНИЕ:
# Все callback'и из главного меню обрабатываются в соответствующих роутерах:
# "main:today" → app.features.day.handlers
# "main:week" → app.features.week.handlers
# "main:month" → app.features.month.handlers
# "main:compat" → app.handlers.compat
# "main:settings" → app.handlers.settings
# "main:premium" → app.premium

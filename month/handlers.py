# -*- coding: utf-8 -*-
from __future__ import annotations

import logging
import sys
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict

from aiogram import F, Router
from app.i18n import get_user_lang
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.exceptions import TelegramBadRequest

# НОВЫЙ ИМПОРТ: декоратор проверки доступа для freemium системы
from app.access_control import require_access

# Добавляем корень проекта в путь поиска модулей (если файлы не в app.features)
# Для app/features/month/handlers.py нужно подняться на 4 уровня вверх
try:
    # Проверяем, можем ли импортировать из app.features
    from app.features import horoscope_month
except ImportError:
    # Если нет, добавляем корень проекта в путь
    current_file = Path(__file__).resolve()
    project_root = current_file.parent.parent.parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

# ----------------- I18N -----------------
UI = {
    "ru": {
        "OVERVIEW": "🔮 Гороскоп на месяц",
        "TONE": "🜁 Тон месяца",
        "RHYTHM": "🌙 Ритм",
        "FACTS": "🛰 Факты",
        "MAP": "📅 Карта",
        "CAREER": "💼 Карьера",
        "LOVE": "❤️ Любовь",
        "HEALTH": "🌿 Здоровье",
        "PROJECTS": "📚 Проекты",
        "BACK": "⬅️ Назад",
    },
    "en": {
        "OVERVIEW": "🔮 Month Horoscope",
        "TONE": "🜁 Tone",
        "RHYTHM": "🌙 Rhythm",
        "FACTS": "🛰 Facts",
        "MAP": "📅 Map",
        "CAREER": "💼 Career",
        "LOVE": "❤️ Love",
        "HEALTH": "🌿 Health",
        "PROJECTS": "📚 Projects",
        "BACK": "⬅️ Back",
    },
    "es": {
        "OVERVIEW": "🔮 Horóscopo mensual",
        "TONE": "🜁 Tono",
        "RHYTHM": "🌙 Ritmo",
        "FACTS": "🛰 Hechos",
        "MAP": "📅 Mapa",
        "CAREER": "💼 Carrera",
        "LOVE": "❤️ Amor",
        "HEALTH": "🌿 Salud",
        "PROJECTS": "📚 Proyectos",
        "BACK": "⬅️ Volver",
    },
    "de": {
        "OVERVIEW": "🔮 Monatshoroskop",
        "TONE": "🜁 Ton",
        "RHYTHM": "🌙 Rhythmus",
        "FACTS": "🛰 Fakten",
        "MAP": "📅 Karte",
        "CAREER": "💼 Karriere",
        "LOVE": "❤️ Liebe",
        "HEALTH": "🌿 Gesundheit",
        "PROJECTS": "📚 Projekte",
        "BACK": "⬅️ Zurück",
    },
    "pt": {
        "OVERVIEW": "🔮 Horóscopo mensal",
        "TONE": "🜁 Tom",
        "RHYTHM": "🌙 Ritmo",
        "FACTS": "🛰 Fatos",
        "MAP": "📅 Mapa",
        "CAREER": "💼 Carreira",
        "LOVE": "❤️ Amor",
        "HEALTH": "🌿 Saúde",
        "PROJECTS": "📚 Projetos",
        "BACK": "⬅️ Voltar",
    },
    "id": {
        "OVERVIEW": "🔮 Horoskop bulan",
        "TONE": "🜁 Nada",
        "RHYTHM": "🌙 Ritme",
        "FACTS": "🛰 Fakta",
        "MAP": "📅 Peta",
        "CAREER": "💼 Karir",
        "LOVE": "❤️ Cinta",
        "HEALTH": "🌿 Kesehatan",
        "PROJECTS": "📚 Proyek",
        "BACK": "⬅️ Kembali",
    }
}

def _safe_lang(code: str) -> str:
    code = (code or "en").split("-")[0].lower()
    return code if code in UI else "en"


# ----------------- КЛАВИАТУРА -----------------
def _make_kb(lang: str) -> InlineKeyboardMarkup:
    """Создаёт клавиатуру с разделами"""
    L = UI[lang]
    
    # Кнопка обзора
    r_overview = [InlineKeyboardButton(text=L["OVERVIEW"], callback_data="month:overview")]
    
    # Разделы
    r_sections1 = [
        InlineKeyboardButton(text=L["TONE"], callback_data="month:tone"),
        InlineKeyboardButton(text=L["RHYTHM"], callback_data="month:rhythm"),
    ]
    r_sections2 = [
        InlineKeyboardButton(text=L["FACTS"], callback_data="month:facts"),
        InlineKeyboardButton(text=L["MAP"], callback_data="month:map"),
    ]
    r_sections3 = [
        InlineKeyboardButton(text=L["CAREER"], callback_data="month:career"),
        InlineKeyboardButton(text=L["LOVE"], callback_data="month:love"),
    ]
    r_sections4 = [
        InlineKeyboardButton(text=L["HEALTH"], callback_data="month:health"),
        InlineKeyboardButton(text=L["PROJECTS"], callback_data="month:projects"),
    ]
    
    # Назад в меню
    r_back = [InlineKeyboardButton(text=L["BACK"], callback_data="main:menu")]
    
    return InlineKeyboardMarkup(
        inline_keyboard=[r_overview, r_sections1, r_sections2, r_sections3, r_sections4, r_back]
    )


# ----------------- РЕНДЕРИНГ -----------------
async def _build_user(user_id: int, name: str):
    """Загрузка профиля пользователя из БД"""
    try:
        from app.features.horoscope_today import UserOnboarding, _build_user as orig_build
        return await orig_build(user_id, name)
    except Exception:
        try:
            from app.features.horoscope_month import UserOnboarding
        except ImportError:
            from horoscope_month import UserOnboarding
        return UserOnboarding(
            user_id=user_id,
            name=name,
            language="en",
            timezone="Europe/Moscow",
            zodiac_sign="Aquarius",
        )


async def _render_section(user, section: str) -> tuple[str, InlineKeyboardMarkup]:
    """Рендерит выбранный раздел гороскопа"""
    try:
        from app.features.horoscope_month import render_month_horoscope
    except ImportError:
        from horoscope_month import render_month_horoscope
    
    text, _ = render_month_horoscope(user=user, now_utc=datetime.now(timezone.utc), section=section)
    
    # Если текст None или пустой, показываем сообщение об ошибке
    if not text:
        lang = _safe_lang(user.language)
        error_messages = {
            "ru": "❌ Раздел временно недоступен",
            "en": "❌ Section temporarily unavailable",
            "es": "❌ Sección temporalmente no disponible",
            "de": "❌ Bereich vorübergehend nicht verfügbar",
            "pt": "❌ Seção temporariamente indisponível",
            "id": "❌ Bagian sementara tidak tersedia"
        }
        text = error_messages.get(lang, error_messages["en"])
    
    lang = _safe_lang(user.language)
    kb = _make_kb(lang)
    
    return text, kb


# ----------------- ROUTER -----------------
router = Router(name="month")

@router.callback_query(F.data == "main:month")
@require_access("month")  # ← ДЕКОРАТОР: только Premium доступ
async def open_month(cb: CallbackQuery):
    """Открывает гороскоп месяца (обзор)"""
    try:
        logging.info(f"[MONTH] open_month called for user {cb.from_user.id}")
        user = cb.from_user
        
        logging.info(f"[MONTH] Building user profile...")
        u = await _build_user(user.id, user.first_name)
        logging.info(f"[MONTH] User profile built: name={u.name}, lang={u.language}, sign={u.zodiac_sign}")
        
        logging.info(f"[MONTH] Rendering section: overview")
        text, kb = await _render_section(u, "overview")
        logging.info(f"[MONTH] Section rendered, text length: {len(text)}")
        
        logging.info(f"[MONTH] Editing message...")
        await safe_edit_text(cb, text, reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=True)
        logging.info(f"[MONTH] Message edited successfully")
        
        await cb.answer()
    except Exception as e:
        logging.error(f"[MONTH] Error in open_month: {e}", exc_info=True)
        import traceback
        logging.error(f"[MONTH] Traceback: {traceback.format_exc()}")
        try:
            await cb.answer(f"❌ Ошибка: {str(e)[:100]}", show_alert=True)
        except:
            pass


@router.callback_query(F.data == "month:overview")
async def show_overview(cb: CallbackQuery):
    """Показывает обзорный гороскоп"""
    user = cb.from_user
    u = await _build_user(user.id, user.first_name)
    text, kb = await _render_section(u, "overview")
    await safe_edit_text(cb, text, reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=True)
    await cb.answer()


@router.callback_query(F.data == "month:tone")
async def show_tone(cb: CallbackQuery):
    """Показывает раздел 'Тон месяца'"""
    user = cb.from_user
    u = await _build_user(user.id, user.first_name)
    text, kb = await _render_section(u, "tone")
    await safe_edit_text(cb, text, reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=True)
    await cb.answer()


@router.callback_query(F.data == "month:rhythm")
async def show_rhythm(cb: CallbackQuery):
    """Показывает раздел 'Ритм'"""
    user = cb.from_user
    u = await _build_user(user.id, user.first_name)
    text, kb = await _render_section(u, "rhythm")
    await safe_edit_text(cb, text, reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=True)
    await cb.answer()


@router.callback_query(F.data == "month:facts")
async def show_facts(cb: CallbackQuery):
    """Показывает раздел 'Факты'"""
    user = cb.from_user
    u = await _build_user(user.id, user.first_name)
    text, kb = await _render_section(u, "facts")
    await safe_edit_text(cb, text, reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=True)
    await cb.answer()


@router.callback_query(F.data == "month:map")
async def show_map(cb: CallbackQuery):
    """Показывает раздел 'Карта'"""
    user = cb.from_user
    u = await _build_user(user.id, user.first_name)
    text, kb = await _render_section(u, "map")
    await safe_edit_text(cb, text, reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=True)
    await cb.answer()


@router.callback_query(F.data == "month:career")
async def show_career(cb: CallbackQuery):
    """Показывает раздел 'Карьера'"""
    user = cb.from_user
    u = await _build_user(user.id, user.first_name)
    text, kb = await _render_section(u, "career")
    await safe_edit_text(cb, text, reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=True)
    await cb.answer()


@router.callback_query(F.data == "month:love")
async def show_love(cb: CallbackQuery):
    """Показывает раздел 'Любовь'"""
    user = cb.from_user
    u = await _build_user(user.id, user.first_name)
    text, kb = await _render_section(u, "love")
    await safe_edit_text(cb, text, reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=True)
    await cb.answer()


@router.callback_query(F.data == "month:health")
async def show_health(cb: CallbackQuery):
    """Показывает раздел 'Здоровье'"""
    user = cb.from_user
    u = await _build_user(user.id, user.first_name)
    text, kb = await _render_section(u, "health")
    await safe_edit_text(cb, text, reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=True)
    await cb.answer()


@router.callback_query(F.data == "month:projects")
async def show_projects(cb: CallbackQuery):
    """Показывает раздел 'Проекты'"""
    user = cb.from_user
    u = await _build_user(user.id, user.first_name)
    text, kb = await _render_section(u, "projects")
    await safe_edit_text(cb, text, reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=True)
    await cb.answer()


# --- safe edit ---
async def safe_edit_text(cb, *args, **kwargs):
    """Безопасное редактирование сообщения"""
    try:
        await cb.message.edit_text(*args, **kwargs)
        return True
    except TelegramBadRequest as e:
        if "message is not modified" in str(e).lower():
            try:
                await cb.answer()
            except Exception:
                pass
            return False
        raise


# ================ ОБРАБОТЧИК ГЛАВНОГО МЕНЮ ================
MAIN_MENU_TEXTS = {
    "ru": "🔮 Ты в главном астрологическом меню!\n\n🪐 Пожалуйста, выбери интересующий раздел.\n\n💫💫💫",
    "en": "🔮 You're in the main astrology menu!\n\n🪐 Please choose the section of interest.\n\n💫💫💫",
    "es": "🔮 ¡Estás en el menú principal de astrología!\n\n🪐 Por favor, elige la sección de interés.\n\n💫💫💫",
    "de": "🔮 Du bist im Hauptmenü der Astrologie!\n\n🪐 Bitte wähle den Bereich von Interesse.\n\n💫💫💫",
    "pt": "🔮 Estás no menu principal de astrologia!\n\n🪐 Por favor, escolhe a seção de interesse.\n\n💫💫💫",
    "id": "🔮 Kamu di menu astrologi utama!\n\n🪐 Silakan pilih bagian yang diminati.\n\n💫💫💫",
}

@router.callback_query(F.data == "main:menu")
async def show_main_menu(cb: CallbackQuery):
    """Возврат в главное меню"""
    try:
        u = await _build_user(cb.from_user.id, cb.from_user.first_name)
        lang = _safe_lang(u.language)
    except Exception:
        lang = await get_user_lang(cb.from_user.id, getattr(cb.from_user, 'language_code', None))
    
    if lang not in MAIN_MENU_TEXTS:
        lang = "en"
    
    text = MAIN_MENU_TEXTS[lang]
    
    try:
        from app.keyboards import kb_main_menu
        kb = kb_main_menu(lang)
    except Exception:
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        b = InlineKeyboardBuilder()
        b.row(InlineKeyboardButton(text="🗓 Сегодня", callback_data="main:today"),
              InlineKeyboardButton(text="📅 Неделя", callback_data="main:week"))
        b.row(InlineKeyboardButton(text="📆 Месяц", callback_data="main:month"),
              InlineKeyboardButton(text="💞 Совместимость", callback_data="main:compat"))
        kb = b.as_markup()
    
    try:
        await cb.message.edit_text(text, reply_markup=kb)
    except Exception:
        await cb.message.answer(text, reply_markup=kb)
    await cb.answer()

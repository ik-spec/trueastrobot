import os
import logging
import aiohttp
from datetime import datetime, timezone, timedelta
import aiosqlite
import re
from typing import Optional
from aiogram import F, Router
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    LabeledPrice,
    Message
)
from aiogram.filters import Command

router = Router(name="premium")

# ===== НАСТРОЙКИ =====
CRYPTOPAY_API_TOKEN = os.getenv("CRYPTOPAY_API_TOKEN", "").strip()
CRYPTOPAY_API_BASE = os.getenv("CRYPTOPAY_API_BASE", "https://pay.crypt.bot/api").rstrip("/")
DB_PATH = os.getenv("DB_PATH", "bot.sqlite3")

PREMIUM_PRICE_USD_MONTH = float(os.getenv("PREMIUM_PRICE_USD_MONTH", "4.99"))
PREMIUM_PRICE_USD_YEAR = float(os.getenv("PREMIUM_PRICE_USD_YEAR", "39.99"))
PREMIUM_DURATION_DAYS_MONTH = int(os.getenv("PREMIUM_DURATION_DAYS_MONTH", "30"))
PREMIUM_DURATION_DAYS_YEAR = int(os.getenv("PREMIUM_DURATION_DAYS_YEAR", "365"))

STARS_PRICE_AMOUNT_MONTH = int(os.getenv("STARS_PRICE_AMOUNT_MONTH", "100"))
STARS_PRICE_AMOUNT_YEAR = int(os.getenv("STARS_PRICE_AMOUNT_YEAR", "800"))
CRYPTOPAY_ACCEPTED_ASSETS = os.getenv("CRYPTOPAY_ACCEPTED_ASSETS", "USDT,TON")

# ===== БАЗА ДАННЫХ =====
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS subscriptions (
    user_id        INTEGER PRIMARY KEY,
    is_premium     INTEGER NOT NULL DEFAULT 0,
    premium_until  TEXT,
    updated_at     TEXT NOT NULL
);
"""

async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(CREATE_TABLE_SQL)
        await db.commit()

async def set_premium(user_id: int, days: int) -> datetime:
    until = datetime.now(timezone.utc) + timedelta(days=days)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO subscriptions (user_id, is_premium, premium_until, updated_at)
            VALUES (?, 1, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                is_premium=1,
                premium_until=excluded.premium_until,
                updated_at=excluded.updated_at
            """,
            (user_id, until.isoformat(), datetime.now(timezone.utc).isoformat()),
        )
        await db.commit()
    return until

async def get_sub(user_id: int) -> Optional[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM subscriptions WHERE user_id = ?", (user_id,))
        row = await cur.fetchone()
    return dict(row) if row else None

# ===== ЛОКАЛИЗАЦИЯ =====
async def get_user_language(user_id: int, fallback_code: str = "en") -> str:
    """Получаем язык пользователя из БД"""
    try:
        from app.lang_utils import get_user_language as _get_user_language
        return await _get_user_language(user_id)
    except Exception:
        pass
    
    # Фолбек на язык из Telegram
    code = (fallback_code or "").lower()
    if code.startswith("ru"): return "ru"
    if code.startswith("es"): return "es"
    if code.startswith("de"): return "de"
    if code.startswith("pt"): return "pt"
    if code.startswith("id"): return "id"
    return "en"

def t(key: str, lang: str = "en", **kwargs) -> str:
    """Функция локализации с фолбеком"""
    try:
        from app.i18n import t as _t
        result = _t(key, lang=lang, **kwargs)
        if result and result != key:
            return result
    except Exception:
        pass
    return key

# ===== КЛАВИАТУРЫ =====
def kb_premium_intro(lang: str) -> InlineKeyboardMarkup:
    """Кнопки для экрана интро премиума"""
    buy_text = t("premium.buy_btn", lang)
    if not buy_text or buy_text == "premium.buy_btn":
        buy_text = {
            "ru": "💳 Оформить премиум",
            "en": "💳 Get Premium",
            "es": "💳 Obtener Premium",
            "de": "💳 Premium holen",
            "pt": "💳 Assinar Premium",
            "id": "💳 Dapatkan Premium",
        }.get(lang, "💳 Get Premium")
    
    back_text = t("premium.back_btn", lang)
    if not back_text or back_text == "premium.back_btn":
        back_text = {
            "ru": "↩️ Назад",
            "en": "↩️ Back",
            "es": "↩️ Atrás",
            "de": "↩️ Zurück",
            "pt": "↩️ Voltar",
            "id": "↩️ Kembali",
        }.get(lang, "↩️ Back")
    
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=buy_text, callback_data="premium_methods")],
        [InlineKeyboardButton(text=back_text, callback_data="back_to_main")],
    ])

def kb_premium_active(lang: str) -> InlineKeyboardMarkup:
    """Кнопки для экрана активного премиума"""
    month_text = {
        "ru": "🗓 Продлить на месяц",
        "en": "🗓 Extend for month",
        "es": "🗓 Extender por mes",
        "de": "🗓 Um Monat verlängern",
        "pt": "🗓 Estender por mês",
        "id": "🗓 Perpanjang sebulan",
    }.get(lang, "🗓 Extend for month")
    
    year_text = {
        "ru": "📆 Продлить на год",
        "en": "📆 Extend for year",
        "es": "📆 Extender por año",
        "de": "📆 Um Jahr verlängern",
        "pt": "📆 Estender por ano",
        "id": "📆 Perpanjang setahun",
    }.get(lang, "📆 Extend for year")
    
    back_text = t("premium.back_btn", lang)
    if not back_text or back_text == "premium.back_btn":
        back_text = {
            "ru": "↩️ Назад",
            "en": "↩️ Back",
            "es": "↩️ Atrás",
            "de": "↩️ Zurück",
            "pt": "↩️ Voltar",
            "id": "↩️ Kembali",
        }.get(lang, "↩️ Back")
    
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=month_text, callback_data="plan:month")],
        [InlineKeyboardButton(text=year_text, callback_data="plan:year")],
        [InlineKeyboardButton(text=back_text, callback_data="back_to_main")],
    ])

def kb_premium_plans(lang: str, price_m: float, price_y: float, discount_pct: int) -> InlineKeyboardMarkup:
    """Кнопки выбора плана"""
    month_btn = InlineKeyboardButton(
        text=f"🗓 {price_m:.2f} USD",
        callback_data="plan:month"
    )
    year_btn = InlineKeyboardButton(
        text=f"📆 {price_y:.2f} USD (−{discount_pct}%)",
        callback_data="plan:year"
    )
    back_btn = InlineKeyboardButton(
        text=t("premium.back_btn", lang) or "↩️ Back",
        callback_data="premium_back"
    )
    return InlineKeyboardMarkup(inline_keyboard=[[month_btn], [year_btn], [back_btn]])

def kb_payment_methods(lang: str, plan: str) -> InlineKeyboardMarkup:
    """Кнопки выбора способа оплаты"""
    stars_text = t("premium.pay_stars_btn", lang)
    if not stars_text or stars_text == "premium.pay_stars_btn":
        stars_text = {
            "ru": "⭐️ Оплатить Stars",
            "en": "⭐️ Pay with Stars",
            "es": "⭐️ Pagar con Stars",
            "de": "⭐️ Mit Stars zahlen",
            "pt": "⭐️ Pagar com Stars",
            "id": "⭐️ Bayar dengan Stars",
        }.get(lang, "⭐️ Pay with Stars")
    
    crypto_text = t("premium.pay_crypto_btn", lang)
    if not crypto_text or crypto_text == "premium.pay_crypto_btn":
        crypto_text = {
            "ru": "💳 Оплатить Crypto Pay",
            "en": "💳 Pay with Crypto",
            "es": "💳 Pagar con Crypto",
            "de": "💳 Mit Crypto zahlen",
            "pt": "💳 Pagar com Cripto",
            "id": "💳 Bayar dengan Kripto",
        }.get(lang, "💳 Pay with Crypto")
    
    back_text = t("premium.back_btn", lang)
    if not back_text or back_text == "premium.back_btn":
        back_text = {
            "ru": "↩️ Назад",
            "en": "↩️ Back",
            "es": "↩️ Atrás",
            "de": "↩️ Zurück",
            "pt": "↩️ Voltar",
            "id": "↩️ Kembali",
        }.get(lang, "↩️ Back")
    
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=stars_text, callback_data=f"pay_stars:{plan}")],
        [InlineKeyboardButton(text=crypto_text, callback_data=f"pay_crypto:{plan}")],
        [InlineKeyboardButton(text=back_text, callback_data="premium_methods")],
    ])

def kb_open_crypto_url(url: str, lang: str) -> InlineKeyboardMarkup:
    """Кнопка для открытия Crypto Pay"""
    open_text = {
        "ru": "💳 Открыть оплату (Crypto Pay)",
        "en": "💳 Open payment (Crypto Pay)",
        "es": "💳 Abrir pago (Crypto Pay)",
        "de": "💳 Zahlung öffnen (Crypto Pay)",
        "pt": "💳 Abrir pagamento (Crypto Pay)",
        "id": "💳 Buka pembayaran (Crypto Pay)",
    }.get(lang, "💳 Open payment (Crypto Pay)")
    
    back_text = t("premium.back_btn", lang)
    if not back_text or back_text == "premium.back_btn":
        back_text = {
            "ru": "↩️ Назад",
            "en": "↩️ Back",
            "es": "↩️ Atrás",
            "de": "↩️ Zurück",
            "pt": "↩️ Voltar",
            "id": "↩️ Kembali",
        }.get(lang, "↩️ Back")
    
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=open_text, url=url)],
        [InlineKeyboardButton(text=back_text, callback_data="premium_back")],
    ])

# ===== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ =====
async def delete_message_safe(message: Message):
    """Безопасное удаление сообщения"""
    try:
        await message.delete()
        logging.info(f"[PREMIUM] Message deleted: {message.message_id}")
    except Exception as e:
        logging.warning(f"[PREMIUM] Could not delete message: {e}")

# ===== ОБРАБОТЧИКИ =====
@router.message(Command("premium"))
@router.message(F.text.in_({"👑 Премиум", "Премиум", "Premium"}))
async def premium_entry(msg: Message):
    """Точка входа в премиум через команду или текст"""
    lang = await get_user_language(msg.from_user.id, msg.from_user.language_code)
    sub = await get_sub(msg.from_user.id)
    
    # Если уже есть премиум - показываем экран с продлением
    if sub and sub.get("is_premium") and sub.get("premium_until"):
        text = t("premium.active_html", lang) or render_premium_active_text(sub["premium_until"], lang)
        await msg.answer(text, reply_markup=kb_premium_active(lang), parse_mode="HTML")
        return
    
    # Иначе показываем экран продажи
    text = t("premium.intro_html", lang)
    if not text or text == "premium.intro_html":
        text = "👑 <b>True Astro Premium</b>\n\n✨ Unlock all features!"
    
    await msg.answer(text, reply_markup=kb_premium_intro(lang), parse_mode="HTML")

@router.callback_query(F.data == "main:premium")
async def main_premium_handler(cb: CallbackQuery):
    """Обработчик для кнопки Premium из главного меню"""
    # Сразу отвечаем на callback чтобы избежать "query is too old"
    await cb.answer()
    
    logging.info(f"[PREMIUM] main_premium_handler called, user={cb.from_user.id}")
    
    lang = await get_user_language(cb.from_user.id, cb.from_user.language_code)
    sub = await get_sub(cb.from_user.id)
    
    # Если уже есть премиум - показываем экран с продлением
    if sub and sub.get("is_premium") and sub.get("premium_until"):
        text = t("premium.active_html", lang) or render_premium_active_text(sub["premium_until"], lang)
        try:
            await cb.message.edit_text(text, reply_markup=kb_premium_active(lang), parse_mode="HTML")
        except Exception:
            await cb.message.answer(text, reply_markup=kb_premium_active(lang), parse_mode="HTML")
        return
    
    # Иначе показываем экран продажи
    text = t("premium.intro_html", lang)
    if not text or text == "premium.intro_html":
        text = "👑 <b>True Astro Premium</b>\n\n✨ Unlock all features!"
    
    try:
        await cb.message.edit_text(text, reply_markup=kb_premium_intro(lang), parse_mode="HTML")
    except Exception:
        await cb.message.answer(text, reply_markup=kb_premium_intro(lang), parse_mode="HTML")

@router.callback_query(F.data == "premium_back")
async def premium_back(cb: CallbackQuery):
    """Возврат на главный экран премиума"""
    # Сразу отвечаем на callback
    await cb.answer()
    
    lang = await get_user_language(cb.from_user.id, cb.from_user.language_code)
    sub = await get_sub(cb.from_user.id)
    
    # Если уже есть премиум - показываем экран с продлением
    if sub and sub.get("is_premium") and sub.get("premium_until"):
        text = t("premium.active_html", lang) or render_premium_active_text(sub["premium_until"], lang)
        try:
            await cb.message.edit_text(text, reply_markup=kb_premium_active(lang), parse_mode="HTML")
        except Exception:
            await cb.message.answer(text, reply_markup=kb_premium_active(lang), parse_mode="HTML")
        return
    
    # Иначе показываем экран продажи
    text = t("premium.intro_html", lang)
    if not text or text == "premium.intro_html":
        text = "👑 <b>True Astro Premium</b>\n\n✨ Unlock all features!"
    
    try:
        await cb.message.edit_text(text, reply_markup=kb_premium_intro(lang), parse_mode="HTML")
    except Exception:
        await cb.message.answer(text, reply_markup=kb_premium_intro(lang), parse_mode="HTML")

@router.callback_query(F.data == "back_to_main")
async def back_to_main(cb: CallbackQuery):
    """Возврат в главное меню с удалением текущего сообщения"""
    logging.info(f"[PREMIUM] back_to_main called, user={cb.from_user.id}")
    
    try:
        # Получаем язык
        lang = await get_user_language(cb.from_user.id, cb.from_user.language_code)
        
        # Получаем текст главного меню
        MENU_TEXTS = {
            "ru": "🔮 Ты в главном астрологическое меню!\n\n🪐 Пожалуйста, выбери интересующий раздел.\n\n💫💫💫",
            "en": "🔮 You're in the main astrology menu!\n\n🪐 Please choose the section of interest.\n\n💫💫💫",
            "es": "🔮 ¡Estás en el menú principal de astrología!\n\n🪐 Por favor, elige la sección de interés.\n\n💫💫💫",
            "id": "🔮 Kamu di menu astrologi utama!\n\n🪐 Silakan pilih bagian yang diminati.\n\n💫💫💫",
            "de": "🔮 Du bist im Hauptmenü der Astrologie!\n\n🪐 Bitte wähle den Bereich von Interesse.\n\n💫💫💫",
            "pt": "🔮 Você está no menu principal de astrologia!\n\n🪐 Por favor, escolha a seção de interesse.\n\n💫💫💫",
        }
        
        from app.keyboards import kb_main_menu
        text = MENU_TEXTS.get(lang, MENU_TEXTS["en"])
        kb = kb_main_menu(lang)
        
        # Удаляем текущее сообщение
        await delete_message_safe(cb.message)
        
        # Отправляем новое сообщение с главным меню
        await cb.message.answer(text, reply_markup=kb)
        logging.info(f"[PREMIUM] Returned to main menu")
        
    except Exception as e:
        logging.error(f"[PREMIUM] Error in back_to_main: {e}", exc_info=True)
    
    await cb.answer()

@router.callback_query(F.data == "premium_methods")
async def premium_methods(cb: CallbackQuery):
    """Экран выбора тарифа"""
    # Сразу отвечаем на callback
    await cb.answer()
    
    lang = await get_user_language(cb.from_user.id, cb.from_user.language_code)
    
    price_m = PREMIUM_PRICE_USD_MONTH
    price_y = PREMIUM_PRICE_USD_YEAR
    
    try:
        discount_pct = int(round((1 - (price_y / (12 * price_m))) * 100))
    except Exception:
        discount_pct = 0
    
    text = t("premium.plans_html", lang)
    if not text or text == "premium.plans_html":
        text = (
            f"<b>👑 Premium Plans</b>\n\n"
            f"🌙 <b>Month</b> — <b>{price_m:.2f} USD</b>\n"
            f"🪐 <b>Year</b> — <b>{price_y:.2f} USD</b> (−{discount_pct}%)\n"
        )
    
    kb = kb_premium_plans(lang, price_m, price_y, discount_pct)
    
    try:
        await cb.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    except Exception:
        await cb.message.answer(text, reply_markup=kb, parse_mode="HTML")

@router.callback_query(F.data.startswith("plan:"))
async def premium_pick_plan(cb: CallbackQuery):
    """Выбор конкретного плана (month/year)"""
    # Сразу отвечаем на callback
    await cb.answer()
    
    lang = await get_user_language(cb.from_user.id, cb.from_user.language_code)
    plan = cb.data.split(":", 1)[1]
    
    if plan not in {"month", "year"}:
        return
    
    # Получаем текст из i18n для выбранного плана
    if plan == "month":
        amount = PREMIUM_PRICE_USD_MONTH
        days = PREMIUM_DURATION_DAYS_MONTH
        text = t("premium.choice_month_html", lang)
    else:
        amount = PREMIUM_PRICE_USD_YEAR
        days = PREMIUM_DURATION_DAYS_YEAR
        text = t("premium.choice_year_html", lang)
    
    # Фолбек если перевод не найден
    if not text or text.startswith("premium.choice"):
        text = (
            f"<b>👑 True Astro Premium — {plan}</b>\n\n"
            f"✨ Choose your payment method:\n\n"
            f"⭐ <b>Stars</b> — instant via Telegram\n"
            f"💠 <b>Crypto Pay</b> — TON / USDT / BTC / ETH\n\n"
            f"<i>{amount:.2f} USD / {days} days</i>"
        )
    
    kb = kb_payment_methods(lang, plan)
    
    try:
        await cb.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    except Exception:
        await cb.message.answer(text, reply_markup=kb, parse_mode="HTML")

@router.callback_query(F.data.regexp(r"^pay_stars(?::(month|year))?$"))
async def pay_stars(cb: CallbackQuery, regexp: re.Match | None = None):
    """Оплата через Telegram Stars"""
    # Сразу отвечаем на callback
    await cb.answer()
    
    plan = "month"
    if regexp:
        g = regexp.group(1)
        if g in ("month", "year"):
            plan = g
    
    lang = await get_user_language(cb.from_user.id, cb.from_user.language_code)
    
    if plan == "month":
        description_text = {
            "ru": f"Премиум на {PREMIUM_DURATION_DAYS_MONTH} дней",
            "en": f"Premium for {PREMIUM_DURATION_DAYS_MONTH} days",
            "es": f"Premium por {PREMIUM_DURATION_DAYS_MONTH} días",
            "de": f"Premium für {PREMIUM_DURATION_DAYS_MONTH} Tage",
            "pt": f"Premium por {PREMIUM_DURATION_DAYS_MONTH} dias",
            "id": f"Premium selama {PREMIUM_DURATION_DAYS_MONTH} hari",
        }.get(lang, f"Premium for {PREMIUM_DURATION_DAYS_MONTH} days")
        
        amount = STARS_PRICE_AMOUNT_MONTH
        days = PREMIUM_DURATION_DAYS_MONTH
    else:
        description_text = {
            "ru": f"Премиум на {PREMIUM_DURATION_DAYS_YEAR} дней",
            "en": f"Premium for {PREMIUM_DURATION_DAYS_YEAR} days",
            "es": f"Premium por {PREMIUM_DURATION_DAYS_YEAR} días",
            "de": f"Premium für {PREMIUM_DURATION_DAYS_YEAR} Tage",
            "pt": f"Premium por {PREMIUM_DURATION_DAYS_YEAR} dias",
            "id": f"Premium selama {PREMIUM_DURATION_DAYS_YEAR} hari",
        }.get(lang, f"Premium for {PREMIUM_DURATION_DAYS_YEAR} days")
        
        amount = STARS_PRICE_AMOUNT_YEAR
        days = PREMIUM_DURATION_DAYS_YEAR
    
    # Удаляем текущее сообщение с выбором способа оплаты
    await delete_message_safe(cb.message)
    
    # Отправляем информационное сообщение с кнопкой "Отменить"
    info_text = {
        "ru": (
            f"💳 <b>Оплата Telegram Stars</b>\n\n"
            f"Сумма: <b>{amount} ⭐ Stars</b>\n"
            f"План: <b>{description_text}</b>\n\n"
            f"Нажми <b>\"Оплатить\"</b> ниже или <b>\"Отменить\"</b> чтобы вернуться назад."
        ),
        "en": (
            f"💳 <b>Telegram Stars Payment</b>\n\n"
            f"Amount: <b>{amount} ⭐ Stars</b>\n"
            f"Plan: <b>{description_text}</b>\n\n"
            f"Press <b>\"Pay\"</b> below or <b>\"Cancel\"</b> to go back."
        ),
        "es": (
            f"💳 <b>Pago con Telegram Stars</b>\n\n"
            f"Monto: <b>{amount} ⭐ Stars</b>\n"
            f"Plan: <b>{description_text}</b>\n\n"
            f"Presiona <b>\"Pagar\"</b> abajo o <b>\"Cancelar\"</b> para volver."
        ),
        "de": (
            f"💳 <b>Telegram Stars Zahlung</b>\n\n"
            f"Betrag: <b>{amount} ⭐ Stars</b>\n"
            f"Plan: <b>{description_text}</b>\n\n"
            f"Drücke <b>\"Bezahlen\"</b> unten oder <b>\"Abbrechen\"</b> um zurückzugehen."
        ),
        "pt": (
            f"💳 <b>Pagamento Telegram Stars</b>\n\n"
            f"Valor: <b>{amount} ⭐ Stars</b>\n"
            f"Plano: <b>{description_text}</b>\n\n"
            f"Pressione <b>\"Pagar\"</b> abaixo ou <b>\"Cancelar\"</b> para voltar."
        ),
        "id": (
            f"💳 <b>Pembayaran Telegram Stars</b>\n\n"
            f"Jumlah: <b>{amount} ⭐ Stars</b>\n"
            f"Paket: <b>{description_text}</b>\n\n"
            f"Tekan <b>\"Bayar\"</b> di bawah atau <b>\"Batal\"</b> untuk kembali."
        ),
    }.get(lang, f"💳 Amount: {amount} ⭐ Stars\nPlan: {description_text}")
    
    cancel_text = {
        "ru": "❌ Отменить",
        "en": "❌ Cancel",
        "es": "❌ Cancelar",
        "de": "❌ Abbrechen",
        "pt": "❌ Cancelar",
        "id": "❌ Batal",
    }.get(lang, "❌ Cancel")
    
    info_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=cancel_text, callback_data="premium_methods")]
    ])
    
    await cb.message.answer(info_text, reply_markup=info_kb, parse_mode="HTML")
    
    # Отправляем инвойс
    title = "True Astro Premium"
    prices = [LabeledPrice(label="Premium", amount=amount)]
    
    await cb.message.answer_invoice(
        title=title,
        description=description_text,
        payload=f"stars:{plan}:{days}:user:{cb.from_user.id}",
        provider_token="",
        currency="XTR",
        prices=prices,
    )

@router.pre_checkout_query()
async def pre_checkout_handler(pcq):
    """Обработчик предварительной проверки перед оплатой"""
    await pcq.answer(ok=True)

@router.message(F.successful_payment)
async def successful_payment_handler(msg: Message):
    """Обработчик успешной оплаты Stars"""
    lang = await get_user_language(msg.from_user.id, msg.from_user.language_code)
    
    try:
        payload = msg.successful_payment.invoice_payload
        parts = payload.split(":")
        
        if len(parts) >= 5 and parts[0] == "stars":
            plan = parts[1]
            days = int(parts[2])
            user_id = int(parts[4])
            
            # Активируем премиум
            until = await set_premium(user_id, days)
            
            # Формируем сообщение об успехе
            success_text = {
                "ru": (
                    f"✨ <b>Премиум активирован!</b>\n\n"
                    f"🎉 Твой премиум активен до {until:%d.%m.%Y %H:%M UTC}\n\n"
                    f"💫 Теперь тебе доступны все функции True Astro Premium!"
                ),
                "en": (
                    f"✨ <b>Premium activated!</b>\n\n"
                    f"🎉 Your premium is active until {until:%d.%m.%Y %H:%M UTC}\n\n"
                    f"💫 Now you have access to all True Astro Premium features!"
                ),
                "es": (
                    f"✨ <b>¡Premium activado!</b>\n\n"
                    f"🎉 Tu premium está activo hasta {until:%d.%m.%Y %H:%M UTC}\n\n"
                    f"💫 ¡Ahora tienes acceso a todas las funciones de True Astro Premium!"
                ),
                "de": (
                    f"✨ <b>Premium aktiviert!</b>\n\n"
                    f"🎉 Dein Premium ist aktiv bis {until:%d.%m.%Y %H:%M UTC}\n\n"
                    f"💫 Jetzt hast du Zugriff auf alle True Astro Premium-Funktionen!"
                ),
                "pt": (
                    f"✨ <b>Premium ativado!</b>\n\n"
                    f"🎉 Seu premium está ativo até {until:%d.%m.%Y %H:%M UTC}\n\n"
                    f"💫 Agora você tem acesso a todos os recursos do True Astro Premium!"
                ),
                "id": (
                    f"✨ <b>Premium diaktifkan!</b>\n\n"
                    f"🎉 Premium Anda aktif hingga {until:%d.%m.%Y %H:%M UTC}\n\n"
                    f"💫 Sekarang Anda memiliki akses ke semua fitur True Astro Premium!"
                ),
            }.get(lang, f"✨ <b>Premium activated!</b>\n\n🎉 Active until {until:%d.%m.%Y %H:%M UTC}")
            
            # Создаем клавиатуру с кнопкой "Назад в главное меню"
            back_text = t("menu.main", lang)
            if not back_text or back_text == "menu.main":
                back_text = {
                    "ru": "🏠 Главное меню",
                    "en": "🏠 Main Menu",
                    "es": "🏠 Menú Principal",
                    "de": "🏠 Hauptmenü",
                    "pt": "🏠 Menu Principal",
                    "id": "🏠 Menu Utama",
                }.get(lang, "🏠 Main Menu")
            
            success_kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=back_text, callback_data="back_to_main")]
            ])
            
            # Удаляем сообщение с инвойсом (текущее сообщение)
            await delete_message_safe(msg)
            
            await msg.answer(success_text, reply_markup=success_kb, parse_mode="HTML")
            logging.info(f"[PREMIUM] Stars payment successful for user {user_id}, plan: {plan}, days: {days}")
    
    except Exception as e:
        logging.error(f"[PREMIUM] Error processing successful payment: {e}", exc_info=True)
        fallback_text = {
            "ru": "✨ Оплата получена! Премиум активирован.",
            "en": "✨ Payment received! Premium activated.",
            "es": "✨ ¡Pago recibido! Premium activado.",
            "de": "✨ Zahlung erhalten! Premium aktiviert.",
            "pt": "✨ Pagamento recebido! Premium ativado.",
            "id": "✨ Pembayaran diterima! Premium diaktifkan.",
        }.get(lang, "✨ Payment received! Premium activated.")
        await msg.answer(fallback_text)

@router.callback_query(F.data.regexp(r"^pay_crypto(?::(month|year))?$"))
async def pay_crypto(cb: CallbackQuery, regexp: re.Match | None = None):
    """Оплата через Crypto Pay"""
    # Сразу отвечаем на callback
    await cb.answer()
    
    lang = await get_user_language(cb.from_user.id, cb.from_user.language_code)
    
    if not CRYPTOPAY_API_TOKEN:
        error_texts = {
            "ru": "Crypto Pay не настроен",
            "en": "Crypto Pay not configured",
            "es": "Crypto Pay no configurado",
            "de": "Crypto Pay nicht konfiguriert",
            "pt": "Crypto Pay não configurado",
            "id": "Crypto Pay tidak dikonfigurasi"
        }
        await cb.answer(error_texts.get(lang, error_texts["en"]), show_alert=True)
        return
    
    plan = "month"
    if regexp:
        g = regexp.group(1)
        if g in ("month", "year"):
            plan = g
    
    if plan == "month":
        amount = PREMIUM_PRICE_USD_MONTH
        days = PREMIUM_DURATION_DAYS_MONTH
    else:
        amount = PREMIUM_PRICE_USD_YEAR
        days = PREMIUM_DURATION_DAYS_YEAR
    
    try:
        async with aiohttp.ClientSession() as session:
            url = f"{CRYPTOPAY_API_BASE}/createInvoice"
            headers = {"Crypto-Pay-API-Token": CRYPTOPAY_API_TOKEN}
            payload = {
                "currency_type": "fiat",
                "fiat": "USD",
                "amount": f"{amount:.2f}",
                "accepted_assets": CRYPTOPAY_ACCEPTED_ASSETS,
                "description": f"True Astro Premium — {days} days",
                "payload": f"user:{cb.from_user.id}",
                "allow_anonymous": True,
                "expires_in": 1800,
            }
            
            async with session.post(url, json=payload, headers=headers, timeout=30) as resp:
                data = await resp.json()
                
                if not data.get("ok"):
                    error_texts = {
                        "ru": "Ошибка Crypto Pay",
                        "en": "Crypto Pay error",
                        "es": "Error de Crypto Pay",
                        "de": "Crypto Pay Fehler",
                        "pt": "Erro no Crypto Pay",
                        "id": "Error Crypto Pay"
                    }
                    await cb.answer(error_texts.get(lang, error_texts["en"]), show_alert=True)
                    return
                
                res = data["result"]
                pay_url = res.get("bot_invoice_url") or res.get("web_app_invoice_url") or res.get("mini_app_invoice_url")
                
                if not pay_url:
                    error_texts = {
                        "ru": "Не удалось получить ссылку на оплату",
                        "en": "Could not get payment link",
                        "es": "No se pudo obtener el enlace de pago",
                        "de": "Zahlungslink konnte nicht abgerufen werden",
                        "pt": "Não foi possível obter o link de pagamento",
                        "id": "Tidak dapat memperoleh tautan pembayaran"
                    }
                    await cb.answer(error_texts.get(lang, error_texts["en"]), show_alert=True)
                    return
        
        # Удаляем предыдущее сообщение
        await delete_message_safe(cb.message)
        
        # Отправляем сообщение с кнопкой оплаты
        crypto_text = {
            "ru": "💳 <b>Оплата криптой через @CryptoBot</b>\n\nПосле оплаты премиум активируется автоматически.",
            "en": "💳 <b>Crypto payment via @CryptoBot</b>\n\nPremium will activate automatically after payment.",
            "es": "💳 <b>Pago cripto a través de @CryptoBot</b>\n\nPremium se activará automáticamente después del pago.",
            "de": "💳 <b>Krypto-Zahlung über @CryptoBot</b>\n\nPremium wird nach Zahlung automatisch aktiviert.",
            "pt": "💳 <b>Pagamento cripto via @CryptoBot</b>\n\nPremium será ativado automaticamente após o pagamento.",
            "id": "💳 <b>Pembayaran kripto melalui @CryptoBot</b>\n\nPremium akan diaktifkan secara otomatis setelah pembayaran.",
        }.get(lang, "💳 <b>Crypto payment via @CryptoBot</b>")
        
        await cb.message.answer(
            crypto_text,
            reply_markup=kb_open_crypto_url(pay_url, lang),
            parse_mode="HTML"
        )
    
    except Exception as e:
        logging.error(f"[PREMIUM] Crypto Pay error: {e}", exc_info=True)
        error_texts = {
            "ru": "Произошла ошибка. Попробуйте позже.",
            "en": "An error occurred. Try again later.",
            "es": "Ocurrió un error. Inténtalo más tarde.",
            "de": "Ein Fehler ist aufgetreten. Versuche es später erneut.",
            "pt": "Ocorreu um erro. Tente novamente mais tarde.",
            "id": "Terjadi kesalahan. Coba lagi nanti."
        }
        await cb.message.answer(error_texts.get(lang, error_texts["en"]))

# ===== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ =====
def render_premium_active_text(until_iso: str, lang: str) -> str:
    """Рендерит текст для активного премиума"""
    try:
        dt = datetime.fromisoformat(until_iso)
        until_txt = dt.strftime("%d.%m.%Y %H:%M UTC")
    except Exception:
        until_txt = {
            "ru": "неизвестно",
            "en": "unknown",
            "es": "desconocido",
            "de": "unbekannt",
            "pt": "desconhecido",
            "id": "tidak diketahui"
        }.get(lang, "unknown")
    
    texts = {
        "ru": (
            "👑 Ты в премиум-круге True Astro.\n"
            f"Доступ: до {until_txt}\n\n"
            "📅 Прогнозы — открыты\n"
            "💞 Совместимость — открыта\n"
            "🪐 Будущие периоды — открыты\n\n"
            "Хочешь продлить — просто нажми кнопку ниже."
        ),
        "en": (
            "👑 You're in True Astro Premium circle.\n"
            f"Access until: {until_txt}\n\n"
            "📅 Forecasts — unlocked\n"
            "💞 Compatibility — unlocked\n"
            "🪐 Future periods — unlocked\n\n"
            "Want to extend? Just tap the button below."
        ),
        "es": (
            "👑 Estás en el círculo Premium de True Astro.\n"
            f"Acceso hasta: {until_txt}\n\n"
            "📅 Pronósticos — desbloqueados\n"
            "💞 Compatibilidad — desbloqueada\n"
            "🪐 Períodos futuros — desbloqueados\n\n"
            "¿Quieres extender? Simplemente toca el botón de abajo."
        ),
        "de": (
            "👑 Du bist im True Astro Premium-Kreis.\n"
            f"Zugang bis: {until_txt}\n\n"
            "📅 Prognosen — freigeschaltet\n"
            "💞 Kompatibilität — freigeschaltet\n"
            "🪐 Zukünftige Perioden — freigeschaltet\n\n"
            "Verlängern? Einfach den Button unten drücken."
        ),
        "pt": (
            "👑 Você está no círculo Premium do True Astro.\n"
            f"Acesso até: {until_txt}\n\n"
            "📅 Previsões — desbloqueadas\n"
            "💞 Compatibilidade — desbloqueada\n"
            "🪐 Períodos futuros — desbloqueados\n\n"
            "Quer estender? Basta tocar no botão abaixo."
        ),
        "id": (
            "👑 Kamu berada di lingkaran Premium True Astro.\n"
            f"Akses hingga: {until_txt}\n\n"
            "📅 Ramalan — terbuka\n"
            "💞 Kecocokan — terbuka\n"
            "🪐 Periode masa depan — terbuka\n\n"
            "Ingin perpanjang? Cukup tekan tombol di bawah."
        )
    }
    
    return texts.get(lang, texts["en"])

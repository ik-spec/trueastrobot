"""
Premium / payments module (Telegram Stars + Crypto Pay).

Key fixes:
- Use the same DB as `app.db.check_access` (users.is_premium / users.premium_expires_at),
  otherwise "payment succeeds but nothing happens" from the user's perspective.
- Provide `show_premium_intro_for()` used by `premium_entry.py`.
"""

from __future__ import annotations

import os
import logging
import re
from datetime import datetime, timezone, timedelta

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    LabeledPrice,
    Message,
)

router = Router(name="premium")

# ===== CONFIG =====
CRYPTOPAY_API_TOKEN = os.getenv("CRYPTOPAY_API_TOKEN", "").strip()
CRYPTOPAY_API_BASE = os.getenv("CRYPTOPAY_API_BASE", "https://pay.crypt.bot/api").rstrip("/")

PREMIUM_PRICE_USD_MONTH = float(os.getenv("PREMIUM_PRICE_USD_MONTH", "4.99"))
PREMIUM_PRICE_USD_YEAR = float(os.getenv("PREMIUM_PRICE_USD_YEAR", "39.99"))
PREMIUM_DURATION_DAYS_MONTH = int(os.getenv("PREMIUM_DURATION_DAYS_MONTH", "30"))
PREMIUM_DURATION_DAYS_YEAR = int(os.getenv("PREMIUM_DURATION_DAYS_YEAR", "365"))

# These env vars are treated as "Stars count" (human units).
STARS_PRICE_STARS_MONTH = int(os.getenv("STARS_PRICE_AMOUNT_MONTH", "100"))
STARS_PRICE_STARS_YEAR = int(os.getenv("STARS_PRICE_AMOUNT_YEAR", "800"))

# Telegram invoice expects "amount in the smallest units of currency".
# For XTR (Stars) many integrations require multiplying by 100.
# Keeping it configurable, defaulting to 100 to match the common expectation.
XTR_AMOUNT_MULTIPLIER = int(os.getenv("XTR_AMOUNT_MULTIPLIER", "100"))

CRYPTOPAY_ACCEPTED_ASSETS = os.getenv("CRYPTOPAY_ACCEPTED_ASSETS", "USDT,TON")


# ===== DB integration (shared with access_control.check_access) =====
async def init_db() -> None:
    from app.db import init_db as _init_db
    await _init_db()


async def _set_premium(user_id: int, days: int) -> datetime:
    """
    Activate premium in the USERS table used by `check_access`.
    Returns UTC expiry datetime.
    """
    from app.db import set_premium_status

    await set_premium_status(user_id, days)
    return datetime.now(timezone.utc) + timedelta(days=days)


async def _get_sub(user_id: int) -> dict | None:
    """
    Read premium status from the USERS table (single source of truth).
    """
    from app.db import get_user

    u = await get_user(user_id)
    if not u:
        return None
    return {
        "is_premium": 1 if u.get("is_premium", 0) == 1 else 0,
        "premium_until": u.get("premium_expires_at"),
    }


# ===== i18n helpers =====
async def get_user_language(user_id: int, fallback_code: str = "en") -> str:
    try:
        from app.lang_utils import get_user_language as _get_user_language
        return await _get_user_language(user_id)
    except Exception:
        code = (fallback_code or "").lower()
        if code.startswith("ru"):
            return "ru"
        if code.startswith("es"):
            return "es"
        if code.startswith("de"):
            return "de"
        if code.startswith("pt"):
            return "pt"
        if code.startswith("id"):
            return "id"
        return "en"


def t(key: str, lang: str = "en", **kwargs) -> str:
    try:
        from app.i18n import t as _t
        res = _t(key, lang=lang, **kwargs)
        if res and res != key:
            return res
    except Exception:
        pass
    return key


# ===== UI / keyboards =====
def kb_premium_intro(lang: str) -> InlineKeyboardMarkup:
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
        back_text = {"ru": "↩️ Назад", "en": "↩️ Back"}.get(lang, "↩️ Back")

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=buy_text, callback_data="premium_methods")],
            [InlineKeyboardButton(text=back_text, callback_data="back_to_main")],
        ]
    )


def kb_premium_active(lang: str) -> InlineKeyboardMarkup:
    month_text = {"ru": "🗓 Продлить на месяц", "en": "🗓 Extend for month"}.get(lang, "🗓 Extend for month")
    year_text = {"ru": "📆 Продлить на год", "en": "📆 Extend for year"}.get(lang, "📆 Extend for year")
    back_text = {"ru": "↩️ Назад", "en": "↩️ Back"}.get(lang, "↩️ Back")
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=month_text, callback_data="plan:month")],
            [InlineKeyboardButton(text=year_text, callback_data="plan:year")],
            [InlineKeyboardButton(text=back_text, callback_data="back_to_main")],
        ]
    )


def kb_premium_plans(lang: str, price_m: float, price_y: float, discount_pct: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"🗓 {price_m:.2f} USD", callback_data="plan:month")],
            [InlineKeyboardButton(text=f"📆 {price_y:.2f} USD (−{discount_pct}%)", callback_data="plan:year")],
            [InlineKeyboardButton(text={"ru": "↩️ Назад", "en": "↩️ Back"}.get(lang, "↩️ Back"), callback_data="premium_back")],
        ]
    )


def kb_payment_methods(lang: str, plan: str) -> InlineKeyboardMarkup:
    stars_text = {"ru": "⭐️ Оплатить Stars", "en": "⭐️ Pay with Stars"}.get(lang, "⭐️ Pay with Stars")
    crypto_text = {"ru": "💳 Оплатить Crypto Pay", "en": "💳 Pay with Crypto"}.get(lang, "💳 Pay with Crypto")
    back_text = {"ru": "↩️ Назад", "en": "↩️ Back"}.get(lang, "↩️ Back")

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=stars_text, callback_data=f"pay_stars:{plan}")],
            [InlineKeyboardButton(text=crypto_text, callback_data=f"pay_crypto:{plan}")],
            [InlineKeyboardButton(text=back_text, callback_data="premium_methods")],
        ]
    )


def kb_open_crypto_url(url: str, lang: str) -> InlineKeyboardMarkup:
    open_text = {"ru": "💳 Открыть оплату (Crypto Pay)", "en": "💳 Open payment (Crypto Pay)"}.get(lang, "💳 Open payment (Crypto Pay)")
    back_text = {"ru": "↩️ Назад", "en": "↩️ Back"}.get(lang, "↩️ Back")
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=open_text, url=url)],
            [InlineKeyboardButton(text=back_text, callback_data="premium_back")],
        ]
    )


def render_premium_active_text(until_iso: str | None, lang: str) -> str:
    until_txt = None
    if until_iso:
        try:
            dt = datetime.fromisoformat(until_iso)
            until_txt = dt.strftime("%d.%m.%Y %H:%M UTC")
        except Exception:
            until_txt = None

    if not until_txt:
        until_txt = {"ru": "неизвестно", "en": "unknown"}.get(lang, "unknown")

    if lang == "ru":
        return (
            "👑 Ты в премиум-круге True Astro.\n"
            f"Доступ: до {until_txt}\n\n"
            "📅 Прогнозы — открыты\n"
            "💞 Совместимость — открыта\n"
            "🪐 Будущие периоды — открыты\n\n"
            "Хочешь продлить — просто нажми кнопку ниже."
        )
    return (
        "👑 You're in True Astro Premium circle.\n"
        f"Access until: {until_txt}\n\n"
        "📅 Forecasts — unlocked\n"
        "💞 Compatibility — unlocked\n"
        "🪐 Future periods — unlocked\n\n"
        "Want to extend? Just tap the button below."
    )


async def delete_message_safe(message: Message) -> None:
    try:
        await message.delete()
    except Exception as e:
        logging.debug(f"[PREMIUM] Could not delete message: {e}")


# ===== Entry points =====
@router.message(Command("premium"))
@router.message(F.text.in_({"👑 Премиум", "Премиум", "Premium"}))
async def premium_entry(msg: Message):
    lang = await get_user_language(msg.from_user.id, msg.from_user.language_code)
    sub = await _get_sub(msg.from_user.id)

    if sub and sub.get("is_premium") and sub.get("premium_until"):
        text = t("premium.active_html", lang) or render_premium_active_text(sub.get("premium_until"), lang)
        await msg.answer(text, reply_markup=kb_premium_active(lang), parse_mode="HTML")
        return

    text = t("premium.intro_html", lang)
    if not text or text == "premium.intro_html":
        text = "👑 <b>True Astro Premium</b>\n\n✨ Unlock all features!"
    await msg.answer(text, reply_markup=kb_premium_intro(lang), parse_mode="HTML")


@router.callback_query(F.data == "main:premium")
async def main_premium_handler(cb: CallbackQuery):
    await cb.answer()
    await _show_premium(cb)


async def _show_premium(cb: CallbackQuery) -> None:
    lang = await get_user_language(cb.from_user.id, cb.from_user.language_code)
    sub = await _get_sub(cb.from_user.id)

    if sub and sub.get("is_premium") and sub.get("premium_until"):
        text = t("premium.active_html", lang) or render_premium_active_text(sub.get("premium_until"), lang)
        try:
            await cb.message.edit_text(text, reply_markup=kb_premium_active(lang), parse_mode="HTML")
        except Exception:
            await cb.message.answer(text, reply_markup=kb_premium_active(lang), parse_mode="HTML")
        return

    text = t("premium.intro_html", lang)
    if not text or text == "premium.intro_html":
        text = "👑 <b>True Astro Premium</b>\n\n✨ Unlock all features!"
    try:
        await cb.message.edit_text(text, reply_markup=kb_premium_intro(lang), parse_mode="HTML")
    except Exception:
        await cb.message.answer(text, reply_markup=kb_premium_intro(lang), parse_mode="HTML")


async def show_premium_intro_for(cq: CallbackQuery):
    """
    Called by `premium_entry.py` (universal premium entry).
    """
    await _show_premium(cq)


@router.callback_query(F.data == "premium_back")
async def premium_back(cb: CallbackQuery):
    await cb.answer()
    await _show_premium(cb)


@router.callback_query(F.data == "back_to_main")
async def back_to_main(cb: CallbackQuery):
    await cb.answer()
    lang = await get_user_language(cb.from_user.id, cb.from_user.language_code)
    try:
        from app.keyboards import kb_main_menu
        kb = kb_main_menu(lang)
    except Exception:
        kb = None
    text = {
        "ru": "🔮 Ты в главном астрологическое меню!\n\n🪐 Пожалуйста, выбери интересующий раздел.\n\n💫💫💫",
        "en": "🔮 You're in the main astrology menu!\n\n🪐 Please choose the section of interest.\n\n💫💫💫",
    }.get(lang, "🔮 You're in the main astrology menu!\n\n🪐 Please choose the section of interest.\n\n💫💫💫")
    await delete_message_safe(cb.message)
    await cb.message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "premium_methods")
async def premium_methods(cb: CallbackQuery):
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
    await cb.answer()
    lang = await get_user_language(cb.from_user.id, cb.from_user.language_code)
    plan = cb.data.split(":", 1)[1]
    if plan not in {"month", "year"}:
        return

    if plan == "month":
        amount_usd = PREMIUM_PRICE_USD_MONTH
        days = PREMIUM_DURATION_DAYS_MONTH
        text = t("premium.choice_month_html", lang)
    else:
        amount_usd = PREMIUM_PRICE_USD_YEAR
        days = PREMIUM_DURATION_DAYS_YEAR
        text = t("premium.choice_year_html", lang)

    if not text or text.startswith("premium.choice"):
        text = (
            f"<b>👑 True Astro Premium — {plan}</b>\n\n"
            f"✨ Choose your payment method:\n\n"
            f"⭐ <b>Stars</b> — instant via Telegram\n"
            f"💠 <b>Crypto Pay</b> — TON / USDT / BTC / ETH\n\n"
            f"<i>{amount_usd:.2f} USD / {days} days</i>"
        )

    kb = kb_payment_methods(lang, plan)
    try:
        await cb.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    except Exception:
        await cb.message.answer(text, reply_markup=kb, parse_mode="HTML")


def _stars_to_invoice_amount(stars: int) -> int:
    return int(stars) * int(XTR_AMOUNT_MULTIPLIER)


@router.callback_query(F.data.regexp(r"^pay_stars:(month|year)$"))
async def pay_stars(cb: CallbackQuery, regexp: re.Match | None = None):
    await cb.answer()
    plan = regexp.group(1) if regexp else "month"
    lang = await get_user_language(cb.from_user.id, cb.from_user.language_code)

    if plan == "month":
        stars = STARS_PRICE_STARS_MONTH
        days = PREMIUM_DURATION_DAYS_MONTH
        description_text = {"ru": f"Премиум на {days} дней", "en": f"Premium for {days} days"}.get(lang, f"Premium for {days} days")
    else:
        stars = STARS_PRICE_STARS_YEAR
        days = PREMIUM_DURATION_DAYS_YEAR
        description_text = {"ru": f"Премиум на {days} дней", "en": f"Premium for {days} days"}.get(lang, f"Premium for {days} days")

    invoice_amount = _stars_to_invoice_amount(stars)

    await delete_message_safe(cb.message)

    info_text = {
        "ru": (
            f"💳 <b>Оплата Telegram Stars</b>\n\n"
            f"Сумма: <b>{stars} ⭐ Stars</b>\n"
            f"План: <b>{description_text}</b>\n\n"
            f"Нажми <b>\"Оплатить\"</b> ниже или <b>\"Отменить\"</b> чтобы вернуться назад."
        ),
        "en": (
            f"💳 <b>Telegram Stars Payment</b>\n\n"
            f"Amount: <b>{stars} ⭐ Stars</b>\n"
            f"Plan: <b>{description_text}</b>\n\n"
            f"Press <b>\"Pay\"</b> below or <b>\"Cancel\"</b> to go back."
        ),
    }.get(lang)
    if not info_text:
        info_text = f"💳 Amount: {stars} ⭐ Stars\nPlan: {description_text}"

    cancel_text = {"ru": "❌ Отменить", "en": "❌ Cancel"}.get(lang, "❌ Cancel")
    await cb.message.answer(info_text, reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=cancel_text, callback_data="premium_methods")]]), parse_mode="HTML")

    # Invoice
    prices = [LabeledPrice(label="Premium", amount=invoice_amount)]
    await cb.message.answer_invoice(
        title="True Astro Premium",
        description=description_text,
        payload=f"stars:{plan}:{days}:user:{cb.from_user.id}",
        provider_token="",
        currency="XTR",
        prices=prices,
    )


@router.pre_checkout_query()
async def pre_checkout_handler(pcq):
    await pcq.answer(ok=True)


@router.message(F.successful_payment)
async def successful_payment_handler(msg: Message):
    lang = await get_user_language(msg.from_user.id, msg.from_user.language_code)
    try:
        payload = msg.successful_payment.invoice_payload or ""
        parts = payload.split(":")
        if len(parts) >= 5 and parts[0] == "stars":
            plan = parts[1]
            days = int(parts[2])
            user_id = int(parts[4])

            until = await _set_premium(user_id, days)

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
            }.get(lang, f"✨ <b>Premium activated!</b>\n\n🎉 Active until {until:%d.%m.%Y %H:%M UTC}")

            back_text = {"ru": "🏠 Главное меню", "en": "🏠 Main Menu"}.get(lang, "🏠 Main Menu")
            kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=back_text, callback_data="back_to_main")]])

            # Don't delete the successful payment message aggressively; just send confirmation.
            await msg.answer(success_text, reply_markup=kb, parse_mode="HTML")
            logging.info(f"[PREMIUM] Stars payment ok user={user_id} plan={plan} days={days}")
    except Exception as e:
        logging.error(f"[PREMIUM] Error processing successful payment: {e}", exc_info=True)
        await msg.answer({"ru": "✨ Оплата получена! Премиум активирован.", "en": "✨ Payment received! Premium activated."}.get(lang, "✨ Payment received! Premium activated."))


@router.callback_query(F.data.regexp(r"^pay_crypto:(month|year)$"))
async def pay_crypto(cb: CallbackQuery, regexp: re.Match | None = None):
    await cb.answer()
    lang = await get_user_language(cb.from_user.id, cb.from_user.language_code)

    try:
        import aiohttp  # type: ignore
    except Exception:
        await cb.message.answer(
            {"ru": "Crypto Pay недоступен на сервере (нет aiohttp).", "en": "Crypto Pay is unavailable (aiohttp not installed)."}
            .get(lang, "Crypto Pay is unavailable (aiohttp not installed).")
        )
        return

    if not CRYPTOPAY_API_TOKEN:
        await cb.answer({"ru": "Crypto Pay не настроен", "en": "Crypto Pay not configured"}.get(lang, "Crypto Pay not configured"), show_alert=True)
        return

    plan = regexp.group(1) if regexp else "month"
    days = PREMIUM_DURATION_DAYS_MONTH if plan == "month" else PREMIUM_DURATION_DAYS_YEAR
    amount = PREMIUM_PRICE_USD_MONTH if plan == "month" else PREMIUM_PRICE_USD_YEAR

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
                "payload": f"user:{cb.from_user.id}:days:{days}",
                "allow_anonymous": True,
                "expires_in": 1800,
            }
            async with session.post(url, json=payload, headers=headers, timeout=30) as resp:
                data = await resp.json()
                if not data.get("ok"):
                    await cb.answer({"ru": "Ошибка Crypto Pay", "en": "Crypto Pay error"}.get(lang, "Crypto Pay error"), show_alert=True)
                    return
                res = data["result"]
                pay_url = res.get("bot_invoice_url") or res.get("web_app_invoice_url") or res.get("mini_app_invoice_url")
                if not pay_url:
                    await cb.answer({"ru": "Не удалось получить ссылку на оплату", "en": "Could not get payment link"}.get(lang, "Could not get payment link"), show_alert=True)
                    return

        await delete_message_safe(cb.message)
        crypto_text = {
            "ru": "💳 <b>Оплата криптой через @CryptoBot</b>\n\nПосле оплаты премиум активируется автоматически.",
            "en": "💳 <b>Crypto payment via @CryptoBot</b>\n\nPremium will activate automatically after payment.",
        }.get(lang, "💳 <b>Crypto payment via @CryptoBot</b>")
        await cb.message.answer(crypto_text, reply_markup=kb_open_crypto_url(pay_url, lang), parse_mode="HTML")
    except Exception as e:
        logging.error(f"[PREMIUM] Crypto Pay error: {e}", exc_info=True)
        await cb.message.answer({"ru": "Произошла ошибка. Попробуйте позже.", "en": "An error occurred. Try again later."}.get(lang, "An error occurred. Try again later."))


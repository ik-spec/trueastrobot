from __future__ import annotations
from aiogram import F, types
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

# i18n.t / CATS могут использоваться в проекте вне онбординга — оставляем импорт
from app.i18n import t, CATS

# Все подписи для онбординга берём из texts.py
from app.texts import (
    LANG_OPTIONS,
    zodiac_labels,
    consent_labels,
    mode_labels,
    time_bucket_labels,
    gender_labels,
    categories_labels,
    categories_actions_labels,
    timepref_labels,
    premium_labels,
)

def _rows(btns, width: int = 2) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for i in range(0, len(btns), width):
        b.row(*btns[i:i+width])
    return b.as_markup()

def kb_languages() -> InlineKeyboardMarkup:
    btns = [InlineKeyboardButton(text=title, callback_data=f"lang:{code}") for title, code in LANG_OPTIONS]
    return _rows(btns, width=2)

def kb_consent(lang: str) -> InlineKeyboardMarkup:
    yes, no = consent_labels(lang)
    btns = [
        InlineKeyboardButton(text=yes, callback_data="consent:yes"),
        InlineKeyboardButton(text=no,  callback_data="consent:no"),
    ]
    return _rows(btns, width=1)

def kb_mode(lang: str) -> InlineKeyboardMarkup:
    quick, deep = mode_labels(lang)
    btns = [
        InlineKeyboardButton(text=quick, callback_data="mode:quick"),
        InlineKeyboardButton(text=deep,  callback_data="mode:full"),
    ]
    return _rows(btns, width=1)

def kb_zodiac(lang: str) -> InlineKeyboardMarkup:
    btns = [InlineKeyboardButton(text=label, callback_data=f"sign:{code}") for code, label in zodiac_labels(lang)]
    return _rows(btns, width=3)

def kb_birth_time(lang: str, ver: int | None = None) -> InlineKeyboardMarkup:
    m, d, e, n, unk = time_bucket_labels(lang)
    btns = [
        InlineKeyboardButton(text=m,   callback_data="time:morning"),
        InlineKeyboardButton(text=d,   callback_data="time:day"),
        InlineKeyboardButton(text=e,   callback_data="time:evening"),
        InlineKeyboardButton(text=n,   callback_data="time:night"),
        InlineKeyboardButton(text=unk, callback_data="time:unknown"),
    ]
    return _rows(btns, width=2)

def kb_gender(lang: str) -> InlineKeyboardMarkup:
    f, m, nb, any_, skip = gender_labels(lang)
    # 🌈 для non-binary
    if not nb.strip().startswith("🌈"):
        nb = "🌈 " + nb
    btns = [
        InlineKeyboardButton(text=f,    callback_data="gender:female"),
        InlineKeyboardButton(text=m,    callback_data="gender:male"),
        InlineKeyboardButton(text=nb,   callback_data="gender:nb"),
        InlineKeyboardButton(text=any_, callback_data="gender:any"),
        InlineKeyboardButton(text=skip, callback_data="gender:skip"),
    ]
    return _rows(btns, width=2)

def kb_categories(lang: str, selected: set[str] | None = None) -> InlineKeyboardMarkup:
    """
    Берём локализованные подписи из texts.categories_labels(...) и texts.categories_actions_labels(...),
    нормализуем коды под онбординг (gen→general, work→career), добавляем эмодзи.
    """
    sel = set(selected or set())
    lg = (lang or "en").lower()

    pairs = categories_labels(lg)             # [(code, title)] где code: gen/love/work/advice
    select_all_label, done_label = categories_actions_labels(lg)

    code_map = {"gen": "general", "work": "career"}
    allowed  = ["general", "love", "career", "advice"]
    emoji    = {"general": "🪐", "love": "❤️", "career": "💼", "advice": "🧘"}

    titles = {}
    for code, title in pairs:
        norm = code_map.get(code, code)
        if norm in allowed and norm not in titles:
            titles[norm] = title

    ordered = [(code, titles[code]) for code in allowed if code in titles]

    def lbl(code: str, title: str) -> str:
        base = f"{emoji.get(code,'')} {title}".strip()
        return f"✅ {base}" if code in sel else base

    btns = [InlineKeyboardButton(text=lbl(code, title), callback_data=f"cat:{code}") for code, title in ordered]
    btns.append(InlineKeyboardButton(text=f"☑️ {select_all_label}", callback_data="cat:all"))
    btns.append(InlineKeyboardButton(text=f"✅ {done_label}",        callback_data="cat:done"))
    return _rows(btns, width=2)

def kb_delivery_time(lang: str) -> InlineKeyboardMarkup:
    m, d, e, custom = timepref_labels(lang)
    btns = [
        InlineKeyboardButton(text=m,      callback_data="timepref:morning"),
        InlineKeyboardButton(text=d,      callback_data="timepref:day"),
        InlineKeyboardButton(text=e,      callback_data="timepref:evening"),
        InlineKeyboardButton(text=custom, callback_data="timepref:custom"),
    ]
    return _rows(btns, width=2)

def kb_tz_offsets(lang: str) -> InlineKeyboardMarkup:
    """Полный список -11…+12, локализован, отсортирован по порядку, 2 колонки."""
    lg = (lang or "en").lower()
    options = [
        ("-11:00", {"ru": "-11 Паго-Паго",           "en": "-11 Pago Pago",           "es": "-11 Pago Pago",            "de": "-11 Pago Pago",          "pt": "-11 Pago Pago",            "id": "-11 Pago Pago"}),
        ("-10:00", {"ru": "-10 Гонолулу",            "en": "-10 Honolulu",            "es": "-10 Honolulu",             "de": "-10 Honolulu",           "pt": "-10 Honolulu",             "id": "-10 Honolulu"}),
        ("-09:00", {"ru": "-9 Анкоридж",             "en": "-9 Anchorage",            "es": "-9 Anchorage",             "de": "-9 Anchorage",           "pt": "-9 Anchorage",             "id": "-9 Anchorage"}),
        ("-08:00", {"ru": "-8 Лос-Анджелес",         "en": "-8 Los Angeles",          "es": "-8 Los Ángeles",           "de": "-8 Los Angeles",         "pt": "-8 Los Angeles",           "id": "-8 Los Angeles"}),
        ("-07:00", {"ru": "-7 Денвер",               "en": "-7 Denver",               "es": "-7 Denver",                "de": "-7 Denver",              "pt": "-7 Denver",                "id": "-7 Denver"}),
        ("-06:00", {"ru": "-6 Мехико",               "en": "-6 Mexico City",          "es": "-6 Ciudad de México",      "de": "-6 Mexiko-Stadt",        "pt": "-6 Cidade do México",      "id": "-6 Mexico City"}),
        ("-05:00", {"ru": "-5 Нью-Йорк",             "en": "-5 New York",             "es": "-5 Nueva York",            "de": "-5 New York",            "pt": "-5 Nova Iorque",           "id": "-5 New York"}),
        ("-04:00", {"ru": "-4 Сантьяго",             "en": "-4 Santiago",             "es": "-4 Santiago",              "de": "-4 Santiago",            "pt": "-4 Santiago",              "id": "-4 Santiago"}),
        ("-03:00", {"ru": "-3 Буэнос-Айрес",         "en": "-3 Buenos Aires",         "es": "-3 Buenos Aires",          "de": "-3 Buenos Aires",        "pt": "-3 Buenos Aires",          "id": "-3 Buenos Aires"}),
        ("-02:00", {"ru": "-2 Фернанду-ди-Норонья",  "en": "-2 Fernando de Noronha",  "es": "-2 Fernando de Noronha",   "de": "-2 Fernando de Noronha", "pt": "-2 Fernando de Noronha",   "id": "-2 Fernando de Noronha"}),
        ("-01:00", {"ru": "-1 Азоры",                "en": "-1 Azores",               "es": "-1 Azores",                "de": "-1 Azoren",              "pt": "-1 Açores",                "id": "-1 Azores"}),
        ("+00:00", {"ru": "0 Лондон",                "en": "0 London",                "es": "0 Londres",                "de": "0 London",               "pt": "0 Londres",                "id": "0 London"}),
        ("+01:00", {"ru": "+1 Берлин",               "en": "+1 Berlin",               "es": "+1 Berlín",                "de": "+1 Berlin",              "pt": "+1 Berlim",                "id": "+1 Berlin"}),
        ("+02:00", {"ru": "+2 Афины",                "en": "+2 Athens",               "es": "+2 Atenas",                "de": "+2 Athen",               "pt": "+2 Atenas",                "id": "+2 Athens"}),
        ("+03:00", {"ru": "+3 Москва",               "en": "+3 Moscow",               "es": "+3 Moscú",                 "de": "+3 Moskau",              "pt": "+3 Moscou",                "id": "+3 Moscow"}),
        ("+04:00", {"ru": "+4 Дубай",                "en": "+4 Dubai",                "es": "+4 Dubái",                 "de": "+4 Dubai",               "pt": "+4 Dubai",                 "id": "+4 Dubai"}),
        ("+05:00", {"ru": "+5 Алматы",               "en": "+5 Almaty",               "es": "+5 Almaty",                "de": "+5 Almaty",              "pt": "+5 Almaty",                "id": "+5 Almaty"}),
        ("+06:00", {"ru": "+6 Дакка",                "en": "+6 Dhaka",                "es": "+6 Daca",                  "de": "+6 Dhaka",               "pt": "+6 Daca",                  "id": "+6 Dhaka"}),
        ("+07:00", {"ru": "+7 Бангкок",              "en": "+7 Bangkok",              "es": "+7 Bangkok",               "de": "+7 Bangkok",             "pt": "+7 Bangkok",               "id": "+7 Bangkok"}),
        ("+08:00", {"ru": "+8 Сингапур",             "en": "+8 Singapore",            "es": "+8 Singapur",              "de": "+8 Singapur",            "pt": "+8 Singapura",             "id": "+8 Singapore"}),
        ("+09:00", {"ru": "+9 Токио",                "en": "+9 Tokyo",                "es": "+9 Tokio",                 "de": "+9 Tokio",               "pt": "+9 Tóquio",                "id": "+9 Tokyo"}),
        ("+10:00", {"ru": "+10 Сидней",              "en": "+10 Sydney",              "es": "+10 Sídney",               "de": "+10 Sydney",             "pt": "+10 Sydney",               "id": "+10 Sydney"}),
        ("+11:00", {"ru": "+11 Нумеа",               "en": "+11 Nouméa",              "es": "+11 Numea",                "de": "+11 Nouméa",             "pt": "+11 Nouméa",               "id": "+11 Nouméa"}),
        ("+12:00", {"ru": "+12 Окленд",              "en": "+12 Auckland",            "es": "+12 Auckland",             "de": "+12 Auckland",           "pt": "+12 Auckland",             "id": "+12 Auckland"}),
    ]
    btns = []
    for off, labels in options:
        txt = labels.get(lg) or labels.get("en")
        btns.append(InlineKeyboardButton(text=txt, callback_data=f"tzoff:{off}"))
    return _rows(btns, width=2)

def kb_premium(lang: str) -> InlineKeyboardMarkup:
    lg = (lang or "en").lower()
    labels = {
        "ru": ("👑 Конечно", "Позже"),
        "en": ("👑 Of course", "Later"),
        "es": ("👑 Por supuesto", "Más tarde"),
        "pt": ("👑 Claro", "Depois"),
        "de": ("👑 Natürlich", "Später"),
        "id": ("👑 Tentu", "Nanti"),
    }
    yes, later = labels.get(lg, labels["en"])
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text=yes, callback_data="premium:yes"),
        InlineKeyboardButton(text="⏳ " + later, callback_data="premium:later"),
    )
    return b.as_markup()



def kb_main(lang: str) -> InlineKeyboardMarkup:
    lg = (lang or "en").lower()
    L = {
        "ru": {"today":"Сегодня","week":"Неделя","month":"Месяц","compat":"Совместимость","settings":"Настройки","premium":"Премиум"},
        "en": {"today":"Today","week":"Week","month":"Month","compat":"Compatibility","settings":"Settings","premium":"Premium"},
        "de": {"today":"Heute","week":"Woche","month":"Monat","compat":"Kompatibilität","settings":"Einstellungen","premium":"Premium"},
        "es": {"today":"Hoy","week":"Semana","month":"Mes","compat":"Compatibilidad","settings":"Ajustes","premium":"Premium"},
        "pt": {"today":"Hoje","week":"Semana","month":"Mês","compat":"Compatibilidade","settings":"Ajustes","premium":"Premium"},
        "id": {"today":"Hari ini","week":"Minggu","month":"Bulan","compat":"Kecocokan","settings":"Pengaturan","premium":"Premium"},
    }
    t = L.get(lg, L["en"])
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text="🗓 " + t["today"], callback_data="main:today"),
        InlineKeyboardButton(text="📅 " + t["week"],  callback_data="main:week"),
    )
    b.row(
        InlineKeyboardButton(text="📆 " + t["month"],  callback_data="main:month"),
        InlineKeyboardButton(text="💞 " + t["compat"], callback_data="main:compat"),
    )
    b.row(
        InlineKeyboardButton(text="⚙️ " + t["settings"], callback_data="main:settings"),
        InlineKeyboardButton(text="⭐ " + t["premium"],  callback_data="main:premium"),
    )
    return b.as_markup()

def kb_main_alt(lang: str) -> InlineKeyboardMarkup:
    lg = (lang or "en").lower()
    L = {
        "ru": {"today":"Сегодня","week":"Неделя","month":"Месяц","compat":"Совместимость","settings":"Настройки","premium":"Премиум"},
        "en": {"today":"Today","week":"Week","month":"Month","compat":"Compatibility","settings":"Settings","premium":"Premium"},
        "de": {"today":"Heute","week":"Woche","month":"Monat","compat":"Kompatibilität","settings":"Einstellungen","premium":"Premium"},
        "es": {"today":"Hoy","week":"Semana","month":"Mes","compat":"Compatibilidad","settings":"Ajustes","premium":"Premium"},
        "pt": {"today":"Hoje","week":"Semana","month":"Mês","compat":"Compatibilidade","settings":"Ajustes","premium":"Premium"},
        "id": {"today":"Hari ini","week":"Minggu","month":"Bulan","compat":"Kecocokan","settings":"Pengaturan","premium":"Premium"},
    }
    t = L.get(lg, L["en"])
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text="🗓 " + t["today"], callback_data="main:today"),
        InlineKeyboardButton(text="📅 " + t["week"],  callback_data="main:week"),
    )
    b.row(
        InlineKeyboardButton(text="📆 " + t["month"],  callback_data="main:month"),
        InlineKeyboardButton(text="💞 " + t["compat"], callback_data="main:compat"),
    )
    b.row(
        InlineKeyboardButton(text="⚙️ " + t["settings"], callback_data="main:settings"),
        InlineKeyboardButton(text="⭐ " + t["premium"],  callback_data="main:premium"),
    )
    return b.as_markup()

def kb_main_menu(lang: str) -> InlineKeyboardMarkup:
    lg = (lang or "en").lower()
    L = {
        "ru": {"today":"Сегодня","week":"Неделя","month":"Месяц","compat":"Совместимость","settings":"Настройки","premium":"Премиум"},
        "en": {"today":"Today","week":"Week","month":"Month","compat":"Compatibility","settings":"Settings","premium":"Premium"},
        "de": {"today":"Heute","week":"Woche","month":"Monat","compat":"Kompatibilität","settings":"Einstellungen","premium":"Premium"},
        "es": {"today":"Hoy","week":"Semana","month":"Mes","compat":"Compatibilidad","settings":"Ajustes","premium":"Premium"},
        "pt": {"today":"Hoje","week":"Semana","month":"Mês","compat":"Compatibilidade","settings":"Ajustes","premium":"Premium"},
        "id": {"today":"Hari ini","week":"Minggu","month":"Bulan","compat":"Kecocokan","settings":"Pengaturan","premium":"Premium"},
    }
    t = L.get(lg, L["en"])
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text="🗓 " + t["today"], callback_data="main:today"),
        InlineKeyboardButton(text="📅 " + t["week"],  callback_data="main:week"),
    )
    b.row(
        InlineKeyboardButton(text="📆 " + t["month"],  callback_data="main:month"),
        InlineKeyboardButton(text="💞 " + t["compat"], callback_data="main:compat"),
    )
    b.row(
        InlineKeyboardButton(text="⚙️ " + t["settings"], callback_data="main:settings"),
        InlineKeyboardButton(text="⭐ " + t["premium"],  callback_data="main:premium"),
    )
    return b.as_markup()


# --- force override: kb_premium with correct callbacks ---
try:
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton  # noqa
except Exception:
    pass

def kb_premium(lang: str) -> InlineKeyboardMarkup:
    # Тексты берём из i18n (если ключей нет — фоллбек)
    try:
        from app.i18n import t as _t
    except Exception:
        def _t(key, lang): return None

    yes_txt   = _t("premium.yes_btn", lang)   or "Оформить премиум"
    later_txt = _t("premium.later_btn", lang) or "Позже"

    # Жёстко фиксируем ожидаемые callback_data под существующие хэндлеры
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=yes_txt,   callback_data="premium:yes")],
        [InlineKeyboardButton(text=later_txt, callback_data="premium:later")],
    ])
    return kb
# --- /force override ---

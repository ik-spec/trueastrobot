from __future__ import annotations
import inspect, os, re
from typing import Optional, Set

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton

# Геокодинг для валидации городов
try:
    from geopy.geocoders import Nominatim
    from geopy.exc import GeocoderTimedOut, GeocoderServiceError
    GEOCODER = Nominatim(user_agent="astro_bot", timeout=5)
except Exception:
    GEOCODER = None

from app.i18n import label_gender, label_zodiac
from app.keyboards import kb_languages, kb_mode, kb_zodiac, kb_categories, kb_delivery_time
try:
    from app.keyboards import kb_premium
except Exception:
    kb_premium = None
try:
    from app.keyboards import kb_main
except Exception:
    kb_main = None

from app.services import settings_store as store
# 🔥 КРИТИЧНО: Импортируем все функции сохранения в БД
from app import db

try:
    from app.astro_profile import build_cosmic_portrait
except Exception:
    build_cosmic_portrait = None

try:
    from app.scheduler import schedule_for_user
except Exception:
    schedule_for_user = None

# Единая система управления языками
from app.lang_utils import save_user_language, get_user_language



# -------- HELPER: СОХРАНЕНИЕ В БД + STORE --------
async def save_to_both(user_id: int, **fields):
    """
    Сохраняет данные в БД через соответствующие функции
    """
    import logging
    
    # Сохраняем в БД через специализированные функции
    for key, value in fields.items():
        try:
            if key == "name" or key == "birth_name":
                await db.set_birth_name(user_id, value)
            elif key == "birth_date":
                await db.set_birth_date(user_id, value)
            elif key == "birth_time_bucket":
                await db.set_birth_time_bucket(user_id, value)
            elif key == "birth_time_exact" or key == "birth_time":
                await db.set_birth_time_exact(user_id, value)
            elif key == "birth_place" or key == "birth_city":
                await db.set_birth_city(user_id, value)
            elif key == "birth_lat" and "birth_lon" in fields and "birth_tz" in fields:
                await db.set_birth_geo(user_id, fields.get("birth_lat"), fields.get("birth_lon"), fields.get("birth_tz"))
            elif key == "gender":
                await db.set_gender(user_id, value)
            elif key == "categories":
                await db.set_categories(user_id, value)
            elif key == "delivery_time":
                await db.set_delivery_time(user_id, value)
            elif key == "user_tz" or key == "tz":
                await db.set_user_tz(user_id, value)
            elif key == "premium_interest":
                await db.set_premium_interest(user_id, bool(value))
            elif key == "profile_mode" or key == "mode":
                await db.set_profile_mode(user_id, value)
            elif key == "zodiac_sign" or key == "sun_sign":
                await db.set_zodiac_sign(user_id, value)
            elif key == "consent":
                await db.set_consent(user_id, bool(value))
            elif key == "lang" or key == "language":
                await save_user_language(user_id, value)
        except Exception as e:
            logging.error(f"[ONBOARDING] Failed to save {key}={value} to DB: {e}")
    
    try:
        updater = getattr(store, "update", None)
        if updater:
            maybe = updater(user_id, **fields)
            if inspect.isawaitable(maybe):
                await maybe
    except Exception as e:
        logging.warning(f"[ONBOARDING] Failed to update store with {fields}: {e}")
    logging.info(f"[ONBOARDING] Saved to DB: {fields}")

router = Router()

# -------- ФУНКЦИЯ ДЛЯ КЛАВИАТУРЫ ЧАСОВЫХ ПОЯСОВ С ЭМОДЖИ --------
def kb_tz_with_emoji(lang: str):
    """Клавиатура часовых поясов с красивыми эмоджи как в настройках"""
    from aiogram.types import InlineKeyboardMarkup
    
    kb = InlineKeyboardBuilder()
    
    # Часовые пояса с эмоджи (как в settings.py)
    timezones = [
        ("tzoff:-11:00", "🏝 Midway (GMT-11)"),
        ("tzoff:-10:00", "🌺 Honolulu (GMT-10)"),
        ("tzoff:-09:00", "🐻 Anchorage (GMT-9)"),
        ("tzoff:-08:00", "🌉 Los Angeles (GMT-8)"),
        ("tzoff:-07:00", "🏔 Denver (GMT-7)"),
        ("tzoff:-06:00", "🌽 Chicago (GMT-6)"),
        ("tzoff:-05:00", "🗽 New York (GMT-5)"),
        ("tzoff:-04:00", "🇻🇪 Caracas (GMT-4)"),
        ("tzoff:-03:00", "🇧🇷 São Paulo (GMT-3)"),
        ("tzoff:-02:00", "🐧 South Georgia (GMT-2)"),
        ("tzoff:-01:00", "🇵🇹 Azores (GMT-1)"),
        ("tzoff:+00:00", "🌐 UTC (GMT+0)"),
        ("tzoff:+01:00", "🇫🇷 Paris (GMT+1)"),
        ("tzoff:+02:00", "🇬🇷 Athens (GMT+2)"),
        ("tzoff:+03:00", "🇷🇺 Moscow (GMT+3)"),
        ("tzoff:+04:00", "🇦🇪 Dubai (GMT+4)"),
        ("tzoff:+05:00", "🇵🇰 Karachi (GMT+5)"),
        ("tzoff:+06:00", "🇧🇩 Dhaka (GMT+6)"),
        ("tzoff:+07:00", "🇹🇭 Bangkok (GMT+7)"),
        ("tzoff:+08:00", "🇨🇳 Shanghai (GMT+8)"),
        ("tzoff:+09:00", "🇯🇵 Tokyo (GMT+9)"),
        ("tzoff:+10:00", "🦘 Sydney (GMT+10)"),
        ("tzoff:+11:00", "🏝 Noumea (GMT+11)"),
        ("tzoff:+12:00", "🥝 Auckland (GMT+12)"),
    ]
    
    for callback_data, label in timezones:
        kb.button(text=label, callback_data=callback_data)
    
    kb.adjust(2)  # 2 кнопки в ряд
    return kb.as_markup()

# -------- LANGUAGE TEXTS (6 langs) --------
LANG_MULTILINE = (
    "✨ Which language will the stars speak with you?\n"
    "✨ ¿En qué idioma hablarán las estrellas contigo?\n"
    "✨ In welcher Sprache sprechen die Sterne mit dir?\n"
    "✨ Dalam bahasa apa bintang-bintang akan berbicara denganmu?\n"
    "✨ На каком языке звёзды будут разговаривать с тобой?\n"
    "✨ Em que idioma as estrelas vão falar com você?"
)
LANG_NAME = {
    "en":"English","es":"Español","de":"Deutsch","id":"Indonesian","ru":"Русский","pt":"Português"
}

T = {
"saved.language":{
    "en":"🌍 Language - {lang_name}. Saved.",
    "es":"🌍 Idioma - {lang_name}. Guardado.",
    "de":"🌍 Sprache - {lang_name}. Gespeichert.",
    "id":"🌍 Bahasa - {lang_name}. Disimpan.",
    "ru":"🌍 Язык - {lang_name}. Сохранила.",
    "pt":"🌍 Idioma - {lang_name}. Salvo.",
},
"ask.name":{
    "en":"✨ What's your name? Please type 2–40 characters.",
    "es":"✨ ¿Cómo te llamas? Escribe 2–40 caracteres.",
    "de":"✨ Wie heißt du? Bitte 2–40 Zeichen.",
    "id":"✨ Siapa namamu? Tulis 2–40 karakter.",
    "ru":"✨ Как тебя зовут? Пожалуйста, напиши свое имя (2–40 символов).",
    "pt":"✨ Qual é o seu nome? Escreva 2–40 caracteres.",
},
"saved.name":{
    "en":"💫 {name}, wonderful! Saved your name.",
    "es":"💫 {name}, ¡perfecto! Guardé tu nombre.",
    "de":"💫 {name}, wunderbar! Name gespeichert.",
    "id":"💫 {name}, mantap! Nama tersimpan.",
    "ru":"💫 {name}, великолепно! Имя сохранила.",
    "pt":"💫 {name}, ótimo! Nome salvo.",
},
"ask.consent":{
    "en":"🌌 Make it personal - include birth date, time and place - or keep it general?",
    "es":"🌌 ¿Lo hacemos personal - fecha, hora y lugar de nacimiento - o lo dejamos general?",
    "de":"🌌 Persönlich machen - mit Geburtsdatum, Zeit und Ort - oder allgemein lassen?",
    "id":"🌌 Personalkan - tanggal, jam, tempat lahir - atau umum saja?",
    "ru":"🌌 Сделать гороскоп персональным - учитывать дату, время и место рождения - или оставить общий?",
    "pt":"🌌 Tornar pessoal - data, hora e local de nascimento - ou deixar geral?",
},
"btn.consent.yes":{
    "en":"🔭 Personal",
    "es":"🔭 Personal",
    "de":"🔭 Persönlich",
    "id":"🔭 Personal",
    "ru":"🔭 Персональный",
    "pt":"🔭 Pessoal",
},
"btn.consent.no":{
    "en":"🌠 General",
    "es":"🌠 General",
    "de":"🌠 Allgemein",
    "id":"🌠 Umum",
    "ru":"🌠 Общий",
    "pt":"🌠 Geral",
},
"saved.consent.yes":{
    "en":"🔭 Personal - noted.",
    "es":"🔭 Personal - entendido.",
    "de":"🔭 Persönlich - notiert.",
    "id":"🔭 Personal - dicatat.",
    "ru":"🔭 Персональный - принято.",
    "pt":"🔭 Pessoal - anotado.",
},
"saved.consent.no":{
    "en":"🌠 General - noted.",
    "es":"🌠 General - entendido.",
    "de":"🌠 Allgemein - notiert.",
    "id":"🌠 Umum - dicatat.",
    "ru":"🌠 Общий - принято.",
    "pt":"🌠 Geral - anotado.",
},
"ask.mode":{
    "en":"🔮 🔭 Depth: short by zodiac sign or detailed with date, time and birthplace?",
    "es":"🔮 🔭 Profundidad: breve por signo o detallado con fecha, hora y lugar de nacimiento?",
    "de":"🔮 🔭 Tiefe: kurz nach Sternzeichen oder detailliert mit Datum, Zeit und Geburtsort?",
    "id":"🔮 🔭 Tingkat: singkat (zodiak) atau detail (tanggal, jam, tempat lahir)?",
    "ru":"🔮 🔭 Настроим глубину: коротко по знаку или подробно с датой, временем и местом рождения?",
    "pt":"🔮 🔭 Nível: curto (signo) ou detalhado (data, hora e local)?",
},
"btn.mode.quick":{
    "en":"⚡ Quick - by zodiac sign.",
    "es":"⚡ Rápido - por signo.",
    "de":"⚡ Schnell - nach Sternzeichen.",
    "id":"⚡ Cepat - berdasarkan zodiak.",
    "ru":"⚡ Быстро - по знаку Зодиака.",
    "pt":"⚡ Rápido - por signo.",
},
"btn.mode.deep":{
    "en":"🌙 Precise - by date, time and birthplace.",
    "es":"🌙 Preciso - por fecha, hora y lugar.",
    "de":"🌙 Präzise - nach Datum, Zeit und Ort.",
    "id":"🌙 Tepat - tanggal, jam, tempat lahir.",
    "ru":"🌙 Точно - по дате, времени и месту рождения.",
    "pt":"🌙 Preciso - por data, hora e local.",
},
"saved.mode.quick":{
    "en":"⚡ Quick mode.",
    "es":"⚡ Modo rápido.",
    "de":"⚡ Schnellmodus.",
    "id":"⚡ Mode cepat.",
    "ru":"⚡ Быстрый режим.",
    "pt":"⚡ Modo rápido.",
},
"saved.mode.deep":{
    "en":"🌙 Precise mode. Step by step.",
    "es":"🌙 Modo preciso. Paso a paso.",
    "de":"🌙 Präziser Modus. Schritt für Schritt.",
    "id":"🌙 Mode tepat. Langkah demi langkah.",
    "ru":"🌙 Точный режим. Идём по шагам.",
    "pt":"🌙 Modo preciso. Passo a passo.",
},
"ask.sign":{
    "en":"♈ Tell me your zodiac sign.",
    "es":"♈ Dime tu signo del zodiaco.",
    "de":"♈ Nenne mir dein Sternzeichen.",
    "id":"♈ Sebutkan zodiakmu.",
    "ru":"♈ Подскажи, пожалуйста, свой знак Зодиака.",
    "pt":"♈ Qual é o teu signo?",
},
"saved.sign":{
    "en":"✨ Noted: {symbol} {name}. Saved.",
    "es":"✨ Anotado: {symbol} {name}. Guardado.",
    "de":"✨ Notiert: {symbol} {name}. Gespeichert.",
    "id":"✨ Tersimpan: {symbol} {name}.",
    "ru":"✨ Приняла: {symbol} {name}. Сохранила.",
    "pt":"✨ Anotado: {symbol} {name}. Salvo.",
},
"ask.birth_date":{
    "en":"📅 Enter your birth date (e.g., 21.03.1995 or 1995-03-21).",
    "es":"📅 Escribe tu fecha de nacimiento (p. ej., 21.03.1995 o 1995-03-21).",
    "de":"📅 Gib dein Geburtsdatum ein (z. B. 21.03.1995 oder 1995-03-21).",
    "id":"📅 Masukkan tanggal lahir (mis., 21.03.1995 atau 1995-03-21).",
    "ru":"📅 Введи свою дату рождения (например, 21.03.1995 или 1995-03-21).",
    "pt":"📅 Digite sua data de nascimento (ex.: 21.03.1995 ou 1995-03-21).",
},
"err.date":{
    "en":"⚠️ Couldn't read the date. Try 21.03.1995 or 1995-03-21.",
    "es":"⚠️ No pude leer la fecha. Prueba 21.03.1995 o 1995-03-21.",
    "de":"⚠️ Datum nicht erkannt. Versuche 21.03.1995 oder 1995-03-21.",
    "id":"⚠️ Tanggal tidak terbaca. Coba 21.03.1995 atau 1995-03-21.",
    "ru":"⚠️ Не удалось распознать дату. Пример: 21.03.1995 или 1995-03-21.",
    "pt":"⚠️ Não consegui ler a data. Tente 21.03.1995 ou 1995-03-21.",
},
"saved.birth_date":{
    "en":"📅 Date {date} - saved.",
    "es":"📅 Fecha {date} - guardada.",
    "de":"📅 Datum {date} - gespeichert.",
    "id":"📅 Tanggal {date} - tersimpan.",
    "ru":"📅 Дата {date} - записала.",
    "pt":"📅 Data {date} - salva.",
},
"ask.birth_time":{
    "en":"⏰ Choose or enter your birth time:",
    "es":"⏰ Elige o escribe tu hora de nacimiento:",
    "de":"⏰ Wähle oder gib deine Geburtszeit ein:",
    "id":"⏰ Pilih atau ketik jam lahirmu:",
    "ru":"⏰ Укажи время рождения или выбери вариант:",
    "pt":"⏰ Escolha ou digite sua hora de nascimento:",
},
"saved.bt.exact":{
    "en":"⏰ Exact time {time} - saved.",
    "es":"⏰ Hora exacta {time} - guardada.",
    "de":"⏰ Exakte Zeit {time} - gespeichert.",
    "id":"⏰ Waktu tepat {time} - tersimpan.",
    "ru":"⏰ Точное время {time} - сохранено.",
    "pt":"⏰ Hora exata {time} - salva.",
},
"saved.bt.bucket":{
    "en":"🌗 Approx. period: {bucket} - saved.",
    "es":"🌗 Período aprox.: {bucket} - guardado.",
    "de":"🌗 Ungefähre Zeit: {bucket} - gespeichert.",
    "id":"🌗 Periode kira-kira: {bucket} - tersimpan.",
    "ru":"🌗 Примерный период: {bucket} - записала.",
    "pt":"🌗 Período aprox.: {bucket} - salvo.",
},
"saved.bt.unknown":{
    "en":"🌑 Time unknown - noted.",
    "es":"🌑 Hora desconocida - anotado.",
    "de":"🌑 Zeit unbekannt - notiert.",
    "id":"🌑 Waktu tidak diketahui - dicatat.",
    "ru":"🌑 Не знаем время - отметила.",
    "pt":"🌑 Hora desconhecida - anotado.",
},
"err.time_or_unknown":{
    "en":"⚠️ Type HH:MM or 'don't know'.",
    "es":"⚠️ Escribe HH:MM o «no lo sé».",
    "de":"⚠️ Schreibe HH:MM oder „weiß ich nicht“.",
    "id":"⚠️ Ketik HH:MM atau 'tidak tahu'.",
    "ru":"⚠️ Введи время в формате HH:MM или напиши «не знаю».",
    "pt":"⚠️ Digite HH:MM ou 'não sei'.",
},
"ask.birth_city":{
    "en":"🗺 In which city were you born? Any language is fine.",
    "es":"🗺 ¿En qué ciudad naciste? Puedes escribir en cualquier idioma.",
    "de":"🗺 In welcher Stadt wurdest du geboren? Jede Sprache ist ok.",
    "id":"🗺 Di kota mana kamu lahir? Boleh pakai bahasa apa pun.",
    "ru":"🗺 В каком городе ты родился(лась)? Можно писать на любом языке.",
    "pt":"🗺 Em que cidade você nasceu? Pode escrever em qualquer idioma.",
},
"err.city":{
    "en":"⚠️ Please write a city name (min 2 chars).",
    "es":"⚠️ Escribe el nombre de la ciudad (mín. 2 caracteres).",
    "de":"⚠️ Bitte einen Stadtnamen (mind. 2 Zeichen).",
    "id":"⚠️ Tulis nama kota (min. 2 karakter).",
    "ru":"⚠️ Пожалуйста, укажи город (минимум 2 символа).",
    "pt":"⚠️ Escreva o nome da cidade (mín. 2 caracteres).",
},
"err.city_not_found":{
    "en":"🤔 Hmm, I couldn't find this city. Try again? Example: London, Paris, Moscow",
    "es":"🤔 Hmm, no pude encontrar esta ciudad. ¿Intentas de nuevo? Ejemplo: Londres, París, Moscú",
    "de":"🤔 Hmm, ich konnte diese Stadt nicht finden. Nochmal? Beispiel: London, Paris, Moskau",
    "id":"🤔 Hmm, saya tidak bisa menemukan kota ini. Coba lagi? Contoh: London, Paris, Moskow",
    "ru":"🤔 Хм, я не смогла найти такой город. Попробуй ещё раз? Например: Москва, Санкт-Петербург, Казань",
    "pt":"🤔 Hmm, não consegui encontrar esta cidade. Tenta de novo? Exemplo: Londres, Paris, Moscou",
},
"city_confirm":{
    "en":"🌍 Is this your city?\n\n📍 {full_name}\n\nIf yes, send «yes». If not, write the correct city.",
    "es":"🌍 ¿Es esta tu ciudad?\n\n📍 {full_name}\n\nSi sí, envía «sí». Si no, escribe la ciudad correcta.",
    "de":"🌍 Ist das deine Stadt?\n\n📍 {full_name}\n\nWenn ja, schreibe «ja». Wenn nicht, schreibe die richtige Stadt.",
    "id":"🌍 Apakah ini kotamu?\n\n📍 {full_name}\n\nKalau ya, kirim «ya». Kalau tidak, tulis kota yang benar.",
    "ru":"🌍 Это твой город?\n\n📍 {full_name}\n\nЕсли да, отправь «да». Если нет, напиши правильный город.",
    "pt":"🌍 É esta a tua cidade?\n\n📍 {full_name}\n\nSe sim, envia «sim». Se não, escreve a cidade certa.",
},
"saved.birth_city":{
    "en":"📍 City {city} - saved.",
    "es":"📍 Ciudad {city} - guardada.",
    "de":"📍 Stadt {city} - gespeichert.",
    "id":"📍 Kota {city} - tersimpan.",
    "ru":"📍 Город {city} - сохранила.",
    "pt":"📍 Cidade {city} - salva.",
},
"ask.gender":{
    "en":"👤 🤝 How should we reflect your gender? You may skip.",
    "es":"👤 🤝 ¿Cómo reflejamos tu género? Puedes omitir.",
    "de":"👤 🤝 Wie sollen wir dein Geschlecht berücksichtigen? Du kannst überspringen.",
    "id":"👤 🤝 Bagaimana kami menandai gendermu? Bisa dilewati.",
    "ru":"👤 🤝 Уточни, как корректно отмечать твой гендер. Ты можешь пропустить этот шаг.",
    "pt":"👤 🤝 Como devemos considerar seu gênero? Você pode pular.",
},
"saved.gender":{
    "en":"👤 Gender {gender} - saved.",
    "es":"👤 Género {gender} - guardado.",
    "de":"👤 Geschlecht {gender} - gespeichert.",
    "id":"👤 Gender {gender} - tersimpan.",
    "ru":"👤 Гендер {gender_label} - записала.",
    "pt":"👤 Gênero {gender} - salvo.",
},
"ask.categories":{
    "en":"💌 What topics should we talk about more often? (Multi-select)",
    "es":"💌 ¿Sobre qué temas hablamos más a menudo? (Multi-selección)",
    "de":"💌 Über welche Themen sollen wir öfter sprechen? (Mehrfachauswahl)",
    "id":"💌 Topik apa yang ingin kamu dengar lebih sering? (Bisa pilih banyak)",
    "ru":"💌 О чём звёзды будут говорить с тобой чаще? (Можно выбрать несколько)",
    "pt":"💌 Sobre quais temas falar com mais frequência? (Multi-seleção)",
},
"saved.categories":{
    "en":"📚 Topics saved: {items}. You can change in Settings.",
    "es":"📚 Temas guardados: {items}. Puedes cambiarlos en Ajustes.",
    "de":"📚 Themen gespeichert: {items}. Du kannst es in den Einstellungen ändern.",
    "id":"📚 Topik tersimpan: {items}. Bisa diubah di Pengaturan.",
    "ru":"📚 Темы сохранены: {items}. Можно менять в Настройках.",
    "pt":"📚 Temas salvos: {items}. Você pode alterar em Ajustes.",
},
"ask.timepref":{
    "en":"🕒 When do you prefer to receive messages?",
    "es":"🕒 ¿Cuándo prefieres recibir los mensajes?",
    "de":"🕒 Wann möchtest du die Nachrichten erhalten?",
    "id":"🕒 Kapan kamu ingin menerima pesan?",
    "ru":"🕒 Когда удобнее получать сообщения звёзд?",
    "pt":"🕒 Quando prefere receber as mensagens?",
},
"saved.timepref":{
    "en":"🕒 Time {time} - set.",
    "es":"🕒 Hora {time} - establecida.",
    "de":"🕒 Zeit {time} - gesetzt.",
    "id":"🕒 Waktu {time} - disetel.",
    "ru":"🕒 Время {time} - установила.",
    "pt":"🕒 Horário {time} - definido.",
},
"saved.timepref.free":{
    "en":"📝 Your time {time} - saved.",
    "es":"📝 Tu hora {time} - guardada.",
    "de":"📝 Deine Zeit {time} - gespeichert.",
    "id":"📝 Waktu {time} - tersimpan.",
    "ru":"📝 Приняла твоё время {time}. Сохранила.",
    "pt":"📝 Seu horário {time} - salvo.",
},
"ask.tz":{
    "en":"🌍 Choose your time zone.",
    "es":"🌍 Elige tu zona horaria.",
    "de":"🌍 Wähle deine Zeitzone.",
    "id":"🌍 Pilih zona waktumu.",
    "ru":"🌍 Выбери свой часовой пояс.",
    "pt":"🌍 Escolha seu fuso horário.",
},
"saved.tz":{
    "en":"🗺 Time zone: {tz}. Saved.",
    "es":"🗺 Zona horaria: {tz}. Guardada.",
    "de":"🗺 Zeitzone: {tz}. Gespeichert.",
    "id":"🗺 Zona waktu: {tz}. Tersimpan.",
    "ru":"🗺 Часовой пояс: {tz}. Сохранено.",
    "pt":"🗺 Fuso horário: {tz}. Salvo.",
},
"ask.premium":{
    "en":"👑 Want full access: love, career, compatibility and future?",
    "es":"👑 ¿Quieres acceso completo: amor, carrera, compatibilidad y futuro?",
    "de":"👑 Vollzugang: Liebe, Karriere, Kompatibilität und Zukunft?",
    "id":"👑 Akses penuh: cinta, karier, kecocokan, dan masa depan?",
    "ru":"👑 Хочешь полный доступ: любовь, карьера, совместимость и будущее?",
    "pt":"👑 Acesso completo: amor, carreira, compatibilidade e futuro?",
},
"saved.premium.yes":{
    "en":"✨ Great, I'll tell you about Premium later!",
    "es":"✨ ¡Genial, te hablaré del Premium más tarde!",
    "de":"✨ Super, ich erzähle dir später über Premium!",
    "id":"✨ Bagus, aku akan ceritakan tentang Premium nanti!",
    "ru":"✨ Отлично, я расскажу тебе о Премиуме позже!",
    "pt":"✨ Ótimo, vou te contar sobre o Premium mais tarde!",
},
"saved.premium.no":{
    "en":"💫 Of course, you can always come back to this later.",
    "es":"💫 Por supuesto, siempre puedes volver a esto más tarde.",
    "de":"💫 Natürlich, du kannst jederzeit darauf zurückkommen.",
    "id":"💫 Tentu, kamu bisa kembali ke ini nanti.",
    "ru":"💫 Конечно, к этому всегда можно вернуться позже.",
    "pt":"💫 Claro, você sempre pode voltar a isso mais tarde.",
},
"final.header":{
    "en":"🚀 {name}, perfect! Connection established.\n✨Your cosmic portrait is ready:",
    "es":"🚀 {name}, ¡perfecto! Conexión establecida.\n✨Tu retrato cósmico está listo:",
    "de":"🚀 {name}, perfekt! Verbindung steht.\n✨Dein kosmisches Porträt ist bereit:",
    "id":"🚀 {name}, mantap! Koneksi tersambung.\n✨Potret kosmismu siap:",
    "ru":"🚀 {name}, прекрасно! Соединение со звёздами установлено.\n✨Твой космический портрет готов:",
    "pt":"🚀 {name}, perfeito! Conexão estabelecida.\n✨Seu retrato cósmico está pronto:",
},
}

def S(lg: str, key: str, **kw) -> str:
    lg = (lg or "en").lower()
    d = T.get(key) or {}
    s = d.get(lg) or d.get("en") or ""
    return s.format(**kw)

# -------- helpers --------
def _parse_date(s: str) -> Optional[str]:
    if not s: return None
    s = s.strip()
    m1 = re.fullmatch(r"(\d{2})\.(\d{2})\.(\d{4})", s)
    m2 = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    try:
        if m1: dd, mm, yyyy = map(int, m1.groups())
        elif m2: yyyy, mm, dd = map(int, m2.groups())
        else: return None
        from calendar import monthrange
        if 1<=mm<=12 and 1<=dd<=monthrange(yyyy, mm)[1]:
            return f"{yyyy:04d}-{mm:02d}-{dd:02d}"
    except Exception:
        return None
    return None

def _parse_time_hhmm(s: str) -> Optional[str]:
    m = re.fullmatch(r"([01]?\d|2[0-3]):([0-5]\d)", (s or "").strip())
    if not m: return None
    h, m_ = map(int, m.groups())
    return f"{h:02d}:{m_:02d}"

def _kb_consent(lg: str):
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text=S(lg,"btn.consent.yes"), callback_data="consent:personal"),
          InlineKeyboardButton(text=S(lg,"btn.consent.no"),  callback_data="consent:general"))
    return b.as_markup()

def _kb_mode(lg: str):
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text=S(lg,"btn.mode.quick"), callback_data="mode:quick"))
    b.row(InlineKeyboardButton(text=S(lg,"btn.mode.deep"),  callback_data="mode:deep"))
    return b.as_markup()

def _kb_birth_time(lg: str):
    lg = (lg or "en").lower()
    MAP = {
        "ru": {"morning":"🌅 Утро (05:00–11:59)","day":"☀️ День (12:00–16:59)","evening":"🌇 Вечер (17:00–21:59)","night":"🌙 Ночь (22:00–04:59)","exact":"⌚ Указать точно","unknown":"🫧 Не знаю"},
        "en": {"morning":"🌅 Morning (05:00–11:59)","day":"☀️ Day (12:00–16:59)","evening":"🌇 Evening (17:00–21:59)","night":"🌙 Night (22:00–04:59)","exact":"⌚ Enter exact time","unknown":"🫧 I don’t know"},
        "es": {"morning":"🌅 Mañana (05:00–11:59)","day":"☀️ Día (12:00–16:59)","evening":"🌇 Tarde (17:00–21:59)","night":"🌙 Noche (22:00–04:59)","exact":"⌚ Indicar hora exacta","unknown":"🫧 No lo sé"},
        "de": {"morning":"🌅 Morgen (05:00–11:59)","day":"☀️ Tag (12:00–16:59)","evening":"🌇 Abend (17:00–21:59)","night":"🌙 Nacht (22:00–04:59)","exact":"⌚ Genau eingeben","unknown":"🫧 Weiß ich nicht"},
        "id": {"morning":"🌅 Pagi (05:00–11:59)","day":"☀️ Siang (12:00–16:59)","evening":"🌇 Sore (17:00–21:59)","night":"🌙 Malam (22:00–04:59)","exact":"⌚ Masukkan jam tepat","unknown":"🫧 Tidak tahu"},
        "pt": {"morning":"🌅 Manhã (05:00–11:59)","day":"☀️ Dia (12:00–16:59)","evening":"🌇 Noite (17:00–21:59)","night":"🌙 Madrugada (22:00–04:59)","exact":"⌚ Informar hora exata","unknown":"🫧 Não sei"},
    }
    L = MAP.get(lg, MAP["en"])
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text=L["morning"], callback_data="btime:bucket:morning"),
          InlineKeyboardButton(text=L["day"],     callback_data="btime:bucket:day"))
    b.row(InlineKeyboardButton(text=L["evening"], callback_data="btime:bucket:evening"),
          InlineKeyboardButton(text=L["night"],   callback_data="btime:bucket:night"))
    b.row(InlineKeyboardButton(text=L["exact"],   callback_data="btime:exact"),
          InlineKeyboardButton(text=L["unknown"], callback_data="btime:unknown"))
    return b.as_markup()

def _kb_gender(lg: str):
    labels = {
        "en":("👩 Female","👨 Male","🌈 Non-binary","👥 Doesn’t matter","⏭ Skip"),
        "es":("👩 Femenino","👨 Masculino","🌈 No binario","👥 No importa","⏭ Omitir"),
        "de":("👩 Weiblich","👨 Männlich","🌈 Nichtbinär","👥 Egal","⏭ Überspringen"),
        "id":("👩 Perempuan","👨 Laki-laki","🌈 Non-binary","👥 Tidak penting","⏭ Lewati"),
        "ru":("👩 Женский","👨 Мужской","🌈 Небинарный","👥 Неважно","⏭ Пропустить"),
        "pt":("👩 Feminino","👨 Masculino","🌈 Não binário","👥 Tanto faz","⏭ Pular"),
    }.get((lg or "en").lower(), ("Female","Male","Non-binary","Doesn’t matter","Skip"))
    f,m,nb,any_,skip = labels
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text=f, callback_data="gender:f"),
          InlineKeyboardButton(text=m, callback_data="gender:m"))
    b.row(InlineKeyboardButton(text=nb, callback_data="gender:nb"),
          InlineKeyboardButton(text=any_, callback_data="gender:any"))
    b.row(InlineKeyboardButton(text=skip, callback_data="gender:skip"))
    return b.as_markup()

def _kb_premium_local(lg: str):
    labels = {
        "en":("👑 Sure","⏳ Later"),
        "es":("👑 Claro","⏳ Después"),
        "de":("👑 Klar","⏳ Später"),
        "id":("👑 Tentu","⏳ Nanti"),
        "ru":("👑 Конечно","⏳ Позже"),
        "pt":("👑 Claro","⏳ Depois"),
    }.get((lg or "en").lower(), ("👑 Sure","⏳ Later"))
    yes, later = labels
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text=yes, callback_data="obprem:yes"),
          InlineKeyboardButton(text=later, callback_data="obprem:later"))  # ИСПРАВЛЕНО: убрал дублирование "⏳ " + later
    return b.as_markup()

class OB(StatesGroup):
    LANG = State(); NAME = State(); CONSENT = State(); MODE = State()
    SIGN = State(); BIRTH_DATE = State(); BIRTH_TIME = State(); BIRTH_CITY = State()
    GENDER = State(); CATS = State(); TIMEPREF = State(); TZ = State(); PREMIUM = State()
    FINAL = State()

def _welcome_gif() -> Optional[str]:
    for rel in ("assets/welcome.gif","app/assets/welcome.gif"):
        p = os.path.abspath(rel)
        if os.path.exists(p) and os.path.getsize(p) > 0:
            return p
    return None

# -------- Handlers --------
@router.message(CommandStart())
async def cmd_start(m: Message, state: FSMContext):
    import logging
    # 🔥 КРИТИЧНО: Создаём пользователя в БД
    try:
        await db.upsert_user(
            tg_user_id=m.from_user.id,
            username=m.from_user.username,
            first_name=m.from_user.first_name,
            last_name=m.from_user.last_name
        )
        logging.info(f"[ONBOARDING] /start: created/updated user {m.from_user.id} in DB")
    except Exception as e:
        logging.error(f"[ONBOARDING] /start: FAILED to create user {m.from_user.id}: {e}")
    
    # Сохраняем текущее состояние ДО очистки
    current_state = await state.get_state()
    current_data = await state.get_data()
    
    # Проверяем существующего пользователя
    u = await store.get_or_create(m.from_user.id)
    has_data = bool(u.get("name") or u.get("birth_name") or u.get("zodiac_sign") or u.get("sun_sign"))
    
    # Если пользователь в процессе онбординга ИЛИ уже завершил его
    if current_state or has_data:
        lang = (u.get("lang") or u.get("language") or "en").lower()
        from app.texts import t
        text = t(lang, "restart_prompt")
        
        from aiogram.types import InlineKeyboardButton
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        kb = InlineKeyboardBuilder()
        kb.row(InlineKeyboardButton(text=t(lang, "restart_yes"), callback_data="restart:yes"))
        kb.row(InlineKeyboardButton(text=t(lang, "restart_no"), callback_data="restart:no"))
        
        # Сохраняем предыдущее состояние в data для возможности вернуться
        await state.update_data(prev_state=current_state, prev_data=current_data)
        
        await m.answer(text, reply_markup=kb.as_markup())
        return
    
    # Новый пользователь - начинаем онбординг
    await state.clear()
    gif = _welcome_gif()
    if gif:
        try: await m.answer_animation(FSInputFile(gif))
        except Exception: pass
    await save_to_both(m.from_user.id, lang="en")
    await state.set_state(OB.LANG)
    await m.answer(LANG_MULTILINE, reply_markup=kb_languages())

@router.callback_query(F.data == "restart:yes")
async def restart_yes(cb: CallbackQuery, state: FSMContext):
    """Пользователь хочет начать онбординг заново"""
    # Очищаем все данные пользователя из БД
    try:
        await db.set_birth_name(cb.from_user.id, None)
        await db.set_birth_date(cb.from_user.id, None)
        await db.set_birth_time_exact(cb.from_user.id, None)
        await db.set_birth_time_bucket(cb.from_user.id, None)
        await db.set_birth_city(cb.from_user.id, None)
        await db.set_birth_geo(cb.from_user.id, None, None, None)
        await db.set_gender(cb.from_user.id, None)
        await db.set_categories(cb.from_user.id, "")
        await db.set_delivery_time(cb.from_user.id, "09:00")
        await db.set_user_tz(cb.from_user.id, None)
        await db.set_zodiac_sign(cb.from_user.id, None)
        await db.set_profile_mode(cb.from_user.id, None)
        await db.set_consent(cb.from_user.id, False)
    except Exception as e:
        import logging
        logging.warning(f"[ONBOARDING] Failed to clear DB data: {e}")
    
    # Очищаем store
    try:
        empty_data = {
            "lang": "en", "name": None, "birth_name": None, "birth_date": None,
            "birth_time": None, "birth_time_exact": None, "birth_time_bucket": None,
            "birth_city": None, "birth_place": None, "gender": None,
            "categories": "", "delivery_time": "09:00", "user_tz": None,
            "sun_sign": None, "zodiac_sign": None, "profile_mode": None, "consent": 0
        }
        await store.update(cb.from_user.id, **empty_data)
    except Exception as e:
        import logging
        logging.warning(f"[ONBOARDING] Failed to clear store: {e}")
    
    await state.clear()
    
    # Показываем приветственное видео
    gif = _welcome_gif()
    if gif:
        try: await cb.message.answer_animation(FSInputFile(gif))
        except Exception: pass
    
    # Начинаем онбординг с выбора языка
    await save_to_both(cb.from_user.id, lang="en")
    await state.set_state(OB.LANG)
    await cb.message.answer(LANG_MULTILINE, reply_markup=kb_languages())
    await cb.answer()

@router.callback_query(F.data == "restart:no")
async def restart_no(cb: CallbackQuery, state: FSMContext):
    """Пользователь не хочет начинать заново"""
    # Получаем сохраненное предыдущее состояние
    data = await state.get_data()
    prev_state = data.get("prev_state")
    
    # Если было состояние - значит в процессе онбординга
    if prev_state:
        # Восстанавливаем состояние
        await state.set_state(prev_state)
        # Восстанавливаем данные
        prev_data = data.get("prev_data", {})
        if prev_data:
            await state.update_data(**prev_data)
        
        # Удаляем сообщение с вопросом о рестарте
        try:
            await cb.message.delete()
        except Exception:
            pass
        await cb.answer("✨ Продолжай!")
        return
    
    # Онбординг завершен - возвращаем в главное меню
    await state.clear()
    u = await store.get_or_create(cb.from_user.id)
    lang = (u.get("lang") or u.get("language") or "ru").lower()
    
    try:
        from app.menu import MENU_TEXTS
        from app.keyboards import kb_main_menu
        text = MENU_TEXTS.get(lang, MENU_TEXTS["ru"])
        kb = kb_main_menu(lang)
        await cb.message.edit_text(text, reply_markup=kb)
    except Exception:
        await cb.message.edit_text("🔮 Главное меню")
    
    await cb.answer()

@router.callback_query(OB.LANG, F.data.startswith("lang:"))
async def step_lang(cb: CallbackQuery, state: FSMContext):
    import logging
    code = (cb.data.split(":",1)[1] if cb.data else "en").lower()
    logging.info(f"[ONBOARDING] step_lang: user {cb.from_user.id}, selected language: {code}")
    
    # Сохраняем в store
    await save_to_both(cb.from_user.id, lang=code)
    logging.info(f"[ONBOARDING] step_lang: updated store with lang={code}")
    
    try: await cb.message.edit_reply_markup(reply_markup=None)
    except Exception: pass
    await cb.message.answer(S(code,"saved.language", lang_name=LANG_NAME.get(code, code.upper())))
    await state.set_state(OB.NAME)
    await cb.message.answer(S(code,"ask.name"))
    await cb.answer()

@router.message(OB.NAME, F.text)
async def step_name(m: Message, state: FSMContext):
    u = await store.get_or_create(m.from_user.id)
    lg = (u.get("lang") or "en").lower()
    raw_name = (m.text or "").strip()
    if not (2 <= len(raw_name) <= 40):
        await m.reply(S(lg,"ask.name")); return
    name = raw_name[0].upper() + raw_name[1:] if raw_name else raw_name
    await save_to_both(m.from_user.id, birth_name=name)
    await m.answer(S(lg,"saved.name", name=name))
    await state.set_state(OB.CONSENT)
    await m.answer(S(lg,"ask.consent"), reply_markup=_kb_consent(lg))

@router.callback_query(OB.CONSENT, F.data.startswith("consent:"))
async def step_consent(cb: CallbackQuery, state: FSMContext):
    u = await store.get_or_create(cb.from_user.id); lg = (u.get("lang") or "en").lower()
    val = cb.data.split(":",1)[1]
    try: await cb.message.edit_reply_markup(reply_markup=None)
    except Exception: pass
    await save_to_both(cb.from_user.id, consent=1 if val=="personal" else 0)
    await cb.message.answer(S(lg,"saved.consent.yes" if val=="personal" else "saved.consent.no"))
    await state.set_state(OB.MODE)
    await cb.message.answer(S(lg,"ask.mode"), reply_markup=_kb_mode(lg))
    await cb.answer()

@router.callback_query(OB.MODE, F.data.startswith("mode:"))
async def step_mode(cb: CallbackQuery, state: FSMContext):
    u = await store.get_or_create(cb.from_user.id); lg = (u.get("lang") or "en").lower()
    val = cb.data.split(":",1)[1]
    try: await cb.message.edit_reply_markup(reply_markup=None)
    except Exception: pass
    if val == "quick":
        await save_to_both(cb.from_user.id, profile_mode="quick")
        await cb.message.answer(S(lg,"saved.mode.quick"))
        await state.set_state(OB.SIGN)
        await cb.message.answer(S(lg,"ask.sign"), reply_markup=kb_zodiac(lg))
    else:
        await save_to_both(cb.from_user.id, profile_mode="deep")
        await cb.message.answer(S(lg,"saved.mode.deep"))
        await state.set_state(OB.BIRTH_DATE)
        await cb.message.answer(S(lg,"ask.birth_date"))
    await cb.answer()

@router.callback_query(OB.SIGN, F.data.startswith("sign:"))
async def step_sign(cb: CallbackQuery, state: FSMContext):
    u = await store.get_or_create(cb.from_user.id); lg = (u.get("lang") or "en").lower()
    code = (cb.data.split(":",1)[1] or "").lower()
    symbol = {"aries":"♈","taurus":"♉","gemini":"♊","cancer":"♋","leo":"♌","virgo":"♍","libra":"♎","scorpio":"♏","sagittarius":"♐","capricorn":"♑","aquarius":"♒","pisces":"♓"}.get(code,"")
    await save_to_both(cb.from_user.id, sun_sign=code)
    try: await cb.message.edit_reply_markup(reply_markup=None)
    except Exception: pass
    await cb.message.answer(S(lg,"saved.sign", symbol=symbol, name=label_zodiac(lg, code)))
    await state.set_state(OB.GENDER)
    await cb.message.answer(S(lg,"ask.gender"), reply_markup=_kb_gender(lg))
    await cb.answer()

@router.message(OB.BIRTH_DATE, F.text)
async def step_birth_date(m: Message, state: FSMContext):
    u = await store.get_or_create(m.from_user.id); lg = (u.get("lang") or "en").lower()
    iso = _parse_date(m.text or "")
    if not iso:
        await m.reply(S(lg,"err.date")); return
    await save_to_both(m.from_user.id, birth_date=iso)
    await m.answer(S(lg,"saved.birth_date", date=iso))
    await state.set_state(OB.BIRTH_TIME)
    await m.answer(S(lg,"ask.birth_time"), reply_markup=_kb_birth_time(lg))

@router.callback_query(OB.BIRTH_TIME, F.data.startswith("btime:"))
async def step_birth_time_buttons(cb: CallbackQuery, state: FSMContext):
    u = await store.get_or_create(cb.from_user.id); lg = (u.get("lang") or "en").lower()
    parts = cb.data.split(":")
    try: await cb.message.edit_reply_markup(reply_markup=None)
    except Exception: pass
    if parts[1] == "bucket":
        bucket = parts[2]
        await save_to_both(cb.from_user.id, birth_time_exact=None, birth_time_bucket=bucket)
        BU = {
            "en":{"morning":"Morning","day":"Day","evening":"Evening","night":"Night"},
            "es":{"morning":"Mañana","day":"Día","evening":"Tarde","night":"Noche"},
            "de":{"morning":"Morgen","day":"Tag","evening":"Abend","night":"Nacht"},
            "id":{"morning":"Pagi","day":"Siang","evening":"Sore","night":"Malam"},
            "ru":{"morning":"Утро","day":"День","evening":"Вечер","night":"Ночь"},
            "pt":{"morning":"Manhã","day":"Dia","evening":"Noite","night":"Madrugada"},
        }.get(lg, {})
        await cb.message.answer(S(lg,"saved.bt.bucket", bucket=BU.get(bucket, bucket)))
    elif parts[1] == "exact":
        # короткая подсказка на языке
        hints = {
            "en":"⌚ Send exact time in HH:MM",
            "es":"⌚ Envía la hora exacta en HH:MM",
            "de":"⌚ Sende die genaue Zeit als HH:MM",
            "id":"⌚ Kirim jam tepat dalam HH:MM",
            "ru":"⌚ Отправь точное время в формате HH:MM",
            "pt":"⌚ Envie a hora exata em HH:MM",
        }
        await cb.message.answer(hints.get(lg, hints["en"]))
        await cb.answer(); return
    else:
        await save_to_both(cb.from_user.id, birth_time_exact=None, birth_time_bucket=None)
        await cb.message.answer(S(lg,"saved.bt.unknown"))
    await state.set_state(OB.BIRTH_CITY)
    await cb.message.answer(S(lg,"ask.birth_city"))
    await cb.answer()

@router.message(OB.BIRTH_TIME, F.text)
async def step_birth_time_text(m: Message, state: FSMContext):
    u = await store.get_or_create(m.from_user.id); lg = (u.get("lang") or "en").lower()
    s = (m.text or "").strip().lower()
    if s in {"не знаю","dont know","don't know","no lo sé","ich weiß nicht","tidak tahu","não sei"}:
        await save_to_both(m.from_user.id, birth_time_exact=None, birth_time_bucket=None)
        await m.answer(S(lg,"saved.bt.unknown"))
    else:
        hhmm = _parse_time_hhmm(s)
        if not hhmm:
            await m.reply(S(lg,"err.time_or_unknown")); return
        await save_to_both(m.from_user.id, birth_time_exact=hhmm, birth_time_bucket=None)
        await m.answer(S(lg,"saved.bt.exact", time=hhmm))
    await state.set_state(OB.BIRTH_CITY)
    await m.answer(S(lg,"ask.birth_city"))

# -------- ВАЛИДАЦИЯ ГОРОДА --------
async def validate_city(city_name: str):
    """
    Проверяет существование города через Nominatim (OpenStreetMap).
    Возвращает: (найден: bool, полное_имя: str, lat: float, lon: float, tz: str)
    """
    if not GEOCODER:
        # Если geopy не установлен - принимаем любой город
        return True, city_name, None, None, None
    
    try:
        # Ищем город (city/town/village)
        location = GEOCODER.geocode(
            city_name, 
            exactly_one=True,
            addressdetails=True,
            language="en"
        )
        
        if location:
            # Получаем полное название
            full_name = location.address
            lat = location.latitude
            lon = location.longitude
            
            # Пытаемся получить часовой пояс (не всегда доступен)
            tz = None
            try:
                from timezonefinder import TimezoneFinder
                tf = TimezoneFinder()
                tz = tf.timezone_at(lat=lat, lng=lon)
            except Exception:
                pass
            
            return True, full_name, lat, lon, tz
        
        return False, None, None, None, None
        
    except (GeocoderTimedOut, GeocoderServiceError):
        # Ошибка сервиса - принимаем город
        return True, city_name, None, None, None
    except Exception:
        # Любая другая ошибка - принимаем город
        return True, city_name, None, None, None

@router.message(OB.BIRTH_CITY, F.text)
async def step_birth_city(m: Message, state: FSMContext):
    u = await store.get_or_create(m.from_user.id); lg = (u.get("lang") or "en").lower()
    city = (m.text or "").strip()
    
    # Проверка минимальной длины
    if len(city) < 2:
        await m.reply(S(lg,"err.city")); return
    
    # Валидация города через Nominatim
    is_valid, full_name, lat, lon, tz = await validate_city(city)
    
    if not is_valid:
        # Город не найден
        await m.reply(S(lg,"err.city_not_found"))
        return
    
    # Город найден - сохраняем
    await save_to_both(m.from_user.id, birth_city=full_name or city)
    
    # Сохраняем координаты и часовой пояс если есть
    if lat and lon:
        from app.db import set_birth_geo
        try:
            await set_birth_geo(m.from_user.id, lat, lon, tz)
        except Exception:
            pass
    
    await m.answer(S(lg,"saved.birth_city", city=full_name or city))
    await state.set_state(OB.GENDER)
    await m.answer(S(lg,"ask.gender"), reply_markup=_kb_gender(lg))

@router.callback_query(OB.GENDER, F.data.startswith("gender:"))
async def step_gender(cb: CallbackQuery, state: FSMContext):
    u = await store.get_or_create(cb.from_user.id); lg = (u.get("lang") or "en").lower()
    code = cb.data.split(":",1)[1]
    try: await cb.message.edit_reply_markup(reply_markup=None)
    except Exception: pass
    label = {
        "en":{"f":"Female","m":"Male","nb":"Non-binary","any":"Doesn’t matter","skip":"Skip"},
        "es":{"f":"Femenino","m":"Masculino","nb":"No binario","any":"No importa","skip":"Omitir"},
        "de":{"f":"Weiblich","m":"Männlich","nb":"Nichtbinär","any":"Egal","skip":"Überspringen"},
        "id":{"f":"Perempuan","m":"Laki-laki","nb":"Non-binary","any":"Tidak penting","skip":"Lewati"},
        "ru":{"f":"Женский","m":"Мужской","nb":"Небинарный","any":"Неважно","skip":"Пропустить"},
        "pt":{"f":"Feminino","m":"Masculino","nb":"Não binário","any":"Tanto faz","skip":"Pular"},
    }.get(lg, {}).get(code, code)
    await save_to_both(cb.from_user.id, gender=None if code=="skip" else code)
    if lg=="ru":
        await cb.message.answer(S(lg,"saved.gender", gender_label=label))
    else:
        await cb.message.answer(S(lg,"saved.gender", gender=label))
    existing = set(x.strip() for x in (u.get("categories") or "").split(",") if x.strip())
    await state.update_data(cats_selected=list(existing))
    await state.set_state(OB.CATS)
    await cb.message.answer(S(lg,"ask.categories"), reply_markup=kb_categories(lg, existing))
    await cb.answer()

@router.callback_query(OB.CATS, F.data.startswith("cat:"))
async def categories_toggle(cb: CallbackQuery, state: FSMContext):
    u = await store.get_or_create(cb.from_user.id)
    lg = (u.get("lang") or "en").lower()
    data = await state.get_data()
    chosen: Set[str] = set(data.get("cats_selected") or [])
    if not chosen:
        chosen = set(x.strip() for x in (u.get("categories") or "").split(",") if x.strip())
    v = cb.data.split(":",1)[1]
    valid = {"general","love","career","advice"}
    if v == "all":
        chosen = set(valid)
    elif v == "done":
        await save_to_both(cb.from_user.id, categories=",".join(sorted(chosen)))
        try: await cb.message.edit_reply_markup(reply_markup=None)
        except Exception: pass
        await state.set_state(OB.TIMEPREF)
        await cb.message.answer(S(lg,"ask.timepref"), reply_markup=kb_delivery_time(lg))
        await cb.answer(); return
    else:
        if v in chosen: chosen.remove(v)
        elif v in valid: chosen.add(v)
    # Сохраняем в БД
    await save_to_both(cb.from_user.id, categories=",".join(sorted(chosen)))
    await state.update_data(cats_selected=list(chosen))
    # Обновляем клавиатуру с актуальным состоянием
    try: await cb.message.edit_reply_markup(reply_markup=kb_categories(lg, chosen))
    except Exception: pass
    await cb.answer()

@router.callback_query(OB.TIMEPREF, F.data.startswith("timepref:"))
async def step_timepref(cb: CallbackQuery, state: FSMContext):
    u = await store.get_or_create(cb.from_user.id); lg = (u.get("lang") or "en").lower()
    v = cb.data.split(":",1)[1]
    try: await cb.message.edit_reply_markup(reply_markup=None)
    except Exception: pass
    if v == "morning": hhmm = "07:30"
    elif v == "day":   hhmm = "09:00"
    elif v == "evening": hhmm = "20:00"
    else:
        hints = {"en":"📝 Send time as HH:MM","es":"📝 Envía la hora HH:MM","de":"📝 Sende Zeit HH:MM","id":"📝 Kirim HH:MM","ru":"📝 Отправь своё время в формате HH:MM","pt":"📝 Envie o horário HH:MM"}
        await cb.message.answer(hints.get(lg, hints["en"])); await cb.answer(); return
    await save_to_both(cb.from_user.id, delivery_time=hhmm)
    await cb.message.answer(S(lg,"saved.timepref", time=hhmm))
    await state.set_state(OB.TZ)
    # Используем клавиатуру с эмоджи
    await cb.message.answer(S(lg,"ask.tz"), reply_markup=kb_tz_with_emoji(lg))
    await cb.answer()

@router.message(OB.TIMEPREF, F.text)
async def step_timepref_text(m: Message, state: FSMContext):
    u = await store.get_or_create(m.from_user.id); lg = (u.get("lang") or "en").lower()
    hhmm = _parse_time_hhmm(m.text or "")
    if not hhmm:
        hints = {"en":"⚠️ Use HH:MM","es":"⚠️ Usa HH:MM","de":"⚠️ Nutze HH:MM","id":"⚠️ Gunakan HH:MM","ru":"⚠️ Формат времени HH:MM","pt":"⚠️ Use HH:MM"}
        await m.reply(hints.get(lg, hints["en"])); return
    await save_to_both(m.from_user.id, delivery_time=hhmm)
    await m.answer(S(lg,"saved.timepref.free", time=hhmm))
    await state.set_state(OB.TZ)
    # Используем клавиатуру с эмоджи
    await m.answer(S(lg,"ask.tz"), reply_markup=kb_tz_with_emoji(lg))

@router.callback_query(OB.TZ, F.data.startswith("tz:"))
async def step_tz(cb: CallbackQuery, state: FSMContext):
    u = await store.get_or_create(cb.from_user.id); lg = (u.get("lang") or "en").lower()
    tz = cb.data.split(":",1)[1]
    try: await cb.message.edit_reply_markup(reply_markup=None)
    except Exception: pass
    await save_to_both(cb.from_user.id, user_tz=tz)
    
    # Планируем уведомления после установки времени и часового пояса
    if schedule_for_user:
        try:
            await schedule_for_user(cb.from_user.id)
        except Exception as e:
            print(f"[SCHEDULER] Ошибка при планировании для {cb.from_user.id}: {e}")
    
    await cb.message.answer(S(lg,"saved.tz", tz=tz))
    await state.set_state(OB.PREMIUM)
    await cb.message.answer(S(lg,"ask.premium"), reply_markup=_kb_premium_local(lg))
    await cb.answer()


@router.callback_query(OB.TZ, F.data.startswith("tzoff:"))
async def step_tz_choice(cb: CallbackQuery, state: FSMContext):
    u = await store.get_or_create(cb.from_user.id); lg = (u.get("lang") or "en").lower()
    off = cb.data.split(":",1)[1]
    try: await cb.message.edit_reply_markup(reply_markup=None)
    except Exception: pass
    await save_to_both(cb.from_user.id, user_tz=off)
    
    # Планируем уведомления после установки времени и часового пояса
    if schedule_for_user:
        try:
            await schedule_for_user(cb.from_user.id)
        except Exception as e:
            print(f"[SCHEDULER] Ошибка при планировании для {cb.from_user.id}: {e}")
    
    await cb.message.answer(S(lg,"saved.tz", tz=off))
    await state.set_state(OB.PREMIUM)
    await cb.message.answer(S(lg,"ask.premium"), reply_markup=_kb_premium_local(lg))
    await cb.answer()
@router.message(OB.TZ, F.text)
async def step_tz_text(m: Message, state: FSMContext):
    u = await store.get_or_create(m.from_user.id); lg = (u.get("lang") or "en").lower()
    tz = (m.text or "").strip()
    await save_to_both(m.from_user.id, user_tz=tz)
    
    # Планируем уведомления после установки времени и часового пояса
    if schedule_for_user:
        try:
            await schedule_for_user(m.from_user.id)
        except Exception as e:
            print(f"[SCHEDULER] Ошибка при планировании для {m.from_user.id}: {e}")
    
    await m.answer(S(lg,"saved.tz", tz=tz))
    await state.set_state(OB.PREMIUM)
    await m.answer(S(lg,"ask.premium"), reply_markup=_kb_premium_local(lg))

@router.callback_query(OB.PREMIUM, F.data.startswith("obprem:"))
async def step_premium(cb: CallbackQuery, state: FSMContext):
    u = await store.get_or_create(cb.from_user.id); lg = (u.get("lang") or "en").lower()
    v = cb.data.split(":",1)[1]
    try: await cb.message.edit_reply_markup(reply_markup=None)
    except Exception: pass
    await save_to_both(cb.from_user.id, premium_interest=1 if v=="yes" else 0)
    await cb.message.answer(S(lg,"saved.premium.yes" if v=="yes" else "saved.premium.no"))
    await state.set_state(OB.FINAL)
    await send_portrait(cb.message, cb.from_user.id, lg)

@router.message(OB.PREMIUM)
async def step_premium_skip_text(m: Message, state: FSMContext):
    u = await store.get_or_create(m.from_user.id); lg = (u.get("lang") or "en").lower()
    await save_to_both(m.from_user.id, premium_interest=0)
    await m.answer(S(lg,"saved.premium.no"))
    await state.set_state(OB.FINAL)
    await send_portrait(m, m.from_user.id, lg)


async def send_portrait(msg, uid: int, lg: str):
    import os, asyncio
    from aiogram.types import FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton

    # 1) Отправим короткое видео, если есть
    for rel in ("assets/portrait.mp4", "app/assets/portrait.mp4"):
        try:
            if os.path.exists(rel) and os.path.getsize(rel) > 0:
                await msg.answer_video(FSInputFile(rel))
                break
        except Exception:
            pass

    # 2) Соберём текст портрета для выбранного языка
    u = await store.get_or_create(uid)
    lang = (lg or u.get("lang") or u.get("language") or "en").lower()

    name_fallbacks = {
        "ru": "Друг", "en": "Friend", "de": "Freund",
        "es": "Amigo(a)", "pt": "Amigo(a)", "id": "Teman",
    }
    name = (u.get("name") or u.get("birth_name") or "").strip() or name_fallbacks.get(lang, "Friend")
    header = S(lang, "final.header", name=name)

    body = ""
    try:
        payload = dict(u)
        payload["language"] = lang
        payload.setdefault("zodiac_sign", u.get("sun_sign"))
        payload.setdefault("birth_name",  u.get("name"))

        import logging
        logging.info(f"[ONBOARDING] final_step: user {uid}, lang={lang}, saving to DB")
        
        # Используем единую функцию сохранения языка
        try:
            await save_user_language(uid, lang)
            logging.info(f"[ONBOARDING] final_step: saved lang={lang} via save_user_language successfully")
        except Exception as e:
            logging.error(f"[ONBOARDING] final_step: FAILED to save lang: {e}")

        if asyncio.iscoroutinefunction(build_cosmic_portrait):
            txt = await build_cosmic_portrait(payload, lang)
        else:
            try:
                txt = build_cosmic_portrait(payload, lang)  # сигнатура (u, lang)
            except TypeError:
                txt = build_cosmic_portrait(payload)        # сигнатура (u)
        if txt:
            body = "\n" + str(txt).strip()
    except Exception:
        body = ""

    text = (header + body).strip()

    # 3) Меню под портретом: kb_main_alt -> kb_main_menu -> kb_main -> фоллбэк
    try:
        kb_func = None
        try:
            from app.keyboards import kb_main_alt as kb_func
        except Exception:
            kb_func = None
        if kb_func is None:
            try:
                from app.keyboards import kb_main_menu as kb_func
            except Exception:
                kb_func = None
        if kb_func is None:
            try:
                from app.keyboards import kb_main as kb_func
            except Exception:
                kb_func = None

        if kb_func:
            await msg.answer(text, reply_markup=kb_func(lang))
            return

        # Фоллбэк: две кнопки (Сегодня/Настройки) на нужном языке
        labels = {
            "ru": ("🔮 Сегодня", "⚙️ Настройки"),
            "en": ("🔮 Today", "⚙️ Settings"),
            "de": ("🔮 Heute", "⚙️ Einstellungen"),
            "es": ("🔮 Hoy", "⚙️ Ajustes"),
            "pt": ("🔮 Hoje", "⚙️ Ajustes"),
            "id": ("🔮 Hari ini", "⚙️ Pengaturan"),
        }
        a, b = labels.get(lang, labels["en"])
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=a, callback_data="main:today"),
             InlineKeyboardButton(text=b, callback_data="main:settings")]
        ])
        await msg.answer(text, reply_markup=kb)
    except Exception:
        await msg.answer(text)

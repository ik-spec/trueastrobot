from __future__ import annotations
# -*- coding: utf-8 -*-
from dataclasses import dataclass
from typing import Optional, Tuple, List, Dict
from datetime import datetime, timedelta, timezone
import hashlib

import math
import ephem
from dateutil import tz
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# ====== Пользователь (онбординг) ======
@dataclass
class UserOnboarding:
    user_id: int
    name: str
    language: str  # 'ru'|'en'|'es'|'de'|'pt'|'id'
    timezone: str  # IANA TZ
    zodiac_sign: Optional[str] = None
    birth_date: Optional[str] = None  # 'YYYY-MM-DD'
    birth_time: Optional[str] = None
    birth_place: Optional[str] = None

# ====== Знаки ======
ZODIAC_EMOJI = {
    "Aries": "♈", "Taurus": "♉", "Gemini": "♊", "Cancer": "♋",
    "Leo": "♌", "Virgo": "♍", "Libra": "♎", "Scorpio": "♏",
    "Sagittarius": "♐", "Capricorn": "♑", "Aquarius": "♒", "Pisces": "♓",
}

ZODIAC_I18N: Dict[str, Dict[str, str]] = {
    "en": {"Aries":"Aries","Taurus":"Taurus","Gemini":"Gemini","Cancer":"Cancer","Leo":"Leo","Virgo":"Virgo",
           "Libra":"Libra","Scorpio":"Scorpio","Sagittarius":"Sagittarius","Capricorn":"Capricorn","Aquarius":"Aquarius","Pisces":"Pisces"},
    "es": {"Aries":"Aries","Taurus":"Tauro","Gemini":"Géminis","Cancer":"Cáncer","Leo":"Leo","Virgo":"Virgo",
           "Libra":"Libra","Scorpio":"Escorpio","Sagittarius":"Sagitario","Capricorn":"Capricornio","Aquarius":"Acuario","Pisces":"Piscis"},
    "de": {"Aries":"Widder","Taurus":"Stier","Gemini":"Zwillinge","Cancer":"Krebs","Leo":"Löwe","Virgo":"Jungfrau",
           "Libra":"Waage","Scorpio":"Skorpion","Sagittarius":"Schütze","Capricorn":"Steinbock","Aquarius":"Wassermann","Pisces":"Fische"},
    "pt": {"Aries":"Áries","Taurus":"Touro","Gemini":"Gêmeos","Cancer":"Câncer","Leo":"Leão","Virgo":"Virgem",
           "Libra":"Libra","Scorpio":"Escorpião","Sagittarius":"Sagitário","Capricorn":"Capricórnio","Aquarius":"Aquário","Pisces":"Peixes"},
    "id": {"Aries":"Aries","Taurus":"Taurus","Gemini":"Gemini","Cancer":"Cancer","Leo":"Leo","Virgo":"Virgo",
           "Libra":"Libra","Scorpio":"Scorpio","Sagittarius":"Sagitarius","Capricorn":"Capricorn","Aquarius":"Aquarius","Pisces":"Pisces"},
    "ru": {"Aries":"Овен","Taurus":"Телец","Gemini":"Близнецы","Cancer":"Рак","Leo":"Лев","Virgo":"Дева",
           "Libra":"Весы","Scorpio":"Скорпион","Sagittarius":"Стрелец","Capricorn":"Козерог","Aquarius":"Водолей","Pisces":"Рыбы"},
}

def _i18n_sign(name_en: str, lang: str) -> str:
    return ZODIAC_I18N.get(lang, ZODIAC_I18N["en"]).get(name_en, name_en)

def _emoji(name_en: str) -> str:
    return ZODIAC_EMOJI.get(name_en, "✨")

# RU-падеж «в Деве/во Льве/в Рыбах»
def _ru_in_sign(sign_en: str) -> str:
    m = {
        "Aries":"в Овне","Taurus":"в Тельце","Gemini":"в Близнецах","Cancer":"в Раке",
        "Leo":"во Льве","Virgo":"в Деве","Libra":"в Весах","Scorpio":"в Скорпионе",
        "Sagittarius":"в Стрельце","Capricorn":"в Козероге","Aquarius":"в Водолее","Pisces":"в Рыбах",
    }
    return m.get(sign_en, f"в {_i18n_sign(sign_en,'ru')}")

def _sun_in_text(sign_en: str, lang: str) -> str:
    labels = {"en":"Sun in","es":"Sol en","de":"Sonne in","pt":"Sol em","id":"Matahari di"}
    if lang == "ru": return f"Солнце {_ru_in_sign(sign_en)}"
    return f"{labels.get(lang,'Sun in')} {_i18n_sign(sign_en, lang)}"

def _moon_in_text(sign_en: str, lang: str) -> str:
    labels = {"en":"Moon in","es":"Luna en","de":"Mond in","pt":"Lua em","id":"Bulan di"}
    if lang == "ru": return f"Луна {_ru_in_sign(sign_en)}"
    return f"{labels.get(lang,'Moon in')} {_i18n_sign(sign_en, lang)}"

# Нормализация знака и вычисление по дате
def _canonical_sign(raw: Optional[str]) -> Optional[str]:
    if not raw: return None
    x = str(raw).strip().lower()
    emoji = {"♈":"Aries","♉":"Taurus","♊":"Gemini","♋":"Cancer","♌":"Leo","♍":"Virgo",
             "♎":"Libra","♏":"Scorpio","♐":"Sagittarius","♑":"Capricorn","♒":"Aquarius","♓":"Pisces"}
    if x in emoji: return emoji[x]
    en = {"aries":"Aries","taurus":"Taurus","gemini":"Gemini","cancer":"Cancer","leo":"Leo","virgo":"Virgo",
          "libra":"Libra","scorpio":"Scorpio","sagittarius":"Sagittarius","capricorn":"Capricorn",
          "aquarius":"Aquarius","pisces":"Pisces"}
    if x in en: return en[x]
    ru = {"овен":"Aries","телец":"Taurus","близнецы":"Gemini","рак":"Cancer","лев":"Leo","дева":"Virgo",
          "весы":"Libra","скорпион":"Scorpio","стрелец":"Sagittarius","козерог":"Capricorn",
          "водолей":"Aquarius","рыбы":"Pisces"}
    if x in ru: return ru[x]
    if ":" in x:
        tail = x.split(":",1)[1]
        if tail in en: return en[tail]
        if tail in ru: return ru[tail]
    return None

def _zodiac_from_birth(birth_date: Optional[str]) -> Optional[str]:
    if not birth_date: return None
    try:
        import datetime as _dt
        d = _dt.datetime.strptime(str(birth_date).strip(), "%Y-%m-%d")
    except Exception:
        return None
    m, day = d.month, d.day
    if   (m==3 and day>=21) or (m==4 and day<=19): return "Aries"
    elif (m==4 and day>=20) or (m==5 and day<=20): return "Taurus"
    elif (m==5 and day>=21) or (m==6 and day<=20): return "Gemini"
    elif (m==6 and day>=21) or (m==7 and day<=22): return "Cancer"
    elif (m==7 and day>=23) or (m==8 and day<=22): return "Leo"
    elif (m==8 and day>=23) or (m==9 and day<=22): return "Virgo"
    elif (m==9 and day>=23) or (m==10 and day<=22): return "Libra"
    elif (m==10 and day>=23) or (m==11 and day<=21): return "Scorpio"
    elif (m==11 and day>=22) or (m==12 and day<=21): return "Sagittarius"
    elif (m==12 and day>=22) or (m==1 and day<=19): return "Capricorn"
    elif (m==1 and day>=20) or (m==2 and day<=18): return "Aquarius"
    elif (m==2 and day>=19) or (m==3 and day<=20): return "Pisces"
    return None

# Эклиптический знак тела (12 знаков)
def _zodiac12_of_body(body) -> str:
    eph = ephem.Ecliptic(body)
    lon_deg = float(eph.lon) * 180.0 / math.pi
    idx = int(lon_deg // 30) % 12
    names = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
    return names[idx]

def _get_degree(body) -> int:
    """Получает градус планеты в знаке (0-29)"""
    eph = ephem.Ecliptic(body)
    lon_deg = float(eph.lon) * 180.0 / math.pi
    return int(lon_deg % 30)

def _moon_data(dt_utc: datetime) -> Tuple[float, str, bool]:
    m0 = ephem.Moon(dt_utc)
    illum0 = float(m0.phase)  # 0..100
    moon_sign = _zodiac12_of_body(m0)
    m1 = ephem.Moon(dt_utc + timedelta(days=1))
    is_waxing = float(m1.phase) > illum0
    return illum0, moon_sign, is_waxing

def _sun_sign(dt_utc: datetime) -> str:
    s = ephem.Sun(dt_utc)
    return _zodiac12_of_body(s)

# Управители знаков зодиака
SIGN_RULERS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Pluto",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Uranus", "Pisces": "Neptune"
}

# Стихии знаков
def _element(sign: str) -> str:
    """Возвращает стихию знака: fire, earth, air, water"""
    elements = {
        "Aries": "fire", "Leo": "fire", "Sagittarius": "fire",
        "Taurus": "earth", "Virgo": "earth", "Capricorn": "earth",
        "Gemini": "air", "Libra": "air", "Aquarius": "air",
        "Cancer": "water", "Scorpio": "water", "Pisces": "water",
    }
    return elements.get(sign, "air")

# ====== Генерация уникального контента для каждого дня и пользователя ======
def _generate_daily_seed(user_id: int, date_str: str) -> int:
    """Генерирует seed для псевдослучайной генерации контента на основе user_id и даты"""
    hash_input = f"{user_id}_{date_str}".encode('utf-8')
    hash_digest = hashlib.md5(hash_input).hexdigest()
    return int(hash_digest[:8], 16)

def _select_variant(seed: int, variants: List[str], index: int) -> str:
    """Выбирает вариант из списка на основе seed и индекса"""
    combined_seed = seed + index
    return variants[combined_seed % len(variants)]

# ====== Переводы для нового стиля ======
TRANSLATIONS = {
    "ru": {
        "header": "{day}, {date} — твой день, {name} {emoji}",
        "moon_title": "🌙 Луна",
        "astro_title": "🔭 Астро-расклад",
        "main_title": "🎯 Главное про день",
        "communication_title": "💬 Разговоры и переписки",
        "works_well_title": "✅ Что сегодня зайдёт на отлично",
        "slow_down_title": "⚠️ Где притормозить",
        "astro_fact_title": "💡 Астрофакт дня",
        "best_time_title": "⏰ Лучшее время дня",
        "mantra_title": "🌸 Аффирмация дня",
        "back_button": "⬅️ Назад",
        
        "waning": "убывающая",
        "waxing": "растущая",
        "illumination": "освещённость",
        
        "moon_phase_intro": "{phase}, {illum}% {illumination} — почти полная ещё, но уже разворачивается на спад. Это как когда ты на максимуме сил, но организм уже намекает: эй, может притормозим? Лучшее применение энергии: закрыть то, что висит, доделать недоделанное, вычистить захламленные чаты. Новое лучше отложить — сейчас время завершать, а не запускать.",
        "moon_phase_intro_waxing": "{phase}, {illum}% {illumination} — набирает силу. Энергия растёт, и ты чувствуешь это: больше драйва, желания действовать, запускать новое. Отличное время начинать проекты, знакомиться с людьми, выходить из зоны комфорта.",
        
        "sun_in": "☀️ Солнце {in_sign} ({degree}°)",
        "moon_in": "🌑 Луна {in_sign}",
        
        "ruler_harmony": "⚡ {ruler} (твой управитель!) сегодня в гармонии с Луной",
        "ruler_harmony_desc": "{ruler} — это планета {sign_loc}, твой личный «начальник» в гороскопе. Когда {he_she} дружит с Луной, это даёт озарения, неожиданные удачные решения и вообще ощущение, что ты на коне. Примерно с двух часов дня почувствуешь этот подъём — идеи будут приходить сами, разговоры складываться легко.",
        
        "best_time_range": "Где-то между {start}:00 и {end}:00 — пик продуктивности. В этот момент Луна делает гармоничный аспект к {ruler} (твоему управителю), и это как турбо-режим для тебя, {name}: озарения, быстрые решения, удачные звонки, всё летит. Самые важные дела планируй на эти часы.",
        
        "mantra": "«Я говорю ясно. Меня слышат. Мои действия работают на меня.»",
        
        "aspect_name": "✨ Меркурий делает секстиль к Плутону",
    },
    "en": {
        "header": "{day}, {date} — your day, {name} {emoji}",
        "moon_title": "🌙 Moon",
        "astro_title": "🔭 Astro breakdown",
        "main_title": "🎯 Main vibe of the day",
        "communication_title": "💬 Talks and messages",
        "works_well_title": "✅ What works great today",
        "slow_down_title": "⚠️ Where to slow down",
        "astro_fact_title": "💡 Astro fact of the day",
        "best_time_title": "⏰ Best time of day",
        "mantra_title": "🌸 Daily affirmation",
        "back_button": "⬅️ Back",
        
        "waning": "waning",
        "waxing": "waxing",
        "illumination": "illumination",
        
        "moon_phase_intro": "{phase}, {illum}% {illumination} — almost full still, but already turning to decline. It's like when you're at peak energy but your body hints: hey, maybe slow down? Best use of energy: close what's pending, finish the unfinished, clean up cluttered chats. Better postpone new things — now is time to complete, not to start.",
        "moon_phase_intro_waxing": "{phase}, {illum}% {illumination} — gaining strength. Energy grows, and you feel it: more drive, desire to act, launch new things. Great time to start projects, meet people, leave your comfort zone.",
        
        "sun_in": "☀️ Sun in {in_sign} ({degree}°)",
        "moon_in": "🌑 Moon in {in_sign}",
        
        "ruler_harmony": "⚡ {ruler} (your ruler!) is in harmony with the Moon today",
        "ruler_harmony_desc": "{ruler} is the planet of {sign_loc}, your personal 'boss' in the horoscope. When it befriends the Moon, it brings insights, unexpected good solutions, and generally a feeling that you're on top. Around two in the afternoon you'll feel this lift — ideas will come naturally, conversations flow easily.",
        
        "best_time_range": "Somewhere between {start}:00 and {end}:00 — peak productivity. At this moment the Moon makes a harmonious aspect to {ruler} (your ruler), and it's like turbo mode for you, {name}: insights, quick decisions, lucky calls, everything flies. Plan your most important tasks for these hours.",
        
        "mantra": "\"I speak clearly. I am heard. My actions work for me.\"",
        
        "aspect_name": "✨ Mercury sextile Pluto",
    },
    "es": {
        "header": "{day}, {date} — tu día, {name} {emoji}",
        "moon_title": "🌙 Luna",
        "astro_title": "🔭 Desglose astro",
        "main_title": "🎯 Lo principal del día",
        "communication_title": "💬 Conversaciones y mensajes",
        "works_well_title": "✅ Lo que funciona genial hoy",
        "slow_down_title": "⚠️ Dónde frenar",
        "astro_fact_title": "💡 Dato astro del día",
        "best_time_title": "⏰ Mejor momento del día",
        "mantra_title": "🌸 Afirmación del día",
        "back_button": "⬅️ Atrás",
        
        "waning": "menguante",
        "waxing": "creciente",
        "illumination": "iluminación",
        
        "moon_phase_intro": "{phase}, {illum}% {illumination} — casi llena aún, pero ya girando hacia el declive. Es como cuando estás en plena energía pero tu cuerpo insinúa: oye, ¿tal vez desacelerar? Mejor uso de energía: cerrar lo pendiente, terminar lo inacabado, limpiar chats saturados. Mejor posponer lo nuevo — ahora es momento de completar, no de iniciar.",
        "moon_phase_intro_waxing": "{phase}, {illum}% {illumination} — ganando fuerza. La energía crece y lo sientes: más impulso, ganas de actuar, lanzar cosas nuevas. Gran momento para iniciar proyectos, conocer gente, salir de tu zona de confort.",
        
        "sun_in": "☀️ Sol en {in_sign} ({degree}°)",
        "moon_in": "🌑 Luna en {in_sign}",
        
        "ruler_harmony": "⚡ {ruler} (¡tu regente!) está en armonía con la Luna hoy",
        "ruler_harmony_desc": "{ruler} es el planeta de {sign_loc}, tu 'jefe' personal en el horóscopo. Cuando se hace amigo de la Luna, trae perspicacia, buenas soluciones inesperadas y en general la sensación de que estás arriba. Alrededor de las dos de la tarde sentirás este impulso — las ideas vendrán naturalmente, las conversaciones fluirán fácilmente.",
        
        "best_time_range": "En algún lugar entre las {start}:00 y las {end}:00 — pico de productividad. En este momento la Luna hace un aspecto armonioso con {ruler} (tu regente), y es como modo turbo para ti, {name}: perspicacia, decisiones rápidas, llamadas afortunadas, todo vuela. Planifica tus tareas más importantes para estas horas.",
        
        "mantra": "\"Hablo con claridad. Me escuchan. Mis acciones trabajan para mí.\"",
        
        "aspect_name": "✨ Mercurio sextil Plutón",
    },
    "de": {
        "header": "{day}, {date} — dein Tag, {name} {emoji}",
        "moon_title": "🌙 Mond",
        "astro_title": "🔭 Astro-Überblick",
        "main_title": "🎯 Das Wichtigste über den Tag",
        "communication_title": "💬 Gespräche und Nachrichten",
        "works_well_title": "✅ Was heute gut funktioniert",
        "slow_down_title": "⚠️ Wo bremsen",
        "astro_fact_title": "💡 Astro-Fakt des Tages",
        "best_time_title": "⏰ Beste Tageszeit",
        "mantra_title": "🌸 Tagesaffirmation",
        "back_button": "⬅️ Zurück",
        
        "waning": "abnehmend",
        "waxing": "zunehmend",
        "illumination": "Beleuchtung",
        
        "moon_phase_intro": "{phase}, {illum}% {illumination} — fast noch voll, aber schon im Rückgang. Es ist wie wenn du auf Spitzenenergie bist, aber dein Körper andeutet: hey, vielleicht langsamer? Beste Energienutzung: Offenes schließen, Unvollendetes beenden, überladene Chats aufräumen. Besser Neues verschieben — jetzt ist Zeit zum Abschließen, nicht zum Starten.",
        "moon_phase_intro_waxing": "{phase}, {illum}% {illumination} — gewinnt an Kraft. Energie wächst und du fühlst es: mehr Antrieb, Wunsch zu handeln, Neues zu starten. Tolle Zeit um Projekte zu beginnen, Leute kennenzulernen, die Komfortzone zu verlassen.",
        
        "sun_in": "☀️ Sonne in {in_sign} ({degree}°)",
        "moon_in": "🌑 Mond in {in_sign}",
        
        "ruler_harmony": "⚡ {ruler} (dein Herrscher!) ist heute in Harmonie mit dem Mond",
        "ruler_harmony_desc": "{ruler} ist der Planet von {sign_loc}, dein persönlicher 'Chef' im Horoskop. Wenn er sich mit dem Mond anfreundet, bringt es Einsichten, unerwartete gute Lösungen und generell das Gefühl oben zu sein. Gegen zwei Uhr nachmittags wirst du diesen Aufschwung spüren — Ideen kommen natürlich, Gespräche fließen leicht.",
        
        "best_time_range": "Irgendwo zwischen {start}:00 und {end}:00 — Spitzenproduktivität. In diesem Moment macht der Mond einen harmonischen Aspekt zu {ruler} (deinem Herrscher), und es ist wie Turbomodus für dich, {name}: Einsichten, schnelle Entscheidungen, glückliche Anrufe, alles fliegt. Plane deine wichtigsten Aufgaben für diese Stunden.",
        
        "mantra": "\"Ich spreche klar. Ich werde gehört. Meine Handlungen arbeiten für mich.\"",
        
        "aspect_name": "✨ Merkur Sextil Pluto",
    },
    "pt": {
        "header": "{day}, {date} — seu dia, {name} {emoji}",
        "moon_title": "🌙 Lua",
        "astro_title": "🔭 Panorama astro",
        "main_title": "🎯 O principal do dia",
        "communication_title": "💬 Conversas e mensagens",
        "works_well_title": "✅ O que funciona bem hoje",
        "slow_down_title": "⚠️ Onde desacelerar",
        "astro_fact_title": "💡 Fato astro do dia",
        "best_time_title": "⏰ Melhor horário do dia",
        "mantra_title": "🌸 Afirmação do dia",
        "back_button": "⬅️ Voltar",
        
        "waning": "minguante",
        "waxing": "crescente",
        "illumination": "iluminação",
        
        "moon_phase_intro": "{phase}, {illum}% {illumination} — quase cheia ainda, mas já virando para o declínio. É como quando você está no pico de energia mas seu corpo insinua: ei, talvez desacelerar? Melhor uso de energia: fechar o que está pendente, terminar o inacabado, limpar chats lotados. Melhor adiar o novo — agora é hora de completar, não de começar.",
        "moon_phase_intro_waxing": "{phase}, {illum}% {illumination} — ganhando força. Energia cresce e você sente: mais impulso, desejo de agir, lançar coisas novas. Ótimo momento para começar projetos, conhecer pessoas, sair da zona de conforto.",
        
        "sun_in": "☀️ Sol em {in_sign} ({degree}°)",
        "moon_in": "🌑 Lua em {in_sign}",
        
        "ruler_harmony": "⚡ {ruler} (seu regente!) está em harmonia com a Lua hoje",
        "ruler_harmony_desc": "{ruler} é o planeta de {sign_loc}, seu 'chefe' pessoal no horóscopo. Quando faz amizade com a Lua, traz insights, boas soluções inesperadas e geralmente a sensação de estar por cima. Por volta das duas da tarde você sentirá esse impulso — ideias virão naturalmente, conversas fluirão facilmente.",
        
        "best_time_range": "Em algum lugar entre {start}:00 e {end}:00 — pico de produtividade. Neste momento a Lua faz um aspecto harmonioso com {ruler} (seu regente), e é como modo turbo para você, {name}: insights, decisões rápidas, ligações sortudas, tudo voa. Planeje suas tarefas mais importantes para estas horas.",
        
        "mantra": "\"Eu falo claramente. Sou ouvido. Minhas ações trabalham para mim.\"",
        
        "aspect_name": "✨ Mercúrio sextil Plutão",
    },
    "id": {
        "header": "{day}, {date} — hari Anda, {name} {emoji}",
        "moon_title": "🌙 Bulan",
        "astro_title": "🔭 Rincian astro",
        "main_title": "🎯 Hal utama hari ini",
        "communication_title": "💬 Percakapan dan pesan",
        "works_well_title": "✅ Apa yang berhasil hari ini",
        "slow_down_title": "⚠️ Di mana harus melambat",
        "astro_fact_title": "💡 Fakta astro hari ini",
        "best_time_title": "⏰ Waktu terbaik hari ini",
        "mantra_title": "🌸 Afirmasi harian",
        "back_button": "⬅️ Kembali",
        
        "waning": "menyusut",
        "waxing": "bertambah",
        "illumination": "pencahayaan",
        
        "moon_phase_intro": "{phase}, {illum}% {illumination} — hampir penuh masih, tapi sudah berbelok ke penurunan. Seperti saat Anda di puncak energi tapi tubuh memberi tahu: hei, mungkin perlambat? Penggunaan energi terbaik: tutup yang tertunda, selesaikan yang belum selesai, bersihkan chat yang berantakan. Lebih baik tunda hal baru — sekarang waktunya menyelesaikan, bukan memulai.",
        "moon_phase_intro_waxing": "{phase}, {illum}% {illumination} — bertambah kuat. Energi tumbuh dan Anda merasakannya: lebih banyak dorongan, keinginan untuk bertindak, meluncurkan hal baru. Waktu yang tepat untuk memulai proyek, bertemu orang, keluar dari zona nyaman.",
        
        "sun_in": "☀️ Matahari di {in_sign} ({degree}°)",
        "moon_in": "🌑 Bulan di {in_sign}",
        
        "ruler_harmony": "⚡ {ruler} (penguasa Anda!) berada dalam harmoni dengan Bulan hari ini",
        "ruler_harmony_desc": "{ruler} adalah planet {sign_loc}, 'bos' pribadi Anda dalam horoskop. Ketika berteman dengan Bulan, itu membawa wawasan, solusi baik yang tak terduga, dan umumnya perasaan berada di atas. Sekitar jam dua siang Anda akan merasakan dorongan ini — ide akan datang secara alami, percakapan mengalir dengan mudah.",
        
        "best_time_range": "Di suatu tempat antara {start}:00 dan {end}:00 — puncak produktivitas. Pada saat ini Bulan membuat aspek harmonis dengan {ruler} (penguasa Anda), dan itu seperti mode turbo untuk Anda, {name}: wawasan, keputusan cepat, panggilan beruntung, semuanya terbang. Rencanakan tugas paling penting Anda untuk jam-jam ini.",
        
        "mantra": "\"Saya berbicara dengan jelas. Saya didengar. Tindakan saya bekerja untuk saya.\"",
        
        "aspect_name": "✨ Merkurius sextile Pluto",
    },
}

# Описания Солнца в знаках для всех языков
SUN_DESCRIPTIONS = {
    "ru": {
        "Aries": [
            "Овен про скорость и действие. Сегодня не время думать долго — хочется резать с плеча, идти напролом. Овен даёт драйв, но может сделать резким. Следи за тоном в сообщениях.",
        ],
        "Taurus": [
            "Телец про стабильность и качество. Сегодня хочется делать всё основательно, без спешки. Хороший день для работы с финансами, покупок на долгий срок, наведения порядка в материальных вопросах. Телец не любит суету — ценит надёжность.",
        ],
        "Gemini": [
            "Близнецы про общение и любопытство. Сегодня информация льётся рекой, хочется всё узнать, со всеми поговорить, везде успеть. Отличный день для обучения, знакомств, коротких поездок. Главное — не растерять энергию на сто мелочей.",
        ],
        "Cancer": [
            "Рак про чувства и заботу. Сегодня эмоции ближе к поверхности, интуиция работает сильнее. Хороший день для семейных дел, заботы о близких, создания уюта дома. Рак учит нас слушать своё сердце.",
        ],
        "Leo": [
            "Лев про яркость и щедрость. Сегодня хочется блистать, показывать себя, быть в центре внимания. И это нормально! Лев даёт уверенность в себе, желание творить, вдохновлять других. Не стесняйся быть на виду.",
        ],
        "Virgo": [
            "Дева про детали и пользу. Сегодня энергия идёт на аккуратность, практичность, улучшение процессов. Хороший день навести порядок (реальный или цифровой), оптимизировать рутину, позаботиться о здоровье. Дева любит, когда всё работает как часы.",
        ],
        "Libra": [
            "Весы про баланс и гармонию. Сегодня хочется красоты, приятного общения, справедливости. Хороший день для переговоров, налаживания отношений, эстетических проектов. Весы учат нас искать золотую середину.",
        ],
        "Scorpio": [
            "Скорпион терпеть не может пустой болтовни. Сегодня энергия про честность без соплей и драмы. Хороший день сказать правду (но не в лоб, а по-нормальному), разобрать завал в документах, удалить всё, что лежит с пометкой «потом посмотрю». Если что-то фальшивое или ненужное — оно само себя сегодня выдаст, и ты спокойно это вычеркнешь.",
        ],
        "Sagittarius": [
            "Стрелец даёт энергию движения и открытости. Сегодня хочется свободы, новых впечатлений, может даже спонтанных планов. Отличный день для обучения, путешествий (даже небольших) или просто разговоров с интересными людьми. Не зацикливайся на мелочах — смотри шире.",
        ],
        "Capricorn": [
            "Козерог про структуру и результат. Сегодняшняя энергия помогает строить долгосрочное, планировать серьёзно, доводить до конца. Если есть проект, который требует упорства — самое время. Козерог не любит пустую суету, зато уважает конкретику и ответственность.",
        ],
        "Aquarius": [
            "Водолей про свободу и оригинальность. Сегодня хочется делать по-своему, пробовать необычное, общаться с интересными людьми. Хороший день для нетворкинга, креативных проектов, всего, что выходит за рамки привычного.",
        ],
        "Pisces": [
            "Рыбы про интуицию и сострадание. Сегодня чувства тоньше, границы размыты, интуиция говорит громче логики. Хороший день для творчества, духовных практик, помощи другим. Рыбы учат нас доверять невидимому.",
        ],
    },
    "en": {
        "Aries": ["Aries is about speed and action. Today is not time to think long — want to cut straight, go head-on. Aries gives drive but can make sharp. Watch your tone in messages."],
        "Taurus": ["Taurus is about stability and quality. Today want to do everything thoroughly, without rush. Good day for finances, long-term purchases, organizing material matters. Taurus doesn't like fuss — values reliability."],
        "Gemini": ["Gemini is about communication and curiosity. Today information flows like river, want to learn everything, talk to everyone, be everywhere. Great day for learning, meeting people, short trips. Main thing — don't scatter energy on hundred little things."],
        "Cancer": ["Cancer is about feelings and care. Today emotions closer to surface, intuition works stronger. Good day for family matters, caring for loved ones, creating home coziness. Cancer teaches us to listen to our heart."],
        "Leo": ["Leo is about brightness and generosity. Today want to shine, show yourself, be center of attention. And that's normal! Leo gives confidence, desire to create, inspire others. Don't be shy to be visible."],
        "Virgo": ["Virgo is about details and usefulness. Today energy goes to accuracy, practicality, improving processes. Good day to organize (real or digital), optimize routine, care for health. Virgo loves when everything works like clockwork."],
        "Libra": ["Libra is about balance and harmony. Today want beauty, pleasant communication, fairness. Good day for negotiations, building relationships, aesthetic projects. Libra teaches us to find the golden mean."],
        "Scorpio": ["Scorpio can't stand empty chatter. Today energy is about honesty without drama. Good day to tell truth (but not bluntly, normally), sort document pile, delete everything marked 'look later'. If something fake or unnecessary — it reveals itself today, and you calmly cross it out."],
        "Sagittarius": ["Sagittarius gives energy of movement and openness. Today want freedom, new impressions, maybe even spontaneous plans. Great day for learning, traveling (even small), or just talking with interesting people. Don't fixate on details — look wider."],
        "Capricorn": ["Capricorn is about structure and result. Today's energy helps build long-term, plan seriously, bring to end. If there's project requiring persistence — perfect time. Capricorn doesn't like empty fuss, but respects specifics and responsibility."],
        "Aquarius": ["Aquarius is about freedom and originality. Today want to do your way, try unusual, communicate with interesting people. Good day for networking, creative projects, everything beyond usual."],
        "Pisces": ["Pisces is about intuition and compassion. Today feelings thinner, boundaries blurred, intuition speaks louder than logic. Good day for creativity, spiritual practices, helping others. Pisces teach us to trust the invisible."],
    },
    "es": {
        "Aries": ["Aries es velocidad y acción. Hoy no es momento de pensar mucho — quieres cortar directo, ir de frente. Aries da impulso pero puede hacer brusco. Cuida tu tono en mensajes."],
        "Taurus": ["Tauro es estabilidad y calidad. Hoy quieres hacer todo a fondo, sin prisa. Buen día para finanzas, compras a largo plazo, organizar asuntos materiales. Tauro no le gusta el ajetreo — valora la confiabilidad."],
        "Gemini": ["Géminis es comunicación y curiosidad. Hoy la información fluye como río, quieres aprender todo, hablar con todos, estar en todas partes. Gran día para aprender, conocer gente, viajes cortos. Lo principal — no dispersar energía en cien cositas."],
        "Cancer": ["Cáncer es sentimientos y cuidado. Hoy emociones más cerca de la superficie, intuición trabaja más fuerte. Buen día para asuntos familiares, cuidar seres queridos, crear comodidad en casa. Cáncer nos enseña a escuchar nuestro corazón."],
        "Leo": ["Leo es brillo y generosidad. Hoy quieres brillar, mostrarte, ser centro de atención. ¡Y es normal! Leo da confianza, deseo de crear, inspirar otros. No te avergüences de ser visible."],
        "Virgo": ["Virgo es detalles y utilidad. Hoy energía va a precisión, practicidad, mejorar procesos. Buen día para organizar (real o digital), optimizar rutina, cuidar salud. Virgo ama cuando todo funciona como reloj."],
        "Libra": ["Libra es equilibrio y armonía. Hoy quieres belleza, comunicación agradable, justicia. Buen día para negociaciones, construir relaciones, proyectos estéticos. Libra nos enseña a encontrar el punto medio."],
        "Scorpio": ["Escorpio no soporta charla vacía. Hoy energía es sobre honestidad sin drama. Buen día para decir verdad (pero no bruscamente, normal), ordenar pila de documentos, eliminar todo marcado 'ver después'. Si algo falso o innecesario — se revela hoy, y lo tachas calmadamente."],
        "Sagittarius": ["Sagitario da energía de movimiento y apertura. Hoy quieres libertad, nuevas impresiones, tal vez planes espontáneos. Gran día para aprender, viajar (incluso pequeño), o simplemente hablar con gente interesante. No te fijes en detalles — mira más amplio."],
        "Capricorn": ["Capricornio es estructura y resultado. Energía de hoy ayuda construir a largo plazo, planear seriamente, llevar hasta el final. Si hay proyecto que requiere persistencia — momento perfecto. Capricornio no le gusta ajetreo vacío, pero respeta especificidad y responsabilidad."],
        "Aquarius": ["Acuario es libertad y originalidad. Hoy quieres hacer a tu manera, probar inusual, comunicarte con gente interesante. Buen día para networking, proyectos creativos, todo más allá de lo usual."],
        "Pisces": ["Piscis es intuición y compasión. Hoy sentimientos más sutiles, límites borrosos, intuición habla más fuerte que lógica. Buen día para creatividad, prácticas espirituales, ayudar otros. Piscis nos enseña a confiar en lo invisible."],
    },
    "de": {
        "Aries": ["Widder ist Geschwindigkeit und Aktion. Heute ist keine Zeit lange nachzudenken — will direkt schneiden, frontal gehen. Widder gibt Antrieb aber kann scharf machen. Achte auf deinen Ton in Nachrichten."],
        "Taurus": ["Stier ist Stabilität und Qualität. Heute will alles gründlich machen, ohne Eile. Guter Tag für Finanzen, langfristige Käufe, materielle Angelegenheiten organisieren. Stier mag keine Hektik — schätzt Zuverlässigkeit."],
        "Gemini": ["Zwillinge ist Kommunikation und Neugier. Heute fließt Information wie Fluss, will alles lernen, mit allen reden, überall sein. Toller Tag zum Lernen, Leute kennenlernen, Kurztrips. Hauptsache — Energie nicht auf hundert Kleinigkeiten zerstreuen."],
        "Cancer": ["Krebs ist Gefühle und Fürsorge. Heute Emotionen näher an Oberfläche, Intuition arbeitet stärker. Guter Tag für Familienangelegenheiten, Liebe für Nahestehende, Gemütlichkeit zuhause schaffen. Krebs lehrt uns auf unser Herz zu hören."],
        "Leo": ["Löwe ist Helligkeit und Großzügigkeit. Heute will glänzen, sich zeigen, Mittelpunkt sein. Und das ist normal! Löwe gibt Selbstvertrauen, Wunsch zu erschaffen, andere zu inspirieren. Scheue dich nicht sichtbar zu sein."],
        "Virgo": ["Jungfrau ist Details und Nützlichkeit. Heute geht Energie zu Genauigkeit, Praktikabilität, Prozesse verbessern. Guter Tag zum Organisieren (real oder digital), Routine optimieren, Gesundheit pflegen. Jungfrau liebt wenn alles wie Uhrwerk funktioniert."],
        "Libra": ["Waage ist Balance und Harmonie. Heute will Schönheit, angenehme Kommunikation, Gerechtigkeit. Guter Tag für Verhandlungen, Beziehungen aufbauen, ästhetische Projekte. Waage lehrt uns den goldenen Mittelweg zu finden."],
        "Scorpio": ["Skorpion kann leeres Gerede nicht ausstehen. Heute ist Energie über Ehrlichkeit ohne Drama. Guter Tag um Wahrheit zu sagen (aber nicht frontal, normal), Dokumentenstapel sortieren, alles löschen was 'später ansehen' markiert ist. Wenn etwas falsch oder unnötig — es offenbart sich heute, und du streichst es ruhig durch."],
        "Sagittarius": ["Schütze gibt Energie von Bewegung und Offenheit. Heute will Freiheit, neue Eindrücke, vielleicht sogar spontane Pläne. Toller Tag zum Lernen, Reisen (auch klein), oder einfach mit interessanten Leuten reden. Nicht auf Details fixieren — breiter schauen."],
        "Capricorn": ["Steinbock ist Struktur und Ergebnis. Heutige Energie hilft langfristig bauen, ernsthaft planen, zu Ende bringen. Wenn Projekt Ausdauer erfordert — perfekte Zeit. Steinbock mag keine leere Hektik, aber respektiert Spezifik und Verantwortung."],
        "Aquarius": ["Wassermann ist Freiheit und Originalität. Heute will auf eigene Weise machen, Ungewöhnliches probieren, mit interessanten Leuten kommunizieren. Guter Tag für Networking, kreative Projekte, alles jenseits des Üblichen."],
        "Pisces": ["Fische ist Intuition und Mitgefühl. Heute Gefühle feiner, Grenzen verschwommen, Intuition spricht lauter als Logik. Guter Tag für Kreativität, spirituelle Praktiken, anderen helfen. Fische lehren uns dem Unsichtbaren zu vertrauen."],
    },
    "pt": {
        "Aries": ["Áries é velocidade e ação. Hoje não é momento de pensar muito — quer cortar direto, ir de frente. Áries dá impulso mas pode fazer brusco. Cuida seu tom em mensagens."],
        "Taurus": ["Touro é estabilidade e qualidade. Hoje quer fazer tudo a fundo, sem pressa. Bom dia para finanças, compras a longo prazo, organizar assuntos materiais. Touro não gosta de agitação — valoriza confiabilidade."],
        "Gemini": ["Gêmeos é comunicação e curiosidade. Hoje informação flui como rio, quer aprender tudo, falar com todos, estar em todos lugares. Ótimo dia para aprender, conhecer pessoas, viagens curtas. Principal — não dispersar energia em cem coisinhas."],
        "Cancer": ["Câncer é sentimentos e cuidado. Hoje emoções mais perto da superfície, intuição trabalha mais forte. Bom dia para assuntos familiares, cuidar de entes queridos, criar aconchego em casa. Câncer nos ensina a ouvir nosso coração."],
        "Leo": ["Leão é brilho e generosidade. Hoje quer brilhar, se mostrar, ser centro de atenção. E é normal! Leão dá confiança, desejo de criar, inspirar outros. Não se envergonhe de ser visível."],
        "Virgo": ["Virgem é detalhes e utilidade. Hoje energia vai para precisão, praticidade, melhorar processos. Bom dia para organizar (real ou digital), otimizar rotina, cuidar da saúde. Virgem ama quando tudo funciona como relógio."],
        "Libra": ["Libra é equilíbrio e harmonia. Hoje quer beleza, comunicação agradável, justiça. Bom dia para negociações, construir relacionamentos, projetos estéticos. Libra nos ensina a encontrar o meio termo."],
        "Scorpio": ["Escorpião não suporta conversa vazia. Hoje energia é sobre honestidade sem drama. Bom dia para dizer verdade (mas não bruscamente, normal), ordenar pilha de documentos, eliminar tudo marcado 'ver depois'. Se algo falso ou desnecessário — se revela hoje, e você risca calmamente."],
        "Sagittarius": ["Sagitário dá energia de movimento e abertura. Hoje quer liberdade, novas impressões, talvez até planos espontâneos. Ótimo dia para aprender, viajar (mesmo pequeno), ou simplesmente conversar com pessoas interessantes. Não fixe em detalhes — olhe mais amplo."],
        "Capricorn": ["Capricórnio é estrutura e resultado. Energia de hoje ajuda construir a longo prazo, planejar seriamente, levar até o fim. Se há projeto que requer persistência — momento perfeito. Capricórnio não gosta de agitação vazia, mas respeita especificidade e responsabilidade."],
        "Aquarius": ["Aquário é liberdade e originalidade. Hoje quer fazer do seu jeito, provar incomum, comunicar com pessoas interessantes. Bom dia para networking, projetos criativos, tudo além do usual."],
        "Pisces": ["Peixes é intuição e compaixão. Hoje sentimentos mais sutis, limites borrados, intuição fala mais alto que lógica. Bom dia para criatividade, práticas espirituais, ajudar outros. Peixes nos ensina a confiar no invisível."],
    },
    "id": {
        "Aries": ["Aries adalah kecepatan dan aksi. Hari ini bukan waktu untuk berpikir lama — ingin memotong langsung, pergi frontal. Aries memberi dorongan tapi bisa membuat tajam. Perhatikan nada Anda dalam pesan."],
        "Taurus": ["Taurus adalah stabilitas dan kualitas. Hari ini ingin melakukan semuanya secara menyeluruh, tanpa terburu-buru. Hari yang baik untuk keuangan, pembelian jangka panjang, mengatur masalah material. Taurus tidak suka kerepotan — menghargai keandalan."],
        "Gemini": ["Gemini adalah komunikasi dan rasa ingin tahu. Hari ini informasi mengalir seperti sungai, ingin belajar segalanya, berbicara dengan semua orang, berada di mana-mana. Hari yang bagus untuk belajar, bertemu orang, perjalanan singkat. Yang utama — jangan sebarkan energi pada seratus hal kecil."],
        "Cancer": ["Cancer adalah perasaan dan perhatian. Hari ini emosi lebih dekat ke permukaan, intuisi bekerja lebih kuat. Hari yang baik untuk urusan keluarga, merawat orang yang dicintai, menciptakan kenyamanan di rumah. Cancer mengajarkan kita untuk mendengarkan hati kita."],
        "Leo": ["Leo adalah kecerahan dan kemurahan hati. Hari ini ingin bersinar, menunjukkan diri, menjadi pusat perhatian. Dan itu normal! Leo memberi kepercayaan diri, keinginan untuk menciptakan, menginspirasi orang lain. Jangan malu untuk terlihat."],
        "Virgo": ["Virgo adalah detail dan kegunaan. Hari ini energi pergi ke keakuratan, kepraktisan, meningkatkan proses. Hari yang baik untuk mengatur (nyata atau digital), mengoptimalkan rutinitas, merawat kesehatan. Virgo suka ketika semuanya bekerja seperti jarum jam."],
        "Libra": ["Libra adalah keseimbangan dan harmoni. Hari ini ingin keindahan, komunikasi yang menyenangkan, keadilan. Hari yang baik untuk negosiasi, membangun hubungan, proyek estetika. Libra mengajarkan kita untuk menemukan jalan tengah."],
        "Scorpio": ["Scorpio tidak tahan obrolan kosong. Hari ini energi tentang kejujuran tanpa drama. Hari yang baik untuk mengatakan kebenaran (tapi tidak blak-blakan, normal), menyortir tumpukan dokumen, menghapus semua yang ditandai 'lihat nanti'. Jika sesuatu palsu atau tidak perlu — itu mengungkapkan dirinya hari ini, dan Anda dengan tenang mencoretnya."],
        "Sagittarius": ["Sagitarius memberi energi gerakan dan keterbukaan. Hari ini ingin kebebasan, kesan baru, mungkin bahkan rencana spontan. Hari yang bagus untuk belajar, bepergian (bahkan kecil), atau hanya berbicara dengan orang menarik. Jangan terpaku pada detail — lihat lebih luas."],
        "Capricorn": ["Capricorn adalah struktur dan hasil. Energi hari ini membantu membangun jangka panjang, merencanakan dengan serius, membawa hingga akhir. Jika ada proyek yang membutuhkan ketekunan — waktu yang sempurna. Capricorn tidak suka kerepotan kosong, tapi menghormati spesifik dan tanggung jawab."],
        "Aquarius": ["Aquarius adalah kebebasan dan orisinalitas. Hari ini ingin melakukan dengan cara Anda, mencoba yang tidak biasa, berkomunikasi dengan orang menarik. Hari yang baik untuk networking, proyek kreatif, semua yang melampaui biasa."],
        "Pisces": ["Pisces adalah intuisi dan kasih sayang. Hari ini perasaan lebih halus, batas kabur, intuisi berbicara lebih keras dari logika. Hari yang baik untuk kreativitas, praktik spiritual, membantu orang lain. Pisces mengajarkan kita untuk mempercayai yang tidak terlihat."],
    },
}

# Описания Луны в знаках (полные с двумя абзацами) для всех языков
MOON_DESCRIPTIONS = {
    "ru": {
        "Aries": [
            "Луна в Овне заряжает эмоции энергией и нетерпением. Сегодня хочется всё и сразу, ждать не получается. Это нормально — используй импульс, но старайся не рубить сплеча. Особенно в разговорах: Овен может сказать лишнего в порыве.\n\nЛайфхак на день: почувствовала раздражение — сделай паузу на 5 минут. Овен торопит, но не всё нужно решать прямо сейчас.",
        ],
        "Taurus": [
            "Луна в Тельце успокаивает и заземляет. Сегодня хочется стабильности, комфорта, чего-то материального и приятного. Отличный день для работы с финансами, покупок, наведения порядка. Эмоции устойчивые, не прыгают.\n\nЛайфхак на день: позволь себе качественный отдых и вкусную еду. Это не лень — это восстановление. Телец учит нас слушать тело.",
        ],
        "Gemini": [
            "Твоя голова сегодня как двадцать открытых вкладок в браузере. Идеи летят, мысли скачут, но удержать фокус — задачка. Близнецы обожают информацию, но подают её кусками, а не целиком. Поэтому сегодня нормально чувствовать себя слегка рассеянной — это не ты, это Луна так работает.\n\nЛайфхак на день: открыла чат — закончи в нём дело, потом следующий. Короткие сообщения, факты по пунктам. Так тебя быстрее поймут и согласуют что нужно.",
        ],
        "Cancer": [
            "Луна в Раке — это про чувства и дом. Сегодня хочется уюта, близких людей, может даже побыть наедине с собой. Эмоции сильнее обычного, и это нормально. Не игнорируй их, но и не дай им затопить. Хороший день для заботы о себе и близких.\n\nЛайфхак на день: если чувствуешь перегруз — сделай что-то домашнее и уютное. Чай, плед, любимый сериал. Рак восстанавливается через заботу о себе.",
        ],
        "Leo": [
            "Луна во Льве хочет тепла и признания. Сегодня эмоции яркие, хочется быть на виду, делиться, творить. Отличный день для самовыражения, креативных проектов, всего, где можно показать себя. Лев щедр — дари радость другим.\n\nЛайфхак на день: не бойся быть в центре внимания. Если есть что сказать — скажи. Лев учит нас гордиться собой без ложной скромности.",
        ],
        "Virgo": [
            "Луна в Деве настраивает на детали и порядок. Сегодня хочется всё разложить по полочкам, улучшить, довести до ума. Отличный день для организации, здоровья, всего практичного. Дева может быть критичной — следи, чтобы не придираться к себе и другим.\n\nЛайфхак на день: составь список дел и вычёркивай. Дева любит видимый прогресс. Порядок во внешнем — порядок во внутреннем.",
        ],
        "Libra": [
            "Луна в Весах ищет гармонию и красоту. Сегодня эмоции хотят баланса, приятного общения, эстетики вокруг. Хороший день для отношений, компромиссов, всего, что требует дипломатии. Весы не любят конфликтов — но иногда они нужны.\n\nЛайфхак на день: если что-то не так — скажи мягко, но честно. Весы учат нас находить золотую середину между своими потребностями и чужими.",
        ],
        "Scorpio": [
            "Луна в Скорпионе углубляет всё. Эмоции сильные, интуиция острая, чувствуешь больше, чем видишь. Сегодня легко увидеть скрытое — в людях, ситуациях, в себе. Скорпион не боится темноты — он в ней ищет правду.\n\nЛайфхак на день: если что-то накопилось — позволь себе прожить. Скорпион не про замалчивание, а про трансформацию через честность.",
        ],
        "Sagittarius": [
            "Луна в Стрельце хочет свободы и смысла. Сегодня душа просит простора: новых мест, знаний, людей. Отличный день для обучения, путешествий (даже виртуальных), философских разговоров. Стрелец не любит тесноты — ни внешней, ни внутренней.\n\nЛайфхак на день: дай себе немного приключений. Даже короткая прогулка в новом месте зарядит. Стрелец учит нас смотреть вперёд с оптимизмом.",
        ],
        "Capricorn": [
            "Луна в Козероге сдержанная и серьёзная. Эмоции под контролем, фокус на делах и результатах. Сегодня легче быть дисциплинированной, брать ответственность, делать сложное. Козерог уважает труд — и награждает за него.\n\nЛайфхак на день: если чувствуешь давление — разреши себе маленькую паузу. Даже Козерогу нужен отдых, чтобы дальше идти к цели.",
        ],
        "Aquarius": [
            "Луна в Водолее отстранённая и свободная. Эмоции не захлёстывают, есть пространство для мысли. Сегодня легче видеть ситуацию со стороны, быть объективной. Отличный день для общения с единомышленниками, необычных идей, всего, что выходит за рамки.\n\nЛайфхак на день: если кто-то пытается тебя эмоционально контролировать — сегодня это особенно заметно. Защищай свои границы спокойно, но твёрдо.",
        ],
        "Pisces": [
            "Луна в Рыбах растворяет границы. Эмоции текучие, интуиция сильная, легко чувствовать других. Сегодня мир кажется тоньше и загадочнее. Отличный день для творчества, медитации, помощи, мечтаний. Только не теряй себя в чужих эмоциях.\n\nЛайфхак на день: если чувствуешь слишком много — побудь наедине, восстанови энергию. Не все чужие проблемы — твои. Рыбы учат эмпатии, но и границам.",
        ],
    },
    "en": {
        "Aries": ["Moon in Aries charges emotions with energy and impatience. Today want everything at once, can't wait. That's normal — use impulse but try not to cut rashly. Especially in conversations: Aries can say extra in rush.\n\nLife hack: felt irritation — take 5 minute pause. Aries hurries, but not everything needs solving right now."],
        "Taurus": ["Moon in Taurus calms and grounds. Today want stability, comfort, something material and pleasant. Great day for finances work, shopping, organizing. Emotions steady, not jumping.\n\nLife hack: allow yourself quality rest and tasty food. Not laziness — restoration. Taurus teaches us to listen to body."],
        "Gemini": ["Your head today like twenty open browser tabs. Ideas flying, thoughts jumping, but keeping focus — task. Gemini loves information but serves it in pieces, not whole. So today normal to feel slightly scattered — not you, Moon works this way.\n\nLife hack: opened chat — finish business there, then next. Short messages, facts by points. Faster they'll understand and agree what's needed."],
        "Cancer": ["Moon in Cancer is about feelings and home. Today want coziness, close people, maybe even be alone with yourself. Emotions stronger than usual, and that's normal. Don't ignore them, but don't let them flood. Good day for caring for self and close ones.\n\nLife hack: if feeling overload — do something homey and cozy. Tea, blanket, favorite show. Cancer restores through self-care."],
        "Leo": ["Moon in Leo wants warmth and recognition. Today emotions bright, want to be visible, share, create. Great day for self-expression, creative projects, everything where you can show yourself. Leo is generous — give joy to others.\n\nLife hack: don't fear being center of attention. If have something to say — say it. Leo teaches us to be proud of ourselves without false modesty."],
        "Virgo": ["Moon in Virgo tunes to details and order. Today want to organize everything, improve, bring to mind. Great day for organizing, health, everything practical. Virgo can be critical — watch not to nitpick at self and others.\n\nLife hack: make to-do list and cross out. Virgo loves visible progress. Order in external — order in internal."],
        "Libra": ["Moon in Libra seeks harmony and beauty. Today emotions want balance, pleasant communication, aesthetics around. Good day for relationships, compromises, everything requiring diplomacy. Libra doesn't like conflicts — but sometimes they're needed.\n\nLife hack: if something wrong — say softly but honestly. Libra teaches us to find golden mean between own needs and others'."],
        "Scorpio": ["Moon in Scorpio deepens everything. Emotions strong, intuition sharp, feel more than see. Today easy to see hidden — in people, situations, in self. Scorpio not afraid of darkness — searches truth in it.\n\nLife hack: if something accumulated — allow yourself to live through. Scorpio not about hushing up, but transformation through honesty."],
        "Sagittarius": ["Moon in Sagittarius wants freedom and meaning. Today soul asks for space: new places, knowledge, people. Great day for learning, traveling (even virtual), philosophical talks. Sagittarius doesn't like cramped — neither external nor internal.\n\nLife hack: give yourself bit of adventure. Even short walk in new place will charge. Sagittarius teaches us to look forward with optimism."],
        "Capricorn": ["Moon in Capricorn restrained and serious. Emotions under control, focus on tasks and results. Today easier to be disciplined, take responsibility, do difficult. Capricorn respects work — and rewards for it.\n\nLife hack: if feeling pressure — allow yourself small pause. Even Capricorn needs rest to keep moving to goal."],
        "Aquarius": ["Moon in Aquarius detached and free. Emotions not overwhelming, space for thought. Today easier to see situation from side, be objective. Great day for communication with like-minded, unusual ideas, everything beyond frames.\n\nLife hack: if someone tries to emotionally control you — today especially noticeable. Protect your boundaries calmly but firmly."],
        "Pisces": ["Moon in Pisces dissolves boundaries. Emotions fluid, intuition strong, easy to feel others. Today world seems thinner and more mysterious. Great day for creativity, meditation, helping, dreaming. Just don't lose yourself in others' emotions.\n\nLife hack: if feeling too much — be alone, restore energy. Not all others' problems — yours. Pisces teach empathy, but also boundaries."],
    },
    "es": {
        "Aries": ["Luna en Aries carga emociones con energía e impaciencia. Hoy quieres todo de una vez, no puedes esperar. Es normal — usa impulso pero trata de no cortar imprudentemente. Especialmente en conversaciones: Aries puede decir de más en el apuro.\n\nTruco de vida: sentiste irritación — toma pausa de 5 minutos. Aries apresura, pero no todo necesita resolverse ahora mismo."],
        "Taurus": ["Luna en Tauro calma y ancla. Hoy quieres estabilidad, comodidad, algo material y placentero. Gran día para trabajo con finanzas, compras, organizar. Emociones estables, no saltando.\n\nTruco de vida: permítete descanso de calidad y comida sabrosa. No pereza — restauración. Tauro nos enseña a escuchar al cuerpo."],
        "Gemini": ["Tu cabeza hoy como veinte pestañas abiertas en navegador. Ideas volando, pensamientos saltando, pero mantener enfoque — tarea. Géminis ama información pero la sirve en piezas, no entera. Así que hoy normal sentirse un poco disperso — no tú, Luna trabaja así.\n\nTruco de vida: abriste chat — termina asunto ahí, luego siguiente. Mensajes cortos, hechos por puntos. Más rápido te entenderán y acordarán lo necesario."],
        "Cancer": ["Luna en Cáncer es sobre sentimientos y hogar. Hoy quieres comodidad, gente cercana, tal vez incluso estar solo contigo mismo. Emociones más fuertes de lo usual, y es normal. No las ignores, pero no dejes que inunden. Buen día para cuidar de ti y cercanos.\n\nTruco de vida: si sientes sobrecarga — haz algo casero y acogedor. Té, manta, serie favorita. Cáncer se restaura a través del autocuidado."],
        "Leo": ["Luna en Leo quiere calor y reconocimiento. Hoy emociones brillantes, quieres ser visible, compartir, crear. Gran día para autoexpresión, proyectos creativos, todo donde puedes mostrarte. Leo es generoso — da alegría a otros.\n\nTruco de vida: no temas ser centro de atención. Si tienes algo que decir — dilo. Leo nos enseña a estar orgullosos de nosotros sin falsa modestia."],
        "Virgo": ["Luna en Virgo sintoniza a detalles y orden. Hoy quieres organizar todo, mejorar, llevar a cabo. Gran día para organizar, salud, todo práctico. Virgo puede ser crítico — cuida no ser quisquilloso contigo y otros.\n\nTruco de vida: haz lista de tareas y tacha. Virgo ama progreso visible. Orden en externo — orden en interno."],
        "Libra": ["Luna en Libra busca armonía y belleza. Hoy emociones quieren equilibrio, comunicación agradable, estética alrededor. Buen día para relaciones, compromisos, todo que requiere diplomacia. Libra no le gustan conflictos — pero a veces son necesarios.\n\nTruco de vida: si algo mal — di suavemente pero honestamente. Libra nos enseña a encontrar medio dorado entre propias necesidades y ajenas."],
        "Scorpio": ["Luna en Escorpio profundiza todo. Emociones fuertes, intuición aguda, sientes más de lo que ves. Hoy fácil ver oculto — en gente, situaciones, en ti. Escorpio no teme oscuridad — busca verdad en ella.\n\nTruco de vida: si algo se acumuló — permítete vivir. Escorpio no sobre silenciar, sino transformación a través de honestidad."],
        "Sagittarius": ["Luna en Sagitario quiere libertad y significado. Hoy alma pide espacio: nuevos lugares, conocimiento, gente. Gran día para aprender, viajar (incluso virtual), charlas filosóficas. Sagitario no le gusta estrechez — ni externa ni interna.\n\nTruco de vida: date un poco de aventura. Incluso corto paseo en lugar nuevo cargará. Sagitario nos enseña a mirar adelante con optimismo."],
        "Capricorn": ["Luna en Capricornio contenida y seria. Emociones bajo control, enfoque en tareas y resultados. Hoy más fácil ser disciplinado, tomar responsabilidad, hacer difícil. Capricornio respeta trabajo — y recompensa por él.\n\nTruco de vida: si sientes presión — permítete pequeña pausa. Incluso Capricornio necesita descanso para seguir hacia meta."],
        "Aquarius": ["Luna en Acuario distante y libre. Emociones no abrumadoras, espacio para pensamiento. Hoy más fácil ver situación desde lado, ser objetivo. Gran día para comunicación con afines, ideas inusuales, todo más allá de marcos.\n\nTruco de vida: si alguien intenta controlarte emocionalmente — hoy especialmente notable. Protege tus límites calmadamente pero firmemente."],
        "Pisces": ["Luna en Piscis disuelve límites. Emociones fluidas, intuición fuerte, fácil sentir otros. Hoy mundo parece más fino y misterioso. Gran día para creatividad, meditación, ayudar, soñar. Solo no te pierdas en emociones ajenas.\n\nTruco de vida: si sientes demasiado — estate solo, restaura energía. No todos problemas ajenos — tuyos. Piscis enseñan empatía, pero también límites."],
    },
    "de": {
        "Aries": ["Mond in Widder lädt Emotionen mit Energie und Ungeduld auf. Heute will alles auf einmal, kann nicht warten. Das ist normal — nutze Impuls aber versuche nicht vorschnell zu schneiden. Besonders in Gesprächen: Widder kann Überflüssiges im Eifer sagen.\n\nLebenshack: Irritation gespürt — mache 5 Minuten Pause. Widder drängt, aber nicht alles braucht sofort Lösung."],
        "Taurus": ["Mond in Stier beruhigt und erdet. Heute will Stabilität, Komfort, etwas Materielles und Angenehmes. Toller Tag für Finanzarbeit, Einkaufen, Organisieren. Emotionen stabil, nicht springend.\n\nLebenshack: erlaube dir Qualitätsruhe und leckeres Essen. Nicht Faulheit — Wiederherstellung. Stier lehrt uns auf Körper zu hören."],
        "Gemini": ["Dein Kopf heute wie zwanzig offene Browser-Tabs. Ideen fliegen, Gedanken springen, aber Fokus halten — Aufgabe. Zwillinge lieben Information aber servieren sie in Stücken, nicht ganz. Also heute normal sich etwas zerstreut zu fühlen — nicht du, Mond arbeitet so.\n\nLebenshack: Chat geöffnet — erledige dort Sache, dann nächster. Kurze Nachrichten, Fakten nach Punkten. Schneller verstehen sie und stimmen zu was nötig ist."],
        "Cancer": ["Mond in Krebs ist über Gefühle und Zuhause. Heute will Gemütlichkeit, nahe Menschen, vielleicht sogar allein mit sich sein. Emotionen stärker als üblich, und das ist normal. Nicht ignorieren, aber auch nicht überfluten lassen. Guter Tag für Selbst- und Nahestehende-Pflege.\n\nLebenshack: wenn Überlastung fühlst — mache etwas Häusliches und Gemütliches. Tee, Decke, Lieblingsserie. Krebs stellt durch Selbstpflege wieder her."],
        "Leo": ["Mond in Löwe will Wärme und Anerkennung. Heute Emotionen hell, will sichtbar sein, teilen, erschaffen. Toller Tag für Selbstausdruck, kreative Projekte, alles wo du dich zeigen kannst. Löwe ist großzügig — gib anderen Freude.\n\nLebenshack: fürchte nicht Mittelpunkt zu sein. Wenn etwas zu sagen hast — sag es. Löwe lehrt uns auf uns selbst stolz zu sein ohne falsche Bescheidenheit."],
        "Virgo": ["Mond in Jungfrau stimmt auf Details und Ordnung ein. Heute will alles organisieren, verbessern, zu Ende bringen. Toller Tag für Organisieren, Gesundheit, alles Praktische. Jungfrau kann kritisch sein — achte nicht an sich und anderen herumzunörgeln.\n\nLebenshack: mache To-do-Liste und streiche durch. Jungfrau liebt sichtbaren Fortschritt. Ordnung im Äußeren — Ordnung im Inneren."],
        "Libra": ["Mond in Waage sucht Harmonie und Schönheit. Heute Emotionen wollen Balance, angenehme Kommunikation, Ästhetik rundherum. Guter Tag für Beziehungen, Kompromisse, alles was Diplomatie erfordert. Waage mag keine Konflikte — aber manchmal sind sie nötig.\n\nLebenshack: wenn etwas falsch — sage sanft aber ehrlich. Waage lehrt uns goldenen Mittelweg zwischen eigenen Bedürfnissen und fremden zu finden."],
        "Scorpio": ["Mond in Skorpion vertieft alles. Emotionen stark, Intuition scharf, fühlst mehr als siehst. Heute leicht Verborgenes zu sehen — in Menschen, Situationen, in sich. Skorpion fürchtet Dunkelheit nicht — sucht Wahrheit darin.\n\nLebenshack: wenn sich etwas angesammelt hat — erlaube dir durchzuleben. Skorpion nicht über Vertuschen, sondern Transformation durch Ehrlichkeit."],
        "Sagittarius": ["Mond in Schütze will Freiheit und Bedeutung. Heute Seele bittet um Raum: neue Orte, Wissen, Menschen. Toller Tag zum Lernen, Reisen (auch virtuell), philosophische Gespräche. Schütze mag keine Enge — weder äußere noch innere.\n\nLebenshack: gib dir bisschen Abenteuer. Sogar kurzer Spaziergang an neuem Ort wird aufladen. Schütze lehrt uns mit Optimismus nach vorn zu schauen."],
        "Capricorn": ["Mond in Steinbock zurückhaltend und ernst. Emotionen unter Kontrolle, Fokus auf Aufgaben und Ergebnissen. Heute leichter diszipliniert zu sein, Verantwortung zu übernehmen, Schwieriges zu tun. Steinbock respektiert Arbeit — und belohnt dafür.\n\nLebenshack: wenn Druck fühlst — erlaube dir kleine Pause. Sogar Steinbock braucht Ruhe um weiter zum Ziel zu gehen."],
        "Aquarius": ["Mond in Wassermann distanziert und frei. Emotionen nicht überwältigend, Raum für Gedanken. Heute leichter Situation von Seite zu sehen, objektiv zu sein. Toller Tag für Kommunikation mit Gleichgesinnten, ungewöhnliche Ideen, alles jenseits Rahmen.\n\nLebenshack: wenn jemand versucht dich emotional zu kontrollieren — heute besonders bemerkbar. Schütze deine Grenzen ruhig aber fest."],
        "Pisces": ["Mond in Fische löst Grenzen auf. Emotionen fließend, Intuition stark, leicht andere zu fühlen. Heute Welt scheint feiner und mysteriöser. Toller Tag für Kreativität, Meditation, Helfen, Träumen. Nur verliere dich nicht in fremden Emotionen.\n\nLebenshack: wenn zu viel fühlst — sei allein, stelle Energie wieder her. Nicht alle fremden Probleme — deine. Fische lehren Empathie, aber auch Grenzen."],
    },
    "pt": {
        "Aries": ["Lua em Áries carrega emoções com energia e impaciência. Hoje quer tudo de uma vez, não consegue esperar. É normal — usa impulso mas tenta não cortar imprudentemente. Especialmente em conversas: Áries pode dizer demais na pressa.\n\nTruque de vida: sentiu irritação — faz pausa de 5 minutos. Áries apressa, mas nem tudo precisa resolver agora."],
        "Taurus": ["Lua em Touro acalma e aterra. Hoje quer estabilidade, conforto, algo material e agradável. Ótimo dia para trabalho com finanças, compras, organizar. Emoções estáveis, não pulando.\n\nTruque de vida: permite-te descanso de qualidade e comida saborosa. Não preguiça — restauração. Touro nos ensina a ouvir o corpo."],
        "Gemini": ["Sua cabeça hoje como vinte abas abertas no navegador. Ideias voando, pensamentos pulando, mas manter foco — tarefa. Gêmeos ama informação mas serve em pedaços, não inteiro. Então hoje normal sentir-se um pouco disperso — não você, Lua trabalha assim.\n\nTruque de vida: abriu chat — termina assunto lá, depois próximo. Mensagens curtas, fatos por pontos. Mais rápido vão entender e concordar o necessário."],
        "Cancer": ["Lua em Câncer é sobre sentimentos e lar. Hoje quer aconchego, pessoas próximas, talvez até estar sozinho consigo. Emoções mais fortes que o usual, e é normal. Não ignora, mas também não deixa inundar. Bom dia para cuidar de si e próximos.\n\nTruque de vida: se sente sobrecarga — faz algo caseiro e aconchegante. Chá, cobertor, série favorita. Câncer se restaura através do autocuidado."],
        "Leo": ["Lua em Leão quer calor e reconhecimento. Hoje emoções brilhantes, quer ser visível, compartilhar, criar. Ótimo dia para autoexpressão, projetos criativos, tudo onde pode se mostrar. Leão é generoso — dá alegria aos outros.\n\nTruque de vida: não teme ser centro de atenção. Se tem algo a dizer — diz. Leão nos ensina a ter orgulho de nós sem falsa modéstia."],
        "Virgo": ["Lua em Virgem sintoniza a detalhes e ordem. Hoje quer organizar tudo, melhorar, levar a cabo. Ótimo dia para organizar, saúde, tudo prático. Virgem pode ser crítico — cuida para não ser exigente consigo e outros.\n\nTruque de vida: faz lista de tarefas e risca. Virgem ama progresso visível. Ordem no externo — ordem no interno."],
        "Libra": ["Lua em Libra busca harmonia e beleza. Hoje emoções querem equilíbrio, comunicação agradável, estética ao redor. Bom dia para relacionamentos, compromissos, tudo que requer diplomacia. Libra não gosta de conflitos — mas às vezes são necessários.\n\nTruque de vida: se algo errado — diz suavemente mas honestamente. Libra nos ensina a encontrar meio termo entre próprias necessidades e alheias."],
        "Scorpio": ["Lua em Escorpião aprofunda tudo. Emoções fortes, intuição aguçada, sente mais do que vê. Hoje fácil ver oculto — em pessoas, situações, em si. Escorpião não teme escuridão — busca verdade nela.\n\nTruque de vida: se algo se acumulou — permite-te viver. Escorpião não sobre silenciar, mas transformação através da honestidade."],
        "Sagittarius": ["Lua em Sagitário quer liberdade e significado. Hoje alma pede espaço: novos lugares, conhecimento, pessoas. Ótimo dia para aprender, viajar (mesmo virtual), conversas filosóficas. Sagitário não gosta de aperto — nem externo nem interno.\n\nTruque de vida: dá-te um pouco de aventura. Mesmo curta caminhada em lugar novo vai carregar. Sagitário nos ensina a olhar para frente com otimismo."],
        "Capricorn": ["Lua em Capricórnio contida e séria. Emoções sob controle, foco em tarefas e resultados. Hoje mais fácil ser disciplinado, tomar responsabilidade, fazer difícil. Capricórnio respeita trabalho — e recompensa por ele.\n\nTruque de vida: se sente pressão — permite-te pequena pausa. Mesmo Capricórnio precisa descanso para continuar indo à meta."],
        "Aquarius": ["Lua em Aquário distante e livre. Emoções não avassaladoras, espaço para pensamento. Hoje mais fácil ver situação de lado, ser objetivo. Ótimo dia para comunicação com afins, ideias incomuns, tudo além de molduras.\n\nTruque de vida: se alguém tenta te controlar emocionalmente — hoje especialmente notável. Protege teus limites calmamente mas firmemente."],
        "Pisces": ["Lua em Peixes dissolve limites. Emoções fluidas, intuição forte, fácil sentir outros. Hoje mundo parece mais fino e misterioso. Ótimo dia para criatividade, meditação, ajudar, sonhar. Só não te perde em emoções alheias.\n\nTruque de vida: se sente demais — fica sozinho, restaura energia. Nem todos problemas alheios — teus. Peixes ensinam empatia, mas também limites."],
    },
    "id": {
        "Aries": ["Bulan di Aries mengisi emosi dengan energi dan ketidaksabaran. Hari ini ingin semuanya sekaligus, tidak bisa menunggu. Itu normal — gunakan dorongan tapi coba tidak memotong sembarangan. Terutama dalam percakapan: Aries bisa mengatakan berlebihan dalam tergesa-gesa.\n\nTrik hidup: merasa jengkel — ambil jeda 5 menit. Aries mempercepat, tapi tidak semua perlu diselesaikan sekarang."],
        "Taurus": ["Bulan di Taurus menenangkan dan membumi. Hari ini ingin stabilitas, kenyamanan, sesuatu yang material dan menyenangkan. Hari yang bagus untuk pekerjaan dengan keuangan, belanja, mengatur. Emosi stabil, tidak melompat.\n\nTrik hidup: izinkan diri istirahat berkualitas dan makanan enak. Bukan kemalasan — restorasi. Taurus mengajarkan kita untuk mendengarkan tubuh."],
        "Gemini": ["Kepala Anda hari ini seperti dua puluh tab terbuka di browser. Ide terbang, pikiran melompat, tapi menjaga fokus — tugas. Gemini suka informasi tapi menyajikannya dalam potongan, tidak utuh. Jadi hari ini normal merasa sedikit tersebar — bukan Anda, Bulan bekerja begitu.\n\nTrik hidup: buka chat — selesaikan urusan di sana, lalu berikutnya. Pesan pendek, fakta per poin. Lebih cepat mereka akan mengerti dan menyetujui yang diperlukan."],
        "Cancer": ["Bulan di Cancer adalah tentang perasaan dan rumah. Hari ini ingin kenyamanan, orang dekat, mungkin bahkan sendiri dengan diri sendiri. Emosi lebih kuat dari biasanya, dan itu normal. Jangan abaikan, tapi juga jangan biarkan membanjiri. Hari yang baik untuk merawat diri dan orang dekat.\n\nTrik hidup: jika merasa kelebihan beban — lakukan sesuatu yang rumahan dan nyaman. Teh, selimut, acara favorit. Cancer memulihkan melalui perawatan diri."],
        "Leo": ["Bulan di Leo ingin kehangatan dan pengakuan. Hari ini emosi cerah, ingin terlihat, berbagi, menciptakan. Hari yang bagus untuk ekspresi diri, proyek kreatif, semua di mana Anda bisa menunjukkan diri. Leo murah hati — beri kegembiraan kepada orang lain.\n\nTrik hidup: jangan takut menjadi pusat perhatian. Jika ada yang ingin dikatakan — katakan. Leo mengajarkan kita untuk bangga pada diri sendiri tanpa kerendahan hati palsu."],
        "Virgo": ["Bulan di Virgo menyetel ke detail dan keteraturan. Hari ini ingin mengatur segalanya, meningkatkan, membawa ke pikiran. Hari yang bagus untuk mengatur, kesehatan, semua yang praktis. Virgo bisa kritis — perhatikan agar tidak rewel pada diri sendiri dan orang lain.\n\nTrik hidup: buat daftar tugas dan coret. Virgo suka kemajuan yang terlihat. Keteraturan di luar — keteraturan di dalam."],
        "Libra": ["Bulan di Libra mencari harmoni dan keindahan. Hari ini emosi ingin keseimbangan, komunikasi yang menyenangkan, estetika di sekitar. Hari yang baik untuk hubungan, kompromi, semua yang membutuhkan diplomasi. Libra tidak suka konflik — tapi kadang mereka diperlukan.\n\nTrik hidup: jika ada yang salah — katakan dengan lembut tapi jujur. Libra mengajarkan kita untuk menemukan jalan tengah antara kebutuhan sendiri dan orang lain."],
        "Scorpio": ["Bulan di Scorpio memperdalam segalanya. Emosi kuat, intuisi tajam, merasakan lebih dari yang dilihat. Hari ini mudah melihat yang tersembunyi — pada orang, situasi, pada diri sendiri. Scorpio tidak takut kegelapan — mencari kebenaran di dalamnya.\n\nTrik hidup: jika sesuatu terakumulasi — izinkan diri untuk hidup melalui. Scorpio bukan tentang menutup-nutupi, tapi transformasi melalui kejujuran."],
        "Sagittarius": ["Bulan di Sagitarius ingin kebebasan dan makna. Hari ini jiwa meminta ruang: tempat baru, pengetahuan, orang. Hari yang bagus untuk belajar, bepergian (bahkan virtual), pembicaraan filosofis. Sagitarius tidak suka sempit — baik eksternal maupun internal.\n\nTrik hidup: beri diri sedikit petualangan. Bahkan jalan-jalan singkat di tempat baru akan mengisi. Sagitarius mengajarkan kita untuk melihat ke depan dengan optimisme."],
        "Capricorn": ["Bulan di Capricorn tertahan dan serius. Emosi terkendali, fokus pada tugas dan hasil. Hari ini lebih mudah untuk disiplin, mengambil tanggung jawab, melakukan yang sulit. Capricorn menghormati kerja — dan memberi hadiah untuk itu.\n\nTrik hidup: jika merasa tekanan — izinkan diri jeda kecil. Bahkan Capricorn butuh istirahat untuk terus bergerak ke tujuan."],
        "Aquarius": ["Bulan di Aquarius terpisah dan bebas. Emosi tidak membanjiri, ruang untuk pemikiran. Hari ini lebih mudah melihat situasi dari samping, menjadi objektif. Hari yang bagus untuk komunikasi dengan orang yang sepemikiran, ide yang tidak biasa, semua di luar kerangka.\n\nTrik hidup: jika seseorang mencoba mengendalikan Anda secara emosional — hari ini khususnya terlihat. Lindungi batasan Anda dengan tenang tapi tegas."],
        "Pisces": ["Bulan di Pisces melarutkan batas. Emosi mengalir, intuisi kuat, mudah merasakan orang lain. Hari ini dunia tampak lebih tipis dan misterius. Hari yang bagus untuk kreativitas, meditasi, membantu, bermimpi. Hanya jangan kehilangan diri dalam emosi orang lain.\n\nTrik hidup: jika merasa terlalu banyak — sendirian, pulihkan energi. Tidak semua masalah orang lain — milik Anda. Pisces mengajarkan empati, tapi juga batasan."],
    },
}

# Аспекты и их описания для всех языков
ASPECT_DESCRIPTIONS = {
    "ru": {
        "desc": "Секстиль — это когда две планеты дружат и помогают друг другу. Меркурий отвечает за слова и мысли, Плутон — за глубину и влияние. Вот откуда сегодня это ощущение «я вижу людей насквозь». Твои слова сегодня цепляют за живое, проникают глубоко. Можешь убедить кого угодно, {name}, если говоришь искренне и не давишь. Используй аккуратно — сила есть.",
    },
    "en": {
        "desc": "Sextile is when two planets are friends and help each other. Mercury is about words and thoughts, Pluto — about depth and influence. That's where today's feeling 'I see through people' comes from. Your words today hit deep, penetrate deeply. Can convince anyone, {name}, if you speak sincerely and don't push. Use carefully — there's power.",
    },
    "es": {
        "desc": "Sextil es cuando dos planetas son amigos y se ayudan mutuamente. Mercurio es sobre palabras y pensamientos, Plutón — sobre profundidad e influencia. De ahí viene la sensación de hoy 'veo a través de la gente'. Tus palabras hoy golpean hondo, penetran profundamente. Puedes convencer a cualquiera, {name}, si hablas sinceramente y no presionas. Usa con cuidado — hay poder.",
    },
    "de": {
        "desc": "Sextil ist wenn zwei Planeten Freunde sind und sich gegenseitig helfen. Merkur ist über Worte und Gedanken, Pluto — über Tiefe und Einfluss. Daher kommt das heutige Gefühl 'ich sehe durch Menschen'. Deine Worte heute treffen tief, dringen tief ein. Kannst jeden überzeugen, {name}, wenn du aufrichtig sprichst und nicht drängst. Nutze vorsichtig — da ist Kraft.",
    },
    "pt": {
        "desc": "Sextil é quando dois planetas são amigos e se ajudam mutuamente. Mercúrio é sobre palavras e pensamentos, Plutão — sobre profundidade e influência. Daí vem a sensação de hoje 'vejo através das pessoas'. Suas palavras hoje atingem fundo, penetram profundamente. Pode convencer qualquer um, {name}, se fala sinceramente e não pressiona. Usa com cuidado — há poder.",
    },
    "id": {
        "desc": "Sextile adalah ketika dua planet berteman dan saling membantu. Merkurius tentang kata dan pikiran, Pluto — tentang kedalaman dan pengaruh. Dari sanalah perasaan hari ini 'saya melihat melalui orang' datang. Kata-kata Anda hari ini mengenai dalam, menembus dalam. Bisa meyakinkan siapa saja, {name}, jika Anda berbicara dengan tulus dan tidak mendorong. Gunakan dengan hati-hati — ada kekuatan.",
    },
}

# Главные темы дня (полные варианты) для всех языков
MAIN_THEMES = {
    "ru": [
        "День рабочий, но кайфовый. С утра станет ясно: чтобы получить результат, придётся постараться. И ты к этому готова, {name}. {sign_dat} сегодня везёт с видимостью: тебя замечают не только за результат, но и за то, *как* ты его делаешь. Аккуратные формулировки, ясная логика, внимание к деталям — всё это сегодня считывается и ценится.\n\nЕсть реальный шанс, что кто-то наконец увидит тебя не как «ту девочку, что помогает», а как человека, с которым стоит считаться. Может стать поворотным моментом в отношениях — рабочих или личных.",
    ],
    "en": [
        "Day is working but enjoyable. From morning will be clear: to get result, will have to try. And you're ready for this, {name}. {sign_dat} today lucky with visibility: you're noticed not only for result, but for *how* you do it. Neat formulations, clear logic, attention to details — all this today is read and valued.\n\nThere's real chance someone finally sees you not as 'that girl who helps', but as person to be reckoned with. Can be turning point in relationships — work or personal.",
    ],
    "es": [
        "Día es de trabajo pero disfrutable. Desde la mañana quedará claro: para obtener resultado, habrá que esforzarse. Y estás listo para esto, {name}. {sign_dat} hoy suerte con visibilidad: te notan no solo por resultado, sino por *cómo* lo haces. Formulaciones cuidadosas, lógica clara, atención a detalles — todo esto hoy se lee y se valora.\n\nHay posibilidad real de que alguien finalmente te vea no como 'ese chico que ayuda', sino como persona con quien contar. Puede ser punto de inflexión en relaciones — laborales o personales.",
    ],
    "de": [
        "Tag ist arbeitend aber genießbar. Ab Morgen wird klar: um Ergebnis zu bekommen, wird man sich bemühen müssen. Und du bist bereit dafür, {name}. {sign_dat} heute Glück mit Sichtbarkeit: du wirst nicht nur für Ergebnis bemerkt, sondern für *wie* du es machst. Saubere Formulierungen, klare Logik, Aufmerksamkeit für Details — all das wird heute gelesen und geschätzt.\n\nEs gibt echte Chance dass jemand dich endlich nicht als 'dieses Mädchen das hilft' sieht, sondern als Person mit der zu rechnen ist. Kann Wendepunkt in Beziehungen sein — beruflich oder persönlich.",
    ],
    "pt": [
        "Dia é de trabalho mas agradável. Desde manhã ficará claro: para obter resultado, terá que se esforçar. E você está pronto para isso, {name}. {sign_dat} hoje sorte com visibilidade: você é notado não só pelo resultado, mas por *como* você faz. Formulações cuidadosas, lógica clara, atenção aos detalhes — tudo isso hoje é lido e valorizado.\n\nHá chance real de que alguém finalmente te veja não como 'aquele garoto que ajuda', mas como pessoa a ser levada em conta. Pode ser ponto de virada em relacionamentos — profissionais ou pessoais.",
    ],
    "id": [
        "Hari adalah bekerja tapi menyenangkan. Dari pagi akan jelas: untuk mendapatkan hasil, harus berusaha. Dan Anda siap untuk ini, {name}. {sign_dat} hari ini beruntung dengan visibilitas: Anda diperhatikan tidak hanya untuk hasil, tapi untuk *bagaimana* Anda melakukannya. Formulasi rapi, logika jelas, perhatian pada detail — semua ini hari ini dibaca dan dihargai.\n\nAda peluang nyata bahwa seseorang akhirnya melihat Anda bukan sebagai 'gadis yang membantu', tapi sebagai orang yang patut diperhitungkan. Bisa menjadi titik balik dalam hubungan — pekerjaan atau pribadi.",
    ],
}

# Где притормозить (полные варианты) для всех языков
SLOW_DOWN = {
    "ru": [
        "Не хватайся за всё подряд одновременно, {name}. {moon_adj} Луна провоцирует на «а давайте ещё вот это, и вот то тоже». Но если будешь прыгать между задачами, ничего толком не закроешь. Лучше: взяла одну задачу, довела до точки, потом следующая.\n\nПеред тем как отправить сообщение или документ, перечитай. Сегодня опечатка или забытая правка могут отнять кучу времени на исправления и объяснения.\n\nЕсли тебя просят про что-то, где ты не эксперт или не в теме — вежливо откажись сразу. Не бери на себя чужое, сбережёшь нервы и время.",
    ],
    "en": [
        "Don't grab everything at once, {name}. {moon_adj} Moon provokes to 'let's add this, and that too'. But if you jump between tasks, won't close anything properly. Better: took one task, brought to point, then next.\n\nBefore sending message or document, reread. Today typo or forgotten edit can take lots of time for corrections and explanations.\n\nIf asked about something where you're not expert or not in topic — politely decline right away. Don't take on others', save nerves and time.",
    ],
    "es": [
        "No agarres todo a la vez, {name}. {moon_adj} Luna provoca a 'agreguemos esto, y eso también'. Pero si saltas entre tareas, no cerrarás nada bien. Mejor: tomaste una tarea, llevaste a punto, luego siguiente.\n\nAntes de enviar mensaje o documento, relee. Hoy error tipográfico u edición olvidada pueden tomar mucho tiempo para correcciones y explicaciones.\n\nSi te piden sobre algo donde no eres experto o no estás en tema — declina cortésmente de inmediato. No tomes de otros, ahorrarás nervios y tiempo.",
    ],
    "de": [
        "Greif nicht alles auf einmal, {name}. {moon_adj} Mond provoziert zu 'lass uns das hinzufügen, und das auch'. Aber wenn du zwischen Aufgaben springst, wirst nichts richtig schließen. Besser: eine Aufgabe genommen, zu Punkt gebracht, dann nächste.\n\nBevor Nachricht oder Dokument sendest, lese nochmal. Heute Tippfehler oder vergessene Bearbeitung können viel Zeit für Korrekturen und Erklärungen nehmen.\n\nWenn gefragt über etwas wo du kein Experte bist oder nicht im Thema — lehne höflich sofort ab. Nimm nicht von anderen, spare Nerven und Zeit.",
    ],
    "pt": [
        "Não pegue tudo de uma vez, {name}. {moon_adj} Lua provoca a 'vamos adicionar isso, e aquilo também'. Mas se pular entre tarefas, não vai fechar nada direito. Melhor: pegou uma tarefa, levou a ponto, depois próxima.\n\nAntes de enviar mensagem ou documento, releia. Hoje erro de digitação ou edição esquecida podem tomar muito tempo para correções e explicações.\n\nSe pedido sobre algo onde você não é especialista ou não está no assunto — decline educadamente imediatamente. Não assuma de outros, economizará nervos e tempo.",
    ],
    "id": [
        "Jangan ambil semuanya sekaligus, {name}. {moon_adj} Bulan memprovokasi untuk 'mari tambahkan ini, dan itu juga'. Tapi jika Anda melompat antara tugas, tidak akan menutup apapun dengan benar. Lebih baik: ambil satu tugas, bawa ke titik, lalu berikutnya.\n\nSebelum mengirim pesan atau dokumen, baca ulang. Hari ini kesalahan ketik atau pengeditan yang terlupakan bisa mengambil banyak waktu untuk koreksi dan penjelasan.\n\nJika diminta tentang sesuatu di mana Anda bukan ahli atau tidak dalam topik — tolak dengan sopan segera. Jangan ambil dari orang lain, hemat saraf dan waktu.",
    ],
}

# Дательный падеж знаков (для "Водолеям везёт") для всех языков
SIGN_DATIVE = {
    "ru": {
        "Aries": "Овнам", "Taurus": "Тельцам", "Gemini": "Близнецам", "Cancer": "Ракам",
        "Leo": "Львам", "Virgo": "Девам", "Libra": "Весам", "Scorpio": "Скорпионам",
        "Sagittarius": "Стрельцам", "Capricorn": "Козерогам", "Aquarius": "Водолеям", "Pisces": "Рыбам",
    },
    "en": {
        "Aries": "Aries", "Taurus": "Taurus", "Gemini": "Gemini", "Cancer": "Cancer",
        "Leo": "Leo", "Virgo": "Virgo", "Libra": "Libra", "Scorpio": "Scorpio",
        "Sagittarius": "Sagittarius", "Capricorn": "Capricorn", "Aquarius": "Aquarius", "Pisces": "Pisces",
    },
    "es": {
        "Aries": "Aries", "Taurus": "Tauro", "Gemini": "Géminis", "Cancer": "Cáncer",
        "Leo": "Leo", "Virgo": "Virgo", "Libra": "Libra", "Scorpio": "Escorpio",
        "Sagittarius": "Sagitario", "Capricorn": "Capricornio", "Aquarius": "Acuario", "Pisces": "Piscis",
    },
    "de": {
        "Aries": "Widder", "Taurus": "Stier", "Gemini": "Zwillinge", "Cancer": "Krebs",
        "Leo": "Löwe", "Virgo": "Jungfrau", "Libra": "Waage", "Scorpio": "Skorpion",
        "Sagittarius": "Schütze", "Capricorn": "Steinbock", "Aquarius": "Wassermann", "Pisces": "Fische",
    },
    "pt": {
        "Aries": "Áries", "Taurus": "Touro", "Gemini": "Gêmeos", "Cancer": "Câncer",
        "Leo": "Leão", "Virgo": "Virgem", "Libra": "Libra", "Scorpio": "Escorpião",
        "Sagittarius": "Sagitário", "Capricorn": "Capricórnio", "Aquarius": "Aquário", "Pisces": "Peixes",
    },
    "id": {
        "Aries": "Aries", "Taurus": "Taurus", "Gemini": "Gemini", "Cancer": "Cancer",
        "Leo": "Leo", "Virgo": "Virgo", "Libra": "Libra", "Scorpio": "Scorpio",
        "Sagittarius": "Sagitarius", "Capricorn": "Capricorn", "Aquarius": "Aquarius", "Pisces": "Pisces",
    },
}

# Прилагательные знаков Луны (для "Близнецовская Луна") для всех языков
MOON_ADJECTIVE = {
    "ru": {
        "Aries": "Овновая", "Taurus": "Тельцовая", "Gemini": "Близнецовская", "Cancer": "Раковая",
        "Leo": "Львиная", "Virgo": "Девья", "Libra": "Весовая", "Scorpio": "Скорпионовая",
        "Sagittarius": "Стрельцовая", "Capricorn": "Козероговая", "Aquarius": "Водолейская", "Pisces": "Рыбья",
    },
    "en": {
        "Aries": "Aries", "Taurus": "Taurus", "Gemini": "Gemini", "Cancer": "Cancer",
        "Leo": "Leo", "Virgo": "Virgo", "Libra": "Libra", "Scorpio": "Scorpio",
        "Sagittarius": "Sagittarius", "Capricorn": "Capricorn", "Aquarius": "Aquarius", "Pisces": "Pisces",
    },
    "es": {
        "Aries": "Aries", "Taurus": "Tauro", "Gemini": "Géminis", "Cancer": "Cáncer",
        "Leo": "Leo", "Virgo": "Virgo", "Libra": "Libra", "Scorpio": "Escorpio",
        "Sagittarius": "Sagitario", "Capricorn": "Capricornio", "Aquarius": "Acuario", "Pisces": "Piscis",
    },
    "de": {
        "Aries": "Widder", "Taurus": "Stier", "Gemini": "Zwillinge", "Cancer": "Krebs",
        "Leo": "Löwe", "Virgo": "Jungfrau", "Libra": "Waage", "Scorpio": "Skorpion",
        "Sagittarius": "Schütze", "Capricorn": "Steinbock", "Aquarius": "Wassermann", "Pisces": "Fische",
    },
    "pt": {
        "Aries": "Áries", "Taurus": "Touro", "Gemini": "Gêmeos", "Cancer": "Câncer",
        "Leo": "Leão", "Virgo": "Virgem", "Libra": "Libra", "Scorpio": "Escorpião",
        "Sagittarius": "Sagitário", "Capricorn": "Capricórnio", "Aquarius": "Aquário", "Pisces": "Peixes",
    },
    "id": {
        "Aries": "Aries", "Taurus": "Taurus", "Gemini": "Gemini", "Cancer": "Cancer",
        "Leo": "Leo", "Virgo": "Virgo", "Libra": "Libra", "Scorpio": "Scorpio",
        "Sagittarius": "Sagitarius", "Capricorn": "Capricorn", "Aquarius": "Aquarius", "Pisces": "Pisces",
    },
}

def _fmt_date_local(dt_local, tz_str: str, lang: str) -> str:
    """Форматирует дату по локали"""
    months_ru = ["","января","февраля","марта","апреля","мая","июня","июля","августа","сентября","октября","ноября","декабря"]
    months_en = ["","January","February","March","April","May","June","July","August","September","October","November","December"]
    months_es = ["","enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"]
    months_de = ["","Januar","Februar","März","April","Mai","Juni","Juli","August","September","Oktober","November","Dezember"]
    months_pt = ["","janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"]
    months_id = ["","Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]
    
    if lang == "ru":
        return f"{dt_local.day:02d}.{dt_local.month:02d}.{dt_local.year}"
    elif lang == "es":
        return f"{dt_local.day} de {months_es[dt_local.month]}"
    elif lang == "de":
        return f"{dt_local.day}. {months_de[dt_local.month]}"
    elif lang == "pt":
        return f"{dt_local.day} de {months_pt[dt_local.month]}"
    elif lang == "id":
        return f"{dt_local.day} {months_id[dt_local.month]}"
    else:
        return f"{months_en[dt_local.month]} {dt_local.day}"

def _weekday_local(dt_local, tz_str: str, lang: str) -> str:
    """Возвращает день недели"""
    days_ru = ["Понедельник","Вторник","Среда","Четверг","Пятница","Суббота","Воскресенье"]
    days_en = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    days_es = ["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"]
    days_de = ["Montag","Dienstag","Mittwoch","Donnerstag","Freitag","Samstag","Sonntag"]
    days_pt = ["Segunda-feira","Terça-feira","Quarta-feira","Quinta-feira","Sexta-feira","Sábado","Domingo"]
    days_id = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
    
    wd = dt_local.weekday()
    if lang == "ru": return days_ru[wd]
    elif lang == "es": return days_es[wd]
    elif lang == "de": return days_de[wd]
    elif lang == "pt": return days_pt[wd]
    elif lang == "id": return days_id[wd]
    else: return days_en[wd]

async def _build_user(user_id: int, name: str) -> UserOnboarding:
    """Загружает данные пользователя из БД"""
    try:
        from app.db import get_user
        from app.lang_utils import get_user_language
        
        db_user = await get_user(user_id)
        language = await get_user_language(user_id)
        
        if db_user:
            return UserOnboarding(
                user_id=user_id,
                name=db_user.get("birth_name") or name,
                language=language,
                timezone=db_user.get("user_tz") or db_user.get("birth_tz") or "UTC",
                zodiac_sign=db_user.get("zodiac_sign") or "Aquarius",
                birth_date=db_user.get("birth_date") or "1990-01-01",
            )
    except Exception as e:
        import logging
        logging.error(f"[HOROSCOPE] Failed to load user {user_id} from DB: {e}")
    
    try:
        from app.lang_utils import get_user_language
        language = await get_user_language(user_id)
    except Exception:
        language = "en"
    
    return UserOnboarding(
        user_id=user_id,
        name=name,
        language=language,
        timezone="UTC",
        zodiac_sign="Aquarius",
        birth_date="1990-01-01",
    )

def render_today_horoscope(user: UserOnboarding, now_utc: datetime) -> Tuple[str, InlineKeyboardMarkup]:
    """
    Генерирует персонализированный гороскоп дня в полном формате.
    Основной текст ~3500-4000 символов, дополнительные разделы доступны по кнопкам.
    """
    lang = user.language if user.language in TRANSLATIONS else "en"
    T = TRANSLATIONS[lang]
    
    # Определяем знак пользователя
    user_sign = _canonical_sign(user.zodiac_sign) or _zodiac_from_birth(user.birth_date) or "Aquarius"
    sym = _emoji(user_sign)
    sign_loc = _i18n_sign(user_sign, lang)
    
    # Локальное время
    tzinfo = tz.gettz(user.timezone or "UTC")
    local_now = now_utc.astimezone(tzinfo)
    date_str = local_now.strftime("%Y-%m-%d")
    
    # Генерируем seed для уникальности
    seed = _generate_daily_seed(user.user_id, date_str)
    
    # Астрономические данные
    illum, moon_sign, waxing = _moon_data(now_utc)
    sun_sign = _sun_sign(now_utc)
    sun_degree = _get_degree(ephem.Sun(now_utc))
    
    # Управитель знака пользователя
    ruler = SIGN_RULERS.get(user_sign, "Uranus")
    
    lines = []
    
    # === ЗАГОЛОВОК ===
    day_name = _weekday_local(local_now, user.timezone, lang)
    date_formatted = _fmt_date_local(local_now, user.timezone, lang)
    
    header = T["header"].format(day=day_name, date=date_formatted, name=user.name, emoji=sym)
    lines.append(f"{header}")
    lines.append("")
    
    # === ЛУНА ===
    lines.append(T["moon_title"])
    
    phase_key = "moon_phase_intro_waxing" if waxing else "moon_phase_intro"
    phase_text = T.get(phase_key, "")
    if phase_text:
        phase_name = T["waxing"] if waxing else T["waning"]
        illumination_word = T["illumination"]
        moon_intro = phase_text.format(phase=phase_name.capitalize(), illum=illum, illumination=illumination_word)
        lines.append(moon_intro)
    
    lines.append("")
    
    # === АСТРО-РАСКЛАД ===
    lines.append(T["astro_title"])
    
    # Солнце
    if lang == "ru":
        sun_in_sign = _ru_in_sign(sun_sign)
        lines.append(f"☀️ Солнце {sun_in_sign} ({sun_degree}°)")
    else:
        lines.append(T["sun_in"].format(in_sign=_i18n_sign(sun_sign, lang), degree=sun_degree))
    
    # Описание Солнца
    if lang in SUN_DESCRIPTIONS and sun_sign in SUN_DESCRIPTIONS[lang]:
        sun_desc = _select_variant(seed, SUN_DESCRIPTIONS[lang][sun_sign], 0)
        lines.append(sun_desc)
    
    lines.append("")
    
    # Луна в знаке
    if lang == "ru":
        moon_in_sign = _ru_in_sign(moon_sign)
        lines.append(f"🌑 Луна {moon_in_sign}")
    else:
        lines.append(T["moon_in"].format(in_sign=_i18n_sign(moon_sign, lang)))
    
    # Описание Луны (с двумя абзацами)
    if lang in MOON_DESCRIPTIONS and moon_sign in MOON_DESCRIPTIONS[lang]:
        moon_desc = _select_variant(seed, MOON_DESCRIPTIONS[lang][moon_sign], 1)
        lines.append(moon_desc)
    
    lines.append("")
    
    # Аспект дня (Меркурий-Плутон)
    lines.append(T["aspect_name"])
    if lang in ASPECT_DESCRIPTIONS:
        aspect_desc = ASPECT_DESCRIPTIONS[lang]["desc"].format(name=user.name)
        lines.append(aspect_desc)
    
    lines.append("")
    
    # Управитель знака с ярким эмодзи
    ruler_he_she = 'он' if ruler in ['Mars','Jupiter','Saturn','Uranus','Neptune','Pluto'] else 'она'
    if lang == "ru":
        lines.append(T["ruler_harmony"].format(ruler=ruler))
        ruler_desc = T["ruler_harmony_desc"].format(ruler=ruler, sign_loc=sign_loc, he_she=ruler_he_she)
        lines.append(ruler_desc)
    else:
        lines.append(T["ruler_harmony"].format(ruler=ruler))
        ruler_desc = T["ruler_harmony_desc"].format(ruler=ruler, sign_loc=sign_loc, he_she="it")
        lines.append(ruler_desc)
    
    lines.append("")
    
    # === ГЛАВНОЕ ПРО ДЕНЬ ===
    lines.append(T["main_title"])
    
    if lang in MAIN_THEMES:
        sign_dative = SIGN_DATIVE.get(lang, {}).get(user_sign, sign_loc)
        main_theme = _select_variant(seed, MAIN_THEMES[lang], 2)
        main_theme = main_theme.format(name=user.name, sign_dat=sign_dative)
        lines.append(main_theme)
    
    lines.append("")
    
    # === ГДЕ ПРИТОРМОЗИТЬ ===
    lines.append(T["slow_down_title"])
    
    if lang in SLOW_DOWN:
        moon_adj = MOON_ADJECTIVE.get(lang, {}).get(moon_sign, "")
        slow_down = _select_variant(seed, SLOW_DOWN[lang], 3)
        slow_down = slow_down.format(name=user.name, moon_adj=moon_adj)
        lines.append(slow_down)
    
    lines.append("")
    
    # === ЛУЧШЕЕ ВРЕМЯ ДНЯ ===
    lines.append(T["best_time_title"])
    
    best_start = 14
    best_end = 17
    
    if "best_time_range" in T:
        # Краткая форма имени для неформальности (только для русского)
        name_short = user.name.split()[0] if user.name else user.name
        if lang == "ru" and name_short and name_short.endswith('а'):
            name_vocative = name_short[:-1]  # Уменьшительное имя (Ирина -> Ирин)
        else:
            name_vocative = name_short
        
        best_time_text = T["best_time_range"].format(start=best_start, end=best_end, ruler=ruler, name=name_vocative)
        lines.append(best_time_text)
    
    lines.append("")
    
    # === АФФИРМАЦИЯ ДНЯ ===
    lines.append(T["mantra_title"])
    lines.append(T["mantra"])
    
    text = "\n".join(lines)
    
    # Клавиатура
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=T["back_button"], callback_data="main:menu")]
    ])
    
    return text, kb

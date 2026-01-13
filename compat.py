# -*- coding: utf-8 -*-
from __future__ import annotations
import hashlib, re, logging
from datetime import datetime
from typing import Optional

try:
    from app.i18n import t as _t
except Exception:
    _t = None

LANGS = ("ru","en","de","es","pt","id")
def _pick_lang(code: str) -> str:
    c = (code or "").split("-")[0].lower()
    return c if c in LANGS else "ru"

MENU_LABELS = {
    "today":   {"ru":"📅 Сегодня","en":"📅 Today","de":"📅 Heute","es":"📅 Hoy","pt":"📅 Hoje","id":"📅 Hari ini"},
    "week":    {"ru":"📆 Неделя","en":"📆 Week","de":"📆 Woche","es":"📆 Semana","pt":"📆 Semana","id":"📆 Minggu"},
    "month":   {"ru":"🗓 Месяц","en":"🗓 Month","de":"🗓 Monat","es":"🗓 Mes","pt":"🗓 Mês","id":"🗓 Bulan"},
    "compat":  {"ru":"💞 Совместимость","en":"💞 Compatibility","de":"💞 Kompatibilität","es":"💞 Compatibilidad","pt":"💞 Compatibilidade","id":"💞 Kecocokan"},
    "settings":{"ru":"⚙️ Настройки","en":"⚙️ Settings","de":"⚙️ Einstellungen","es":"⚙️ Ajustes","pt":"⚙️ Configurações","id":"⚙️ Pengaturan"},
    "premium": {"ru":"⭐️ Премиум","en":"⭐️ Premium","de":"⭐️ Premium","es":"⭐️ Premium","pt":"⭐️ Premium","id":"⭐️ Premium"},
}

def _mt(key: str, lang: str) -> str:
    if _t:
        try:
            v = _t(key, lang)
            if v: return v
        except Exception:
            pass
    return MENU_LABELS.get(key, {}).get(lang, MENU_LABELS.get(key, {}).get("ru",""))

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.utils.keyboard import InlineKeyboardBuilder

# НОВЫЙ ИМПОРТ: декоратор проверки доступа для freemium системы
from app.access_control import require_access

try:
    from app.keyboards import kb_main
except Exception:
    kb_main = None

try:
    from app.db import get_user
except Exception:
    async def get_user(user_id:int)->dict|None: return None

try:
    from app.lang_utils import get_user_language
except Exception:
    async def get_user_language(user_id:int)->str: return "ru"

try:
    from app.astro_calc import BirthData, build_chart
except Exception:
    class BirthData:
        def __init__(self, date_iso:str, time_hhmm:str, city:str, lat=None, lon=None, tzname=None): ...
    async def build_chart(bd:BirthData):
        class Dummy: sun_sign = None
        return Dummy()

router = Router(name="compat")

class Compat(StatesGroup):
    P_GENDER = State()
    P_NAME   = State()
    P_DATE   = State()
    P_CITY   = State()
    P_TIME   = State()

def L(lang, **kw):
    k = (lang or 'ru').lower()
    return kw.get(k) or kw.get('en') or next(iter(kw.values()))

QUESTIONS = {
    "gender": {
        "ru": "💫 Кого ты хочешь проверить на совместимость?\n(Выбери пол партнёра)",
        "en": "💫 Who do you want to check compatibility with?\n(Choose your partner's gender)",
        "es": "💫 ¿Con quién quieres comprobar la compatibilidad?\n(Elige el género de tu pareja)",
        "de": "💫 Mit wem möchtest du die Kompatibilität prüfen?\n(Wähle das Geschlecht deines Partners)",
        "pt": "💫 Com quem queres verificar a compatibilidade?\n(Escolhe o género do parceiro)",
        "id": "💫 Dengan siapa kamu ingin memeriksa kecocokan?\n(Pilih jenis kelamin pasanganmu)"
    },
    "name": {
        "ru": "✨ Как зовут интересующего партнёра? Пожалуйста, напиши имя.",
        "en": "✨ What's your partner's name? Please type it below.",
        "es": "✨ ¿Cómo se llama tu pareja? Escríbelo, por favor.",
        "de": "✨ Wie heißt dein Partner? Bitte schreib den Namen.",
        "pt": "✨ Como se chama o teu parceiro? Escreve o nome, por favor.",
        "id": "✨ Siapa nama pasanganmu? Silakan tulis namanya."
    },
    "date": {
        "ru": "🗓 Пожалуйста, укажи дату рождения партнёра (в формате 21.03.1995 или 1995-03-21)",
        "en": "🗓 Please enter your partner's birth date (format: 21.03.1995 or 1995-03-21)",
        "es": "🗓 Indica la fecha de nacimiento de tu pareja (formato 21.03.1995 o 1995-03-21)",
        "de": "🗓 Gib das Geburtsdatum deines Partners ein (z. B. 21.03.1995 oder 1995-03-21)",
        "pt": "🗓 Indica a data de nascimento do parceiro (formato 21.03.1995 ou 1995-03-21)",
        "id": "🗓 Masukkan tanggal lahir pasanganmu (format 21.03.1995 atau 1995-03-21)"
    },
    "city": {
        "ru": "📍 Где родился партнёр?\n(Город и страна — например, Barcelona, Spain. Если не знаешь — напиши «не знаю»)",
        "en": "📍 Where was your partner born?\n(City and country — e.g. Barcelona, Spain. If you don't know, write 'don't know')",
        "es": "📍 ¿Dónde nació tu pareja?\n(Ciudad y país — por ejemplo, Barcelona, España. Si no sabes, escribe 'no sé')",
        "de": "📍 Wo wurde dein Partner geboren?\n(Stadt und Land – z. B. Barcelona, Spanien. Wenn du es nicht weißt, schreibe 'weiß nicht')",
        "pt": "📍 Onde nasceu o teu parceiro?\n(Cidade e país – por exemplo, Barcelona, Espanha. Se não souberes, escreve 'não sei')",
        "id": "📍 Di mana pasanganmu lahir?\n(Kota dan negara — misalnya Barcelona, Spain. Jika tidak tahu, tulis 'tidak tahu')"
    },
    "time": {
        "ru": "⏰ Пожалуйста, укажи время рождения партнёра (например 08:45, если не знаешь — напиши «не знаю»)",
        "en": "⏰ Please enter your partner's birth time (e.g. 08:45, or write 'don't know' if unsure)",
        "es": "⏰ Indica la hora de nacimiento de tu pareja (por ejemplo 08:45, si no sabes — escribe 'no sé')",
        "de": "⏰ Gib die Geburtszeit deines Partners ein (z. B. 08:45, wenn du sie nicht kennst – schreibe 'weiß nicht')",
        "pt": "⏰ Indica a hora de nascimento do parceiro (por exemplo 08:45, se não souberes — escreve 'não sei')",
        "id": "⏰ Masukkan waktu lahir pasanganmu (contoh 08:45, jika tidak tahu — tulis 'tidak tahu')"
    },
    "loading": {
        "ru": "🔮 Секунду, считаю совместимость по звёздам...",
        "en": "🔮 Just a moment, calculating your star compatibility...",
        "es": "🔮 Un momento, calculando vuestra compatibilidad estelar...",
        "de": "🔮 Einen Moment, ich berechne eure Sternenkompatibilität...",
        "pt": "🔮 Um momento, a calcular a compatibilidade pelas estrelas...",
        "id": "🔮 Tunggu sebentar, menghitung kecocokan berdasarkan bintang..."
    },
    "bad_date": {
        "ru": "Не распознала дату 😅 Попробуй ещё раз (21.03.1995 / 1995-03-21).",
        "en": "I couldn't read the date 😅 Try again (21.03.1995 / 1995-03-21).",
        "es": "No pude leer la fecha 😅 Inténtalo de nuevo (21.03.1995 / 1995-03-21).",
        "de": "Datum nicht erkannt 😅 Bitte erneut versuchen (21.03.1995 / 1995-03-21).",
        "pt": "Não consegui ler a data 😅 Tenta de novo (21.03.1995 / 1995-03-21).",
        "id": "Tanggal tidak terbaca 😅 Coba lagi (21.03.1995 / 1995-03-21)."
    },
    "bad_time": {
        "ru": "Не распознала время 😅 Введи, например: 08:45 или «не знаю».",
        "en": "I couldn't read the time 😅 Enter e.g. 08:45 or 'don't know'.",
        "es": "No pude leer la hora 😅 Escribe p. ej.: 08:45 o 'no sé'.",
        "de": "Uhrzeit nicht erkannt 😅 Gib z. B. 08:45 ein oder 'weiß nicht'.",
        "pt": "Hora não lida 😅 Escreve p. ex. 08:45 ou 'não sei'.",
        "id": "Waktu tidak terbaca 😅 Masukkan misalnya 08:45 atau 'tidak tahu'.",
    }
}

E_EMO = {"fire":"🔥","earth":"🌍","air":"💨","water":"💧"}

SIGNS = {
    "aries":{"sym":"♈","ru":"Овен","en":"Aries","de":"Widder","es":"Aries","pt":"Áries","id":"Aries","element":"fire",
             "ru_instr":"Овном","ru_gen":"Овна"},
    "taurus":{"sym":"♉","ru":"Телец","en":"Taurus","de":"Stier","es":"Tauro","pt":"Touro","id":"Taurus","element":"earth",
              "ru_instr":"Тельцом","ru_gen":"Тельца"},
    "gemini":{"sym":"♊","ru":"Близнецы","en":"Gemini","de":"Zwillinge","es":"Géminis","pt":"Gêmeos","id":"Gemini","element":"air",
              "ru_instr":"Близнецами","ru_gen":"Близнецов"},
    "cancer":{"sym":"♋","ru":"Рак","en":"Cancer","de":"Krebs","es":"Cáncer","pt":"Câncer","id":"Cancer","element":"water",
              "ru_instr":"Раком","ru_gen":"Рака"},
    "leo":{"sym":"♌","ru":"Лев","en":"Leo","de":"Löwe","es":"Leo","pt":"Leão","id":"Leo","element":"fire",
           "ru_instr":"Львом","ru_gen":"Льва"},
    "virgo":{"sym":"♍","ru":"Дева","en":"Virgo","de":"Jungfrau","es":"Virgo","pt":"Virgem","id":"Virgo","element":"earth",
             "ru_instr":"Девой","ru_gen":"Девы"},
    "libra":{"sym":"♎","ru":"Весы","en":"Libra","de":"Waage","es":"Libra","pt":"Libra","id":"Libra","element":"air",
             "ru_instr":"Весами","ru_gen":"Весов"},
    "scorpio":{"sym":"♏","ru":"Скорпион","en":"Scorpio","de":"Skorpion","es":"Escorpio","pt":"Escorpião","id":"Scorpio","element":"water",
               "ru_instr":"Скорпионом","ru_gen":"Скорпиона"},
    "sagittarius":{"sym":"♐","ru":"Стрелец","en":"Sagittarius","de":"Schütze","es":"Sagitario","pt":"Sagitário","id":"Sagitarius","element":"fire",
                   "ru_instr":"Стрельцом","ru_gen":"Стрельца"},
    "capricorn":{"sym":"♑","ru":"Козерог","en":"Capricorn","de":"Steinbock","es":"Capricornio","pt":"Capricórnio","id":"Capricorn","element":"earth",
                 "ru_instr":"Козерогом","ru_gen":"Козерога"},
    "aquarius":{"sym":"♒","ru":"Водолей","en":"Aquarius","de":"Wassermann","es":"Acuario","pt":"Aquário","id":"Aquarius","element":"air",
                "ru_instr":"Водолеем","ru_gen":"Водолея"},
    "pisces":{"sym":"♓","ru":"Рыбы","en":"Pisces","de":"Fische","es":"Piscis","pt":"Peixes","id":"Pisces","element":"water",
              "ru_instr":"Рыбами","ru_gen":"Рыб"},
}

def _elem(sign: Optional[str]) -> str:
    s = (sign or "").lower()
    return SIGNS.get(s, {}).get("element", "")

def _emo(sign: Optional[str]) -> str:
    s = (sign or "").lower()
    return SIGNS.get(s, {}).get("sym", "")

def _sign_name(sign: Optional[str], lang: str, case: str = "nom") -> str:
    s = (sign or "").lower()
    if lang == "ru" and case == "instr":
        return SIGNS.get(s, {}).get("ru_instr", "?")
    elif lang == "ru" and case == "gen":
        return SIGNS.get(s, {}).get("ru_gen", "?")
    return SIGNS.get(s, {}).get(lang, "?")

E_RU = {"fire":"Огонь","earth":"Земля","air":"Воздух","water":"Вода"}
E_EN = {"fire":"Fire","earth":"Earth","air":"Air","water":"Water"}
E_DE = {"fire":"Feuer","earth":"Erde","air":"Luft","water":"Wasser"}
E_ES = {"fire":"Fuego","earth":"Tierra","air":"Aire","water":"Agua"}
E_PT = {"fire":"Fogo","earth":"Terra","air":"Ar","water":"Água"}
E_ID = {"fire":"Api","earth":"Tanah","air":"Udara","water":"Air"}

E_NAMES = {"ru": E_RU, "en": E_EN, "de": E_DE, "es": E_ES, "pt": E_PT, "id": E_ID}

TEXTS = {
    "result_header": {
        "ru": "💫 Ваша совместимость — {score}%",
        "en": "💫 Your compatibility — {score}%",
        "de": "💫 Eure Kompatibilität — {score}%",
        "es": "💫 Vuestra compatibilidad — {score}%",
        "pt": "💫 Vossa compatibilidade — {score}%",
        "id": "💫 Kecocokan kalian — {score}%",
    },
    "elements_label": {
        "ru": "Стихии:",
        "en": "Elements:",
        "de": "Elemente:",
        "es": "Elementos:",
        "pt": "Elementos:",
        "id": "Elemen:",
    },
    "time_unknown": {
        "ru": "⏰ Время рождения партнёра не указано — расчёт упрощённый.",
        "en": "⏰ Partner's birth time not provided — simplified calculation.",
        "de": "⏰ Geburtszeit des Partners nicht angegeben — vereinfachte Berechnung.",
        "es": "⏰ Hora de nacimiento de la pareja no indicada — cálculo simplificado.",
        "pt": "⏰ Hora de nascimento do parceiro não indicada — cálculo simplificado.",
        "id": "⏰ Waktu lahir pasangan tidak disebutkan — perhitungan disederhanakan.",
    },
}

COMPAT_MAP = {
    ("aries","aries"):85,("aries","taurus"):50,("aries","gemini"):75,("aries","cancer"):40,
    ("aries","leo"):95,("aries","virgo"):45,("aries","libra"):70,("aries","scorpio"):60,
    ("aries","sagittarius"):90,("aries","capricorn"):55,("aries","aquarius"):80,("aries","pisces"):50,
    ("taurus","taurus"):85,("taurus","gemini"):50,("taurus","cancer"):80,("taurus","leo"):55,
    ("taurus","virgo"):90,("taurus","libra"):65,("taurus","scorpio"):75,("taurus","sagittarius"):50,
    ("taurus","capricorn"):95,("taurus","aquarius"):45,("taurus","pisces"):70,
    ("gemini","gemini"):85,("gemini","cancer"):45,("gemini","leo"):80,("gemini","virgo"):60,
    ("gemini","libra"):90,("gemini","scorpio"):50,("gemini","sagittarius"):85,("gemini","capricorn"):40,
    ("gemini","aquarius"):95,("gemini","pisces"):55,
    ("cancer","cancer"):85,("cancer","leo"):50,("cancer","virgo"):75,("cancer","libra"):55,
    ("cancer","scorpio"):95,("cancer","sagittarius"):45,("cancer","capricorn"):80,("cancer","aquarius"):40,
    ("cancer","pisces"):90,
    ("leo","leo"):85,("leo","virgo"):55,("leo","libra"):80,("leo","scorpio"):65,
    ("leo","sagittarius"):95,("leo","capricorn"):50,("leo","aquarius"):75,("leo","pisces"):45,
    ("virgo","virgo"):85,("virgo","libra"):60,("virgo","scorpio"):75,("virgo","sagittarius"):50,
    ("virgo","capricorn"):90,("virgo","aquarius"):55,("virgo","pisces"):70,
    ("libra","libra"):85,("libra","scorpio"):60,("libra","sagittarius"):80,("libra","capricorn"):55,
    ("libra","aquarius"):95,("libra","pisces"):65,
    ("scorpio","scorpio"):85,("scorpio","sagittarius"):55,("scorpio","capricorn"):80,("scorpio","aquarius"):60,
    ("scorpio","pisces"):90,
    ("sagittarius","sagittarius"):85,("sagittarius","capricorn"):50,("sagittarius","aquarius"):85,("sagittarius","pisces"):60,
    ("capricorn","capricorn"):85,("capricorn","aquarius"):55,("capricorn","pisces"):75,
    ("aquarius","aquarius"):85,("aquarius","pisces"):60,
    ("pisces","pisces"):85,
}

def _score_by_sun(s1: Optional[str], s2: Optional[str]) -> int:
    if not s1 or not s2: return 50
    a, b = s1.lower(), s2.lower()
    if (a, b) in COMPAT_MAP: return COMPAT_MAP[(a, b)]
    if (b, a) in COMPAT_MAP: return COMPAT_MAP[(b, a)]
    return 50

# Генератор всего текста совместимости (~3000 символов всего)
def _generate_full_compat(s1: str, s2: str, lang: str) -> str:
    # Для русского используем правильные падежи
    if lang == "ru":
        s1_instr = _sign_name(s1, lang, "instr")  # Творительный (между кем?)
        s2_instr = _sign_name(s2, lang, "instr")
        s1_gen = _sign_name(s1, lang, "gen")      # Родительный (дружба кого?)
        s2_gen = _sign_name(s2, lang, "gen")
        s1_nom = _sign_name(s1, lang)              # Именительный
        s2_nom = _sign_name(s2, lang)
    else:
        # Для других языков просто номинатив
        s1_instr = s1_gen = s1_nom = _sign_name(s1, lang)
        s2_instr = s2_gen = s2_nom = _sign_name(s2, lang)
    
    e1, e2 = _elem(s1), _elem(s2)
    element_names = E_NAMES.get(lang, E_EN)
    
    templates = {
        "ru": f"💕 Любовь\nЛюбовь между {s1_instr} и {s2_instr} — это встреча двух уникальных миров. Стихии {E_EMO.get(e1,'')} {E_RU.get(e1,'')} и {E_EMO.get(e2,'')} {E_RU.get(e2,'')} создают особую химию. {s1_nom} проявляет инициативу и создаёт яркие моменты, а {s2_nom} дополняет партнёра своей глубиной. В начале отношений вы почувствуете либо мгновенное притяжение, либо необходимость постепенно раскрываться. Ключ к гармонии — открытый диалог о потребностях, эмоциях и границах. Учитесь находить баланс между страстью и разумом.\n\n🔥 Секс\nВ интимной сфере {s1_nom} привносит страсть и энергию стихии {E_EMO.get(e1,'')} {E_RU.get(e1,'')}, а {s2_nom} отвечает своим темпераментом стихии {E_EMO.get(e2,'')} {E_RU.get(e2,'')}. Физическая близость для вас — не только про тело, но и про доверие и эмоциональную связь. {s1_nom} часто экспериментирует и ищет новизну, {s2_nom} может поддерживать или предпочитать более размеренный подход. Важно говорить о желаниях, быть внимательными к границам партнёра. Чем больше доверия между вами, тем ярче становится физическая связь.\n\n🏡 Семья\nСоздание семьи требует зрелости и готовности к компромиссам. {s1_nom} привносит свои качества в семейную жизнь, {s2_nom} дополняет своим подходом к ответственности и воспитанию. Обсуждайте ожидания, финансы, распределение ролей и планы на будущее заранее. В быту важно чётко делить обязанности и уважать рабочие методы друг друга. Помните: семья — это команда, где каждый вносит вклад в общее благополучие.\n\n🤝 Дружба\nДружба {s1_gen} и {s2_gen} может стать настоящим сокровищем. Стихии определяют, насколько легко вы найдёте общий язык. {s1_nom} в дружбе проявляет надёжность и искренность, {s2_nom} отвечает поддержкой и пониманием. Ваша дружба может быть основана на общих интересах, схожих ценностях или взаимной поддержке. Главное — искренность и готовность быть рядом не только в радости, но и в трудные моменты. Настоящая дружба проверяется временем.\n\n💼 Работа\nВ профессиональной сфере {s1_nom} и {s2_nom} привносят разные рабочие стили. Стихия {E_EMO.get(e1,'')} {E_RU.get(e1,'')} определяет подход {s1_gen} к задачам, а {E_EMO.get(e2,'')} {E_RU.get(e2,'')} — стиль {s2_gen}. Важно чётко распределить обязанности и уважать компетенции друг друга. Конфликты решайте фокусом на задаче, а не на личностях. Используйте различия как преимущество: один может быть генератором идей, другой — их реализатором. Взаимное уважение и ясность в ожиданиях — основа продуктивного сотрудничества.",
        
        "en": f"💕 Love\nLove between {s1_nom} and {s2_nom} is a meeting of two unique worlds. Elements {E_EMO.get(e1,'')} {E_EN.get(e1,'')} and {E_EMO.get(e2,'')} {E_EN.get(e2,'')} create special chemistry. {s1_nom} takes initiative and creates bright moments, while {s2_nom} complements with their depth. At the start you'll feel either instant attraction or need to gradually open up. Key to harmony is open dialogue about needs, emotions and boundaries. Learn to balance passion and reason.\n\n🔥 Sex\nIn intimacy {s1_nom} brings passion and {E_EMO.get(e1,'')} {E_EN.get(e1,'')} energy, while {s2_nom} responds with their {E_EMO.get(e2,'')} {E_EN.get(e2,'')} temperament. Physical closeness is about trust and emotional connection, not just body. {s1_nom} often experiments and seeks novelty, {s2_nom} may support or prefer measured approach. Important to talk about desires and respect partner's boundaries. More trust between you, brighter the physical connection.\n\n🏡 Family\nCreating family requires maturity and readiness for compromises. {s1_nom} brings their qualities to family life, {s2_nom} complements with their approach to responsibility and parenting. Discuss expectations, finances, role distribution and future plans early. In daily life clearly divide duties and respect each other's methods. Remember: family is a team where everyone contributes to common well-being.\n\n🤝 Friendship\nFriendship of {s1_nom} and {s2_nom} can become true treasure. Elements determine how easily you'll find common ground. {s1_nom} in friendship shows reliability and sincerity, {s2_nom} responds with support and understanding. Your friendship can be based on common interests, similar values or mutual support. Main thing is sincerity and readiness to be there not only in joy but in difficult moments. True friendship is tested by time.\n\n💼 Work\nProfessionally {s1_nom} and {s2_nom} bring different work styles. Element {E_EMO.get(e1,'')} {E_EN.get(e1,'')} determines {s1_nom}'s approach, while {E_EMO.get(e2,'')} {E_EN.get(e2,'')} defines {s2_nom}'s style. Important to clearly distribute duties and respect each other's competencies. Resolve conflicts by focusing on task, not personalities. Use differences as advantage: one can generate ideas, another implement them. Mutual respect and clarity in expectations are foundation of productive collaboration.",
        
        "de": f"💕 Liebe\nLiebe zwischen {s1_nom} und {s2_nom} ist ein Treffen zweier einzigartiger Welten. Elemente {E_EMO.get(e1,'')} {E_DE.get(e1,'')} und {E_EMO.get(e2,'')} {E_DE.get(e2,'')} schaffen besondere Chemie. {s1_nom} ergreift Initiative und schafft helle Momente, während {s2_nom} mit Tiefe ergänzt. Am Anfang spürt ihr entweder sofortige Anziehung oder Bedürfnis, euch allmählich zu öffnen. Schlüssel zur Harmonie ist offener Dialog über Bedürfnisse, Emotionen und Grenzen. Lernt, Leidenschaft und Vernunft auszubalancieren.\n\n🔥 Sex\nIn Intimität bringt {s1_nom} Leidenschaft und {E_EMO.get(e1,'')} {E_DE.get(e1,'')}-Energie, während {s2_nom} mit {E_EMO.get(e2,'')} {E_DE.get(e2,'')}-Temperament antwortet. Körperliche Nähe ist über Vertrauen und emotionale Verbindung, nicht nur Körper. {s1_nom} experimentiert oft und sucht Neuheit, {s2_nom} kann unterstützen oder gemessenen Ansatz bevorzugen. Wichtig über Wünsche zu sprechen und Grenzen zu respektieren. Je mehr Vertrauen, desto heller die Verbindung.\n\n🏡 Familie\nFamilie gründen erfordert Reife und Kompromissbereitschaft. {s1_nom} bringt Qualitäten ins Familienleben, {s2_nom} ergänzt mit Ansatz zu Verantwortung und Erziehung. Besprecht Erwartungen, Finanzen, Rollenverteilung und Zukunftspläne früh. Im Alltag klar Pflichten teilen und Methoden respektieren. Denkt daran: Familie ist Team, wo jeder zum Wohlergehen beiträgt.\n\n🤝 Freundschaft\nFreundschaft von {s1_nom} und {s2_nom} kann wahrer Schatz werden. Elemente bestimmen, wie leicht ihr gemeinsame Sprache findet. {s1_nom} zeigt Zuverlässigkeit und Aufrichtigkeit, {s2_nom} antwortet mit Unterstützung und Verständnis. Freundschaft kann auf gemeinsamen Interessen, ähnlichen Werten oder gegenseitiger Unterstützung basieren. Hauptsache ist Aufrichtigkeit und Bereitschaft, nicht nur in Freude sondern in schwierigen Momenten da zu sein. Wahre Freundschaft wird durch Zeit geprüft.\n\n💼 Arbeit\nBeruflich bringen {s1_nom} und {s2_nom} verschiedene Arbeitsstile. Element {E_EMO.get(e1,'')} {E_DE.get(e1,'')} bestimmt {s1_nom}s Ansatz, während {E_EMO.get(e2,'')} {E_DE.get(e2,'')} {s2_nom}s Stil definiert. Wichtig Pflichten klar zu verteilen und Kompetenzen zu respektieren. Löst Konflikte durch Fokus auf Aufgabe, nicht Persönlichkeiten. Nutzt Unterschiede als Vorteil: einer kann Ideen generieren, anderer umsetzen. Gegenseitiger Respekt und Klarheit sind Grundlage produktiver Zusammenarbeit.",
        
        "es": f"💕 Amor\nEl amor entre {s1_nom} y {s2_nom} es un encuentro de dos mundos únicos. Los elementos {E_EMO.get(e1,'')} {E_ES.get(e1,'')} y {E_EMO.get(e2,'')} {E_ES.get(e2,'')} crean química especial. {s1_nom} toma iniciativa y crea momentos brillantes, mientras {s2_nom} complementa con profundidad. Al principio sentiréis atracción instantánea o necesidad de abriros gradualmente. Clave de armonía es diálogo abierto sobre necesidades, emociones y límites. Aprended a equilibrar pasión y razón.\n\n🔥 Sexo\nEn intimidad {s1_nom} aporta pasión y energía de {E_EMO.get(e1,'')} {E_ES.get(e1,'')}, mientras {s2_nom} responde con temperamento de {E_EMO.get(e2,'')} {E_ES.get(e2,'')}. Cercanía física trata de confianza y conexión emocional, no solo cuerpo. {s1_nom} a menudo experimenta y busca novedad, {s2_nom} puede apoyar o preferir enfoque medido. Importante hablar sobre deseos y respetar límites. Más confianza entre vosotros, más brillante la conexión.\n\n🏡 Familia\nCrear familia requiere madurez y disposición a compromisos. {s1_nom} aporta cualidades a vida familiar, {s2_nom} complementa con enfoque a responsabilidad y crianza. Discutid expectativas, finanzas, distribución de roles y planes futuros temprano. En vida diaria dividir claramente deberes y respetar métodos. Recordad: familia es equipo donde cada uno contribuye al bienestar común.\n\n🤝 Amistad\nAmistad de {s1_nom} y {s2_nom} puede convertirse en verdadero tesoro. Elementos determinan cuán fácilmente encontraréis terreno común. {s1_nom} en amistad muestra fiabilidad y sinceridad, {s2_nom} responde con apoyo y comprensión. Vuestra amistad puede basarse en intereses comunes, valores similares o apoyo mutuo. Lo principal es sinceridad y disposición a estar presente no solo en alegría sino en momentos difíciles. Verdadera amistad se prueba con tiempo.\n\n💼 Trabajo\nProfesionalmente {s1_nom} y {s2_nom} aportan diferentes estilos de trabajo. Elemento {E_EMO.get(e1,'')} {E_ES.get(e1,'')} determina enfoque de {s1_nom}, mientras {E_EMO.get(e2,'')} {E_ES.get(e2,'')} define estilo de {s2_nom}. Importante distribuir claramente deberes y respetar competencias. Resolved conflictos enfocándoos en tarea, no personalidades. Usad diferencias como ventaja: uno puede generar ideas, otro implementarlas. Respeto mutuo y claridad son base de colaboración productiva.",
        
        "pt": f"💕 Amor\nO amor entre {s1_nom} e {s2_nom} é um encontro de dois mundos únicos. Elementos {E_EMO.get(e1,'')} {E_PT.get(e1,'')} e {E_EMO.get(e2,'')} {E_PT.get(e2,'')} criam química especial. {s1_nom} toma iniciativa e cria momentos brilhantes, enquanto {s2_nom} complementa com profundidade. No início sentireis atração instantânea ou necessidade de abrir-vos gradualmente. Chave para harmonia é diálogo aberto sobre necessidades, emoções e limites. Aprendei a equilibrar paixão e razão.\n\n🔥 Sexo\nNa intimidade {s1_nom} traz paixão e energia de {E_EMO.get(e1,'')} {E_PT.get(e1,'')}, enquanto {s2_nom} responde com temperamento de {E_EMO.get(e2,'')} {E_PT.get(e2,'')}. Proximidade física trata de confiança e conexão emocional, não apenas corpo. {s1_nom} frequentemente experimenta e procura novidade, {s2_nom} pode apoiar ou preferir abordagem moderada. Importante falar sobre desejos e respeitar limites. Mais confiança entre vós, mais brilhante a conexão.\n\n🏡 Família\nCriar família requer maturidade e prontidão para compromissos. {s1_nom} traz qualidades para vida familiar, {s2_nom} complementa com abordagem à responsabilidade e criação. Discuti expectativas, finanças, distribuição de papéis e planos futuros cedo. Na vida diária dividir claramente deveres e respeitar métodos. Lembrai-vos: família é equipa onde cada um contribui para bem-estar comum.\n\n🤝 Amizade\nAmizade de {s1_nom} e {s2_nom} pode tornar-se verdadeiro tesouro. Elementos determinam quão facilmente encontrareis terreno comum. {s1_nom} na amizade mostra confiabilidade e sinceridade, {s2_nom} responde com apoio e compreensão. Vossa amizade pode basear-se em interesses comuns, valores semelhantes ou apoio mútuo. O principal é sinceridade e prontidão para estar presente não apenas em alegria mas em momentos difíceis. Verdadeira amizade é testada pelo tempo.\n\n💼 Trabalho\nProfissionalmente {s1_nom} e {s2_nom} trazem diferentes estilos de trabalho. Elemento {E_EMO.get(e1,'')} {E_PT.get(e1,'')} determina abordagem de {s1_nom}, enquanto {E_EMO.get(e2,'')} {E_PT.get(e2,'')} define estilo de {s2_nom}. Importante distribuir claramente deveres e respeitar competências. Resolvei conflitos focando em tarefa, não personalidades. Usai diferenças como vantagem: um pode gerar ideias, outro implementá-las. Respeito mútuo e clareza são base de colaboração produtiva.",
        
        "id": f"💕 Cinta\nCinta antara {s1_nom} dan {s2_nom} adalah pertemuan dua dunia unik. Elemen {E_EMO.get(e1,'')} {E_ID.get(e1,'')} dan {E_EMO.get(e2,'')} {E_ID.get(e2,'')} menciptakan kimia khusus. {s1_nom} mengambil inisiatif dan menciptakan momen cerah, sementara {s2_nom} melengkapi dengan kedalaman. Di awal kalian akan merasakan daya tarik instan atau kebutuhan untuk membuka diri secara bertahap. Kunci harmoni adalah dialog terbuka tentang kebutuhan, emosi dan batasan. Belajarlah menyeimbangkan gairah dan akal.\n\n🔥 Seks\nDalam keintiman {s1_nom} membawa gairah dan energi {E_EMO.get(e1,'')} {E_ID.get(e1,'')}, sementara {s2_nom} merespons dengan temperamen {E_EMO.get(e2,'')} {E_ID.get(e2,'')}. Kedekatan fisik tentang kepercayaan dan koneksi emosional, bukan hanya tubuh. {s1_nom} sering bereksperimen dan mencari kebaruan, {s2_nom} dapat mendukung atau lebih suka pendekatan terukur. Penting berbicara tentang keinginan dan menghormati batasan. Semakin banyak kepercayaan, semakin cerah koneksinya.\n\n🏡 Keluarga\nMembentuk keluarga memerlukan kedewasaan dan kesiapan berkompromi. {s1_nom} membawa kualitas ke kehidupan keluarga, {s2_nom} melengkapi dengan pendekatan terhadap tanggung jawab dan pengasuhan. Diskusikan harapan, keuangan, distribusi peran dan rencana masa depan sejak dini. Dalam kehidupan sehari-hari bagi tugas dengan jelas dan hormati metode. Ingat: keluarga adalah tim di mana setiap orang berkontribusi pada kesejahteraan bersama.\n\n🤝 Persahabatan\nPersahabatan {s1_nom} dan {s2_nom} bisa menjadi harta sejati. Elemen menentukan seberapa mudah kalian menemukan kesamaan. {s1_nom} dalam persahabatan menunjukkan keandalan dan ketulusan, {s2_nom} merespons dengan dukungan dan pemahaman. Persahabatan kalian dapat didasarkan pada minat bersama, nilai serupa atau dukungan timbal balik. Yang utama adalah ketulusan dan kesiapan hadir tidak hanya dalam kegembiraan tetapi di saat sulit. Persahabatan sejati diuji oleh waktu.\n\n💼 Pekerjaan\nSecara profesional {s1_nom} dan {s2_nom} membawa gaya kerja berbeda. Elemen {E_EMO.get(e1,'')} {E_ID.get(e1,'')} menentukan pendekatan {s1_nom}, sementara {E_EMO.get(e2,'')} {E_ID.get(e2,'')} mendefinisikan gaya {s2_nom}. Penting mendistribusikan tugas dengan jelas dan menghormati kompetensi. Selesaikan konflik dengan fokus pada tugas, bukan kepribadian. Gunakan perbedaan sebagai keuntungan: satu dapat menghasilkan ide, yang lain mengimplementasikannya. Saling menghormati dan kejelasan adalah dasar kolaborasi produktif."
    }
    
    return templates.get(lang, templates["en"])

def _parse_date(txt: str) -> Optional[datetime]:
    txt = txt.strip()
    for fmt in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(txt, fmt)
        except Exception:
            pass
    return None

def _parse_time(txt: str) -> Optional[str]:
    txt = txt.strip()
    m = re.match(r"(\d{1,2})[:\.](\d{2})", txt)
    if m:
        h, mm = int(m.group(1)), int(m.group(2))
        if 0 <= h < 24 and 0 <= mm < 60:
            return f"{h:02d}:{mm:02d}"
    return None

def _is_unknown(txt: str) -> bool:
    t = txt.strip().lower()
    if t in {"не знаю", "незнаю", "нз", "-"}:
        return True
    if t in {"unknown", "dont know", "don't know", "do not know", "idk", "i dont know", "i don't know", "i do not know", "dunno"}:
        return True
    if t in {"no se", "no sé", "nose", "nosé", "desconozco"}:
        return True
    if t in {"weiß nicht", "weiss nicht", "weißnicht", "weissnicht", "unbekannt"}:
        return True
    if t in {"nao sei", "não sei", "naosei", "nãosei", "desconheço"}:
        return True
    if t in {"tidak tahu", "tidaktahu", "gak tau", "gaktau"}:
        return True
    return False

def kb_gender(lang: str):
    b = InlineKeyboardBuilder()
    labels = {
        "ru": {"male": "♂️ Мужчина", "female": "♀️ Женщина", "nb": "🌈 Небинарный"},
        "en": {"male": "♂️ Male", "female": "♀️ Female", "nb": "🌈 Non-binary"},
        "de": {"male": "♂️ Mann", "female": "♀️ Frau", "nb": "🌈 Nicht-binär"},
        "es": {"male": "♂️ Hombre", "female": "♀️ Mujer", "nb": "🌈 No binario"},
        "pt": {"male": "♂️ Homem", "female": "♀️ Mulher", "nb": "🌈 Não-binário"},
        "id": {"male": "♂️ Pria", "female": "♀️ Wanita", "nb": "🌈 Non-biner"},
    }
    l = labels.get(lang, labels["en"])
    b.button(text=l["male"], callback_data="compat:gender:male")
    b.button(text=l["female"], callback_data="compat:gender:female")
    b.button(text=l["nb"], callback_data="compat:gender:nb")
    b.adjust(2)
    return b.as_markup()

@router.callback_query(F.data == "main:compat")
@require_access("compat")  # ← ДЕКОРАТОР: доступен в Trial + Premium
async def on_compat_click(cb: CallbackQuery, state: FSMContext):
    logging.info(f"[COMPAT] on_compat_click called, user={cb.from_user.id}")
    try:
        lg = await get_user_language(cb.from_user.id)
        logging.info(f"[COMPAT] Language from DB: {lg}")
        
        await state.set_state(Compat.P_GENDER)
        logging.info(f"[COMPAT] State set to P_GENDER")
        
        question = QUESTIONS["gender"][lg]
        kb = kb_gender(lg)
        logging.info(f"[COMPAT] Attempting to send message...")
        
        await cb.message.answer(question, reply_markup=kb)
        logging.info(f"[COMPAT] Message sent successfully")
        
        await cb.answer()
        logging.info(f"[COMPAT] Handler completed successfully")
    except Exception as e:
        logging.error(f"[COMPAT] FATAL ERROR in on_compat_click: {e}", exc_info=True)
        try:
            await cb.answer("❌ Ошибка. Попробуйте позже.", show_alert=True)
        except Exception:
            pass

@router.callback_query(F.data.startswith("compat:gender:"))
async def compat_gender_cb(cb: CallbackQuery, state: FSMContext):
    val = cb.data.split(":", 2)[-1]
    if val in {"male","female","nb"}:
        await state.update_data(p_gender=val)
    else:
        await state.update_data(p_gender=None)
    
    lg = await get_user_language(cb.from_user.id)
    await state.set_state(Compat.P_NAME)
    await cb.message.answer(QUESTIONS["name"][lg])
    await cb.answer()

@router.message(Compat.P_NAME)
async def step_name(m: Message, state: FSMContext):
    await state.update_data(p_name=(m.text or "").strip())
    
    lg = await get_user_language(m.from_user.id)
    await state.set_state(Compat.P_DATE)
    await m.answer(QUESTIONS["date"][lg])

@router.message(Compat.P_DATE)
async def step_date(m: Message, state: FSMContext):
    lg = await get_user_language(m.from_user.id)
    txt = (m.text or '').strip()
    
    d = _parse_date(txt)
    if not d:
        return await m.answer(QUESTIONS["bad_date"][lg])
    
    await state.update_data(p_date=d.strftime("%Y-%m-%d"))
    await state.set_state(Compat.P_CITY)
    await m.answer(QUESTIONS["city"][lg])

@router.message(Compat.P_CITY)
async def step_city(m: Message, state: FSMContext):
    txt = (m.text or "").strip()
    
    if _is_unknown(txt):
        await state.update_data(p_city=None)
    else:
        await state.update_data(p_city=txt)
    
    lg = await get_user_language(m.from_user.id)
    await state.set_state(Compat.P_TIME)
    await m.answer(QUESTIONS["time"][lg])

@router.message(Compat.P_TIME)
async def step_time(m: Message, state: FSMContext):
    lg = await get_user_language(m.from_user.id)

    s = (m.text or "").strip()
    
    if _is_unknown(s):
        t = None
    else:
        tt = _parse_time(s)
        if not tt:
            return await m.answer(QUESTIONS["bad_time"][lg])
        t = tt

    await m.answer(QUESTIONS["loading"][lg])

    data = await state.get_data()
    partner = BirthData(
        date_iso=data.get("p_date"),
        time_hhmm=t or "12:00",
        city=data.get("p_city") or "",
        lat=None, lon=None, tzname=None
    )

    user_chart = None
    usun = None
    try:
        user_data = await get_user(m.from_user.id)
        logging.info(f"[COMPAT] User data from DB: {user_data}")
        
        if user_data and user_data.get("birth_date") and user_data.get("birth_date").strip():
            logging.info(f"[COMPAT] User has birth_date, building chart")
            ubd = BirthData(
                date_iso=user_data.get("birth_date"),
                time_hhmm=user_data.get("birth_time_exact") or "12:00",
                city=user_data.get("birth_city") or "",
                lat=user_data.get("birth_lat"),
                lon=user_data.get("birth_lon"),
                tzname=user_data.get("birth_tz")
            )
            user_chart = await build_chart(ubd)
            usun = getattr(user_chart, "sun_sign", None)
            logging.info(f"[COMPAT] User chart built, sun_sign from chart: {usun}")
        
        if not usun and user_data and user_data.get("zodiac_sign"):
            usun = user_data.get("zodiac_sign")
            logging.info(f"[COMPAT] User sun_sign from DB zodiac_sign: {usun}")
        
        if not usun:
            logging.warning(f"[COMPAT] No zodiac sign found for user {m.from_user.id}")
        
    except Exception as e:
        logging.error(f"[COMPAT] Error getting user profile: {e}", exc_info=True)
        try:
            if user_data and user_data.get("zodiac_sign"):
                usun = user_data.get("zodiac_sign")
                logging.info(f"[COMPAT] Fallback: using zodiac_sign from DB: {usun}")
        except:
            pass

    try:
        partner_chart = await build_chart(partner)
        logging.info(f"[COMPAT] Partner chart built successfully")
    except Exception as e:
        logging.error(f"[COMPAT] Error building partner chart: {e}", exc_info=True)
        partner_chart = None

    psun = (getattr(partner_chart, "sun_sign", None) or None)
    logging.info(f"[COMPAT] Partner sun sign: {psun}")

    e1, e2 = _elem(usun), _elem(psun)
    score = _score_by_sun(usun, psun)

    u_name, p_name = _sign_name(usun, lg), _sign_name(psun, lg)
    u_emo, p_emo = _emo(usun), _emo(psun)

    element_names = E_NAMES.get(lg, E_RU)
    
    lines = []
    lines += [L(lg, **TEXTS["result_header"]).format(score=score)]
    lines += [f"{u_emo} {u_name} × {p_emo} {p_name}", ""]
    lines += [f"{L(lg, **TEXTS['elements_label'])} {E_EMO.get(e1,'')} {element_names.get(e1,'?')} + {E_EMO.get(e2,'')} {element_names.get(e2,'?')}", ""]
    
    lines += [_generate_full_compat(usun, psun, lg)]
    
    if t is None:
        lines += ["", L(lg, **TEXTS["time_unknown"])]

    _kb = None
    try:
        if kb_main:
            _kb = kb_main(lg)
    except Exception:
        _kb = None
    if _kb is None:
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        _b = InlineKeyboardBuilder()
        _b.button(text=_mt("today", lg),    callback_data="main:today")
        _b.button(text=_mt("week", lg),     callback_data="main:week")
        _b.button(text=_mt("month", lg),    callback_data="main:month")
        _b.button(text=_mt("compat", lg),   callback_data="main:compat")
        _b.button(text=_mt("settings", lg), callback_data="st:settings")
        _b.button(text=_mt("premium", lg),  callback_data="st:premium")
        _b.adjust(2)
        _kb = _b.as_markup()
    
    await m.answer("\n".join(lines), reply_markup=_kb)
    await state.clear()

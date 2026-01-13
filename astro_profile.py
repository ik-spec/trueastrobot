from __future__ import annotations
from typing import Optional, List, Dict
import hashlib, random

# ---------------------------------------------------------------------------
# базовые справочники
# ---------------------------------------------------------------------------

ZOD_CODES = [
    "aries","taurus","gemini","cancer","leo","virgo",
    "libra","scorpio","sagittarius","capricorn","aquarius","pisces"
]

SIGN_EMOJI = {
    "aries":"♈","taurus":"♉","gemini":"♊","cancer":"♋","leo":"♌","virgo":"♍",
    "libra":"♎","scorpio":"♏","sagittarius":"♐","capricorn":"♑","aquarius":"♒","pisces":"♓"
}

# Названия знаков на всех языках
ZOD_NAMES = {
    "ru": {
        "aries": "Овен", "taurus": "Телец", "gemini": "Близнецы", "cancer": "Рак",
        "leo": "Лев", "virgo": "Дева", "libra": "Весы", "scorpio": "Скорпион",
        "sagittarius": "Стрелец", "capricorn": "Козерог", "aquarius": "Водолей", "pisces": "Рыбы",
    },
    "en": {
        "aries": "Aries", "taurus": "Taurus", "gemini": "Gemini", "cancer": "Cancer",
        "leo": "Leo", "virgo": "Virgo", "libra": "Libra", "scorpio": "Scorpio",
        "sagittarius": "Sagittarius", "capricorn": "Capricorn", "aquarius": "Aquarius", "pisces": "Pisces",
    },
    "es": {
        "aries": "Aries", "taurus": "Tauro", "gemini": "Géminis", "cancer": "Cáncer",
        "leo": "Leo", "virgo": "Virgo", "libra": "Libra", "scorpio": "Escorpio",
        "sagittarius": "Sagitario", "capricorn": "Capricornio", "aquarius": "Acuario", "pisces": "Piscis",
    },
    "id": {
        "aries": "Aries", "taurus": "Taurus", "gemini": "Gemini", "cancer": "Cancer",
        "leo": "Leo", "virgo": "Virgo", "libra": "Libra", "scorpio": "Scorpio",
        "sagittarius": "Sagittarius", "capricorn": "Capricorn", "aquarius": "Aquarius", "pisces": "Pisces",
    },
    "de": {
        "aries": "Widder", "taurus": "Stier", "gemini": "Zwillinge", "cancer": "Krebs",
        "leo": "Löwe", "virgo": "Jungfrau", "libra": "Waage", "scorpio": "Skorpion",
        "sagittarius": "Schütze", "capricorn": "Steinbock", "aquarius": "Wassermann", "pisces": "Fische",
    },
    "pt": {
        "aries": "Áries", "taurus": "Touro", "gemini": "Gêmeos", "cancer": "Câncer",
        "leo": "Leão", "virgo": "Virgem", "libra": "Libra", "scorpio": "Escorpião",
        "sagittarius": "Sagitário", "capricorn": "Capricórnio", "aquarius": "Aquário", "pisces": "Peixes",
    },
}

# Планеты-покровители на всех языках
RULERS = {
    "ru": {
        "aries":["Марс"], "taurus":["Венера"], "gemini":["Меркурий"], "cancer":["Луна"],
        "leo":["Солнце"], "virgo":["Меркурий"], "libra":["Венера"], "scorpio":["Марс","Плутон"],
        "sagittarius":["Юпитер"], "capricorn":["Сатурн"], "aquarius":["Сатурн","Уран"], "pisces":["Юпитер","Нептун"],
    },
    "en": {
        "aries":["Mars"], "taurus":["Venus"], "gemini":["Mercury"], "cancer":["Moon"],
        "leo":["Sun"], "virgo":["Mercury"], "libra":["Venus"], "scorpio":["Mars","Pluto"],
        "sagittarius":["Jupiter"], "capricorn":["Saturn"], "aquarius":["Saturn","Uranus"], "pisces":["Jupiter","Neptune"],
    },
    "es": {
        "aries":["Marte"], "taurus":["Venus"], "gemini":["Mercurio"], "cancer":["Luna"],
        "leo":["Sol"], "virgo":["Mercurio"], "libra":["Venus"], "scorpio":["Marte","Plutón"],
        "sagittarius":["Júpiter"], "capricorn":["Saturno"], "aquarius":["Saturno","Urano"], "pisces":["Júpiter","Neptuno"],
    },
    "id": {
        "aries":["Mars"], "taurus":["Venus"], "gemini":["Merkurius"], "cancer":["Bulan"],
        "leo":["Matahari"], "virgo":["Merkurius"], "libra":["Venus"], "scorpio":["Mars","Pluto"],
        "sagittarius":["Jupiter"], "capricorn":["Saturnus"], "aquarius":["Saturnus","Uranus"], "pisces":["Jupiter","Neptunus"],
    },
    "de": {
        "aries":["Mars"], "taurus":["Venus"], "gemini":["Merkur"], "cancer":["Mond"],
        "leo":["Sonne"], "virgo":["Merkur"], "libra":["Venus"], "scorpio":["Mars","Pluto"],
        "sagittarius":["Jupiter"], "capricorn":["Saturn"], "aquarius":["Saturn","Uranus"], "pisces":["Jupiter","Neptun"],
    },
    "pt": {
        "aries":["Marte"], "taurus":["Vênus"], "gemini":["Mercúrio"], "cancer":["Lua"],
        "leo":["Sol"], "virgo":["Mercúrio"], "libra":["Vênus"], "scorpio":["Marte","Plutão"],
        "sagittarius":["Júpiter"], "capricorn":["Saturno"], "aquarius":["Saturno","Urano"], "pisces":["Júpiter","Netuno"],
    },
}

ELEMENT = {
    "aries":"fire","leo":"fire","sagittarius":"fire",
    "taurus":"earth","virgo":"earth","capricorn":"earth",
    "gemini":"air","libra":"air","aquarius":"air",
    "cancer":"water","scorpio":"water","pisces":"water"
}

# Асценденты на всех языках
ASC_PHRASES = {
    "ru": {
        "aries":"в Овне","taurus":"в Тельце","gemini":"в Близнецах","cancer":"в Раке",
        "leo":"в Льве","virgo":"в Деве","libra":"в Весах","scorpio":"в Скорпионе",
        "sagittarius":"в Стрельце","capricorn":"в Козероге","aquarius":"в Водолее","pisces":"в Рыбах",
    },
    "en": {
        "aries":"in Aries","taurus":"in Taurus","gemini":"in Gemini","cancer":"in Cancer",
        "leo":"in Leo","virgo":"in Virgo","libra":"in Libra","scorpio":"in Scorpio",
        "sagittarius":"in Sagittarius","capricorn":"in Capricorn","aquarius":"in Aquarius","pisces":"in Pisces",
    },
    "es": {
        "aries":"en Aries","taurus":"en Tauro","gemini":"en Géminis","cancer":"en Cáncer",
        "leo":"en Leo","virgo":"en Virgo","libra":"en Libra","scorpio":"en Escorpio",
        "sagittarius":"en Sagitario","capricorn":"en Capricornio","aquarius":"en Acuario","pisces":"en Piscis",
    },
    "id": {
        "aries":"di Aries","taurus":"di Taurus","gemini":"di Gemini","cancer":"di Cancer",
        "leo":"di Leo","virgo":"di Virgo","libra":"di Libra","scorpio":"di Scorpio",
        "sagittarius":"di Sagittarius","capricorn":"di Capricorn","aquarius":"di Aquarius","pisces":"di Pisces",
    },
    "de": {
        "aries":"im Widder","taurus":"im Stier","gemini":"in Zwillinge","cancer":"im Krebs",
        "leo":"im Löwen","virgo":"in Jungfrau","libra":"in Waage","scorpio":"im Skorpion",
        "sagittarius":"im Schütze","capricorn":"im Steinbock","aquarius":"im Wassermann","pisces":"in Fische",
    },
    "pt": {
        "aries":"em Áries","taurus":"em Touro","gemini":"em Gêmeos","cancer":"em Câncer",
        "leo":"em Leão","virgo":"em Virgem","libra":"em Libra","scorpio":"em Escorpião",
        "sagittarius":"em Sagitário","capricorn":"em Capricórnio","aquarius":"em Aquário","pisces":"em Peixes",
    },
}

# ---------------------------------------------------------------------------
# утилиты
# ---------------------------------------------------------------------------

def sun_sign_from_date(date_str: Optional[str]) -> Optional[str]:
    if not date_str:
        return None
    try:
        y,m,d = map(int, date_str.split("-"))
    except Exception:
        return None
    mmdd = m*100 + d
    if   321<=mmdd<=419:  return "aries"
    elif 420<=mmdd<=520:  return "taurus"
    elif 521<=mmdd<=620:  return "gemini"
    elif 621<=mmdd<=722:  return "cancer"
    elif 723<=mmdd<=822:  return "leo"
    elif 823<=mmdd<=922:  return "virgo"
    elif 923<=mmdd<=1022: return "libra"
    elif 1023<=mmdd<=1121:return "scorpio"
    elif 1122<=mmdd<=1221:return "sagittarius"
    elif (1222<=mmdd<=1231) or (101<=mmdd<=119): return "capricorn"
    elif 120<=mmdd<=218:  return "aquarius"
    elif 219<=mmdd<=320:  return "pisces"
    return None

def lunar_day_from_date(date_str:Optional[str]) -> Optional[int]:
    if not date_str:
        return None
    try:
        y,m,d = map(int, date_str.split("-"))
    except Exception:
        return None
    ref_new_moon_jd = 2451550.1
    jd = (367*y - (7*(y+((m+9)//12)))//4 + (275*m//9) + d + 1721013.5)
    diff = jd - ref_new_moon_jd
    synodic = 29.53058867
    cycles = diff / synodic
    phase = (cycles - int(cycles)) * synodic
    day = int(phase) + 1
    return max(1, min(day, 30))

def approx_asc_sign(u:dict) -> Optional[str]:
    date = u.get("birth_date","")
    time = u.get("birth_time","")
    if not (date and time):
        return None
    try:
        y,m,d = map(int, date.split("-"))
        hh,mm = map(int, time.split(":"))
    except Exception:
        return None
    hour = hh + mm/60.0
    sun = sun_sign_from_date(date)
    if not sun:
        return None
    sun_idx = ZOD_CODES.index(sun) if sun in ZOD_CODES else 0
    shift = int((hour - 6)/2)
    asc_idx = (sun_idx + shift) % 12
    return ZOD_CODES[asc_idx]

class _R:
    def __init__(self, seed:str):
        hsh = hashlib.md5(seed.encode("utf-8")).digest()
        val = int.from_bytes(hsh[:4], "big")
        self.rnd = random.Random(val)
    def sample(self, p:List[float], k:int)->List[int]:
        tot = sum(p)
        r = self.rnd.random()*tot
        c = 0.0
        for i,prob in enumerate(p):
            c += prob
            if r < c:
                return [i]
        return [0]
    def choice(self, lst):
        return self.rnd.choice(lst) if lst else ""

# ПЕРЕВОДЫ ТЕКСТОВ НА ВСЕ ЯЗЫКИ
# ---------------------------------------------------------------------------

TRANSLATIONS = {
    "ru": {
        "you_are": "Ты -",
        "gender": "Гендер",
        "lunar_day": "Лунные сутки рождения",
        "rulers": "Планеты-покровители",
        "ascendant": "Асцендент",
        "ascendant_hint": "Добавь точное время и город рождения, чтобы узнать свой асцендент - восходящий знак, который влияет на твою личность и судьбу.",
        "woman": "👩 Женщина",
        "man": "👨 Мужчина",
        "nonbinary": "🌈 Небинарный",
    },
    "en": {
        "you_are": "You are",
        "gender": "Gender",
        "lunar_day": "Lunar day of birth",
        "rulers": "Ruling planets",
        "ascendant": "Ascendant",
        "ascendant_hint": "Add your exact birth time and city to discover your ascendant - the rising sign that shapes your personality and path.",
        "woman": "👩 Woman",
        "man": "👨 Man",
        "nonbinary": "🌈 Non-binary",
    },
    "es": {
        "you_are": "Eres",
        "gender": "Género",
        "lunar_day": "Día lunar de nacimiento",
        "rulers": "Planetas regentes",
        "ascendant": "Ascendente",
        "ascendant_hint": "Añade tu hora y ciudad de nacimiento exactas para descubrir tu ascendente - el signo ascendente que moldea tu personalidad y camino.",
        "woman": "👩 Mujer",
        "man": "👨 Hombre",
        "nonbinary": "🌈 No binario",
    },
    "id": {
        "you_are": "Kamu adalah",
        "gender": "Jenis kelamin",
        "lunar_day": "Hari bulan kelahiran",
        "rulers": "Planet penguasa",
        "ascendant": "Ascendant",
        "ascendant_hint": "Tambahkan waktu dan kota kelahiran yang tepat untuk menemukan ascendant Anda - tanda naik yang membentuk kepribadian dan jalan Anda.",
        "woman": "👩 Perempuan",
        "man": "👨 Laki-laki",
        "nonbinary": "🌈 Non-biner",
    },
    "de": {
        "you_are": "Du bist",
        "gender": "Geschlecht",
        "lunar_day": "Mondtag der Geburt",
        "rulers": "Herrschende Planeten",
        "ascendant": "Aszendent",
        "ascendant_hint": "Füge deine genaue Geburtszeit und -stadt hinzu, um deinen Aszendenten zu erfahren - das aufsteigende Zeichen, das deine Persönlichkeit und deinen Weg prägt.",
        "woman": "👩 Frau",
        "man": "👨 Mann",
        "nonbinary": "🌈 Nicht-binär",
    },
    "pt": {
        "you_are": "Você é",
        "gender": "Gênero",
        "lunar_day": "Dia lunar de nascimento",
        "rulers": "Planetas regentes",
        "ascendant": "Ascendente",
        "ascendant_hint": "Adicione sua hora e cidade de nascimento exatas para descobrir seu ascendente - o signo ascendente que molda sua personalidade e caminho.",
        "woman": "👩 Mulher",
        "man": "👨 Homem",
        "nonbinary": "🌈 Não-binário",
    },
}

# Энергия знака - расширенные тексты
SIGN_ENERGY = {
    "ru": {
        "aries": "Как <b>Овен</b>, ты - это воплощение чистой энергии старта. Ты быстрее реагируешь, чем думаешь, и в этой импульсивности живёт твоя правда. Твоя честность не знает компромиссов - ты говоришь, что чувствуешь, и делаешь то, во что веришь. Люди видят в тебе силу первопроходца, того, кто не боится начинать с нуля и идти туда, куда другие только собираются.",
        "taurus": "Как <b>Телец</b>, ты создан для того, чтобы наслаждаться жизнью во всей её материальности. Вещи, люди, еда, красота - всё это не просто слова, а твоя реальность, которую ты чувствуешь всеми органами чувств. Ты про 'оставить и наслаждаться', про построение того, что останется. Твоё спокойствие заразительно, а упорство непоколебимо. В тебе живёт мудрость земли - ты знаешь цену времени и не торопишься там, где другие суетятся.",
        "gemini": "Как <b>Близнецы</b>, ты живёшь разговорами, идеями и бесконечным потоком интереса к миру. Твой ум не знает покоя - он всегда ищет новые связи, новые истории, новые грани реальности. Главное для тебя - не скучать и не застревать в одной точке. Ты умеешь видеть мир с разных сторон одновременно, и эта многогранность делает тебя незаменимым собеседником и проводником между людьми и мирами.",
        "cancer": "Как <b>Рак</b>, ты обладаешь уникальным даром - чувствовать людей глубже, чем они показывают себя миру. Ты улавливаешь невысказанное, видишь то, что скрыто под масками социальности. Твоя мягкость - это не слабость, а настоящая сила, способная исцелять и защищать. Ты создаёшь пространства, где люди могут быть настоящими, и в этом твоя уникальная магия.",
        "leo": "Как <b>Лев</b>, ты создан для того, чтобы быть видимым, слышимым, чувствуемым. Твоя энергия подобна солнцу - она согревает, освещает, дарит жизнь всему вокруг. Когда ты прячешься или умаляешь себя - ты буквально тухнешь, теряешь свой свет. Твоё величие не в высокомерии, а в естественной щедрости духа, в способности вдохновлять и поднимать других своим примером.",
        "virgo": "Как <b>Дева</b>, ты обладаешь редким даром - видеть, как можно сделать лучше. Это не придирчивость и не критиканство - это твоя природная способность различать детали и совершенствовать всё, к чему прикасаешься. Ты служишь миру своим мастерством, своей точностью, своей готовностью сделать ещё один шаг к идеалу. В хаосе ты находишь порядок, в беспорядке видишь систему.",
        "libra": "Как <b>Весы</b>, ты - воплощение красоты и равновесия. Ты умеешь быть мягким, не теряя твёрдости, дипломатичным, не теряя честности. Тебя слышат, потому что ты знаешь, как подобрать слова так, чтобы они не ранили, но донесли суть. Ты про адекватность и справедливость, про то, чтобы каждый получил своё, и чтобы в мире было больше гармонии и меньше грубости.",
        "scorpio": "Как <b>Скорпион</b>, ты видишь подслой реальности - то, что другие пропускают или избегают замечать. С тобой невозможно жить поверхностно, 'просто так' не работает. Ты ищешь глубину в отношениях, смыслы в событиях, истину за фасадами. Твоя интенсивность может пугать тех, кто не готов к настоящему, но именно она делает тебя способным на трансформацию себя и других.",
        "sagittarius": "Как <b>Стрелец</b>, ты про рост, расширение и бесконечный горизонт возможностей. Тебя невозможно запереть в маленьком - ни физически, ни ментально, ни духовно. Ты ищешь смысл, истину, приключения. Твой оптимизм заразителен, твоя вера в лучшее вдохновляет. Ты учитель и вечный студент одновременно - всегда готов и делиться знанием, и узнавать новое.",
        "capricorn": "Как <b>Козерог</b>, ты умеешь нести ответственность и собирать результаты там, где другие сдаются. На тебя можно опереться - ты не подведёшь, не исчезнешь, не откажешься от взятого на себя. Твоя дисциплина - это не наказание, а инструмент достижения целей. Ты строишь медленно, но прочно, и то, что ты создаёшь, проходит проверку временем.",
        "aquarius": "Как <b>Водолей</b>, ты не как все - и это не недостаток, который надо исправить, а уникальная особенность, которую надо беречь. Твоё видение мира отличается от стандартного, и именно поэтому ты можешь видеть решения там, где другие видят только проблемы. Ты про будущее, про инновации, про то, что объединяет, а не разделяет. Твоя свобода - твоя главная ценность.",
        "pisces": "Как <b>Рыбы</b>, ты принадлежишь к миру тонких материй. Атмосфера, настроение, музыка, образы - всё это твоя стихия, твой язык общения с реальностью. Ты чувствуешь то, что не видно глазу, улавливаешь то, что не слышно уху. Твоя эмпатия не знает границ, твоё воображение способно создавать целые миры. В тебе живёт поэт, мистик, мечтатель - и это твоя суперсила.",
    },
    "en": {
        "aries": "As an <b>Aries</b>, you embody pure starting energy. You react faster than you think, and in this impulsiveness lives your truth. Your honesty knows no compromise - you say what you feel and do what you believe. People see in you the strength of a pioneer, someone who's not afraid to start from scratch and go where others only plan to.",
        "taurus": "As a <b>Taurus</b>, you're made to enjoy life in all its materiality. Things, people, food, beauty - these aren't just words but your reality that you feel with all senses. You're about 'keeping and enjoying', about building what remains. Your calm is contagious, your persistence unshakeable. Earth wisdom lives in you - you know the value of time and don't rush where others hurry.",
        "gemini": "As a <b>Gemini</b>, you live through conversations, ideas and an endless flow of interest in the world. Your mind knows no rest - it's always seeking new connections, new stories, new facets of reality. The main thing for you - not to be bored and not to get stuck in one place. You can see the world from different angles simultaneously, and this versatility makes you an irreplaceable conversationalist.",
        "cancer": "As a <b>Cancer</b>, you possess a unique gift - to feel people deeper than they show themselves to the world. You catch the unspoken, see what's hidden under social masks. Your softness isn't weakness but true strength, capable of healing and protecting. You create spaces where people can be real, and that's your unique magic.",
        "leo": "As a <b>Leo</b>, you're created to be visible, heard, felt. Your energy is like the sun - it warms, illuminates, gives life to everything around. When you hide or diminish yourself - you literally dim, lose your light. Your greatness isn't in arrogance but in natural generosity of spirit, in the ability to inspire and lift others by your example.",
        "virgo": "As a <b>Virgo</b>, you have a rare gift - to see how things can be better. This isn't pickiness or criticism - it's your natural ability to distinguish details and perfect everything you touch. You serve the world with your mastery, your precision, your readiness to take another step toward the ideal. In chaos you find order, in disorder you see system.",
        "libra": "As a <b>Libra</b>, you embody beauty and balance. You know how to be soft without losing firmness, diplomatic without losing honesty. People listen to you because you know how to choose words that won't wound but will convey the essence. You're about adequacy and justice, about everyone getting their due, and about more harmony and less roughness in the world.",
        "scorpio": "As a <b>Scorpio</b>, you see the underlayer of reality - what others miss or avoid noticing. With you it's impossible to live superficially, 'just because' doesn't work. You seek depth in relationships, meanings in events, truth behind facades. Your intensity may frighten those not ready for the real thing, but it's exactly what makes you capable of transforming yourself and others.",
        "sagittarius": "As a <b>Sagittarius</b>, you're about growth, expansion and endless horizons of possibilities. You can't be locked in the small - not physically, not mentally, not spiritually. You seek meaning, truth, adventure. Your optimism is contagious, your faith in better inspires. You're teacher and eternal student simultaneously - always ready both to share knowledge and learn new things.",
        "capricorn": "As a <b>Capricorn</b>, you know how to carry responsibility and gather results where others give up. You can be relied on - you won't let down, won't disappear, won't abandon what you've taken on. Your discipline isn't punishment but a tool for achieving goals. You build slowly but solidly, and what you create passes the test of time.",
        "aquarius": "As an <b>Aquarius</b>, you're not like everyone else - and this isn't a flaw to be fixed but a unique feature to be cherished. Your worldview differs from the standard, and that's exactly why you can see solutions where others see only problems. You're about the future, about innovations, about what unites rather than divides. Your freedom is your main value.",
        "pisces": "As <b>Pisces</b>, you belong to the world of subtle matters. Atmosphere, mood, music, images - all this is your element, your language of communication with reality. You feel what's invisible to the eye, catch what's inaudible to the ear. Your empathy knows no bounds, your imagination can create entire worlds. In you lives a poet, mystic, dreamer - and that's your superpower.",
    },
    "es": {
        "aries": "Como <b>Aries</b>, encarnas energía pura de inicio. Reaccionas más rápido de lo que piensas, y en esta impulsividad vive tu verdad. Tu honestidad no conoce compromisos: dices lo que sientes y haces lo que crees. La gente ve en ti la fuerza de un pionero, alguien que no teme empezar desde cero e ir donde otros solo planean.",
        "taurus": "Como <b>Tauro</b>, estás hecho para disfrutar la vida en toda su materialidad. Cosas, personas, comida, belleza: esto no son solo palabras sino tu realidad que sientes con todos los sentidos. Eres sobre 'guardar y disfrutar', sobre construir lo que permanece. Tu calma es contagiosa, tu persistencia inquebrantable. La sabiduría de la tierra vive en ti.",
        "gemini": "Como <b>Géminis</b>, vives a través de conversaciones, ideas y un flujo interminable de interés en el mundo. Tu mente no conoce descanso: siempre busca nuevas conexiones, nuevas historias, nuevas facetas de la realidad. Lo principal para ti es no aburrirte y no quedarte atascado en un lugar. Puedes ver el mundo desde diferentes ángulos simultáneamente.",
        "cancer": "Como <b>Cáncer</b>, posees un don único: sentir a las personas más profundamente de lo que se muestran al mundo. Captas lo no dicho, ves lo que está oculto bajo las máscaras sociales. Tu suavidad no es debilidad sino verdadera fuerza, capaz de sanar y proteger. Creas espacios donde la gente puede ser real, y esa es tu magia única.",
        "leo": "Como <b>Leo</b>, estás creado para ser visible, escuchado, sentido. Tu energía es como el sol: calienta, ilumina, da vida a todo alrededor. Cuando te escondes o te disminuyes, literalmente te apagas, pierdes tu luz. Tu grandeza no está en la arrogancia sino en la generosidad natural del espíritu, en la capacidad de inspirar y elevar a otros con tu ejemplo.",
        "virgo": "Como <b>Virgo</b>, tienes un don raro: ver cómo las cosas pueden ser mejores. Esto no es exigencia ni crítica, es tu habilidad natural para distinguir detalles y perfeccionar todo lo que tocas. Sirves al mundo con tu maestría, tu precisión, tu disposición a dar un paso más hacia el ideal. En el caos encuentras orden, en el desorden ves sistema.",
        "libra": "Como <b>Libra</b>, encarnas belleza y equilibrio. Sabes ser suave sin perder firmeza, diplomático sin perder honestidad. La gente te escucha porque sabes elegir palabras que no herirán pero transmitirán la esencia. Eres sobre adecuación y justicia, sobre que cada uno reciba lo suyo, y sobre más armonía y menos rudeza en el mundo.",
        "scorpio": "Como <b>Escorpio</b>, ves la subcapa de la realidad: lo que otros pierden o evitan notar. Contigo es imposible vivir superficialmente, 'simplemente porque sí' no funciona. Buscas profundidad en las relaciones, significados en los eventos, verdad detrás de las fachadas. Tu intensidad puede asustar a quienes no están listos para lo real, pero es exactamente lo que te hace capaz de transformarte a ti mismo y a otros.",
        "sagittarius": "Como <b>Sagitario</b>, eres sobre crecimiento, expansión y horizontes infinitos de posibilidades. No puedes ser encerrado en lo pequeño: ni física, ni mental, ni espiritualmente. Buscas significado, verdad, aventura. Tu optimismo es contagioso, tu fe en lo mejor inspira. Eres maestro y eterno estudiante simultáneamente: siempre listo tanto para compartir conocimiento como para aprender cosas nuevas.",
        "capricorn": "Como <b>Capricornio</b>, sabes cómo llevar responsabilidad y recoger resultados donde otros se rinden. Se puede confiar en ti: no fallarás, no desaparecerás, no abandonarás lo que has asumido. Tu disciplina no es castigo sino una herramienta para lograr objetivos. Construyes lento pero sólidamente, y lo que creas pasa la prueba del tiempo.",
        "aquarius": "Como <b>Acuario</b>, no eres como todos los demás, y esto no es un defecto a corregir sino una característica única a valorar. Tu visión del mundo difiere del estándar, y por eso exactamente puedes ver soluciones donde otros solo ven problemas. Eres sobre el futuro, sobre innovaciones, sobre lo que une en lugar de dividir. Tu libertad es tu valor principal.",
        "pisces": "Como <b>Piscis</b>, perteneces al mundo de materias sutiles. Atmósfera, estado de ánimo, música, imágenes: todo esto es tu elemento, tu lenguaje de comunicación con la realidad. Sientes lo que es invisible al ojo, captas lo que es inaudible al oído. Tu empatía no conoce límites, tu imaginación puede crear mundos enteros. En ti vive un poeta, místico, soñador, y ese es tu superpoder.",
    },
    "id": {
        "aries": "Sebagai <b>Aries</b>, kamu mewujudkan energi awal yang murni. Kamu bereaksi lebih cepat daripada berpikir, dan dalam impulsivitas ini hidup kebenaranmu. Kejujuranmu tidak mengenal kompromi - kamu mengatakan apa yang kamu rasakan dan melakukan apa yang kamu percayai. Orang melihat dalam dirimu kekuatan pelopor, seseorang yang tidak takut memulai dari nol.",
        "taurus": "Sebagai <b>Taurus</b>, kamu dibuat untuk menikmati hidup dalam semua materialitasnya. Benda, orang, makanan, keindahan - ini bukan hanya kata-kata tetapi realitasmu yang kamu rasakan dengan semua indera. Kamu tentang 'menyimpan dan menikmati', tentang membangun yang tetap. Ketenangan kamu menular, ketekunan kamu tak tergoyahkan.",
        "gemini": "Sebagai <b>Gemini</b>, kamu hidup melalui percakapan, ide dan aliran minat yang tak ada habisnya pada dunia. Pikiranmu tidak mengenal istirahat - selalu mencari koneksi baru, cerita baru, segi baru dari realitas. Hal utama untukmu - tidak bosan dan tidak terjebak di satu tempat. Kamu bisa melihat dunia dari sudut berbeda secara bersamaan.",
        "cancer": "Sebagai <b>Cancer</b>, kamu memiliki hadiah unik - merasakan orang lebih dalam daripada yang mereka tunjukkan kepada dunia. Kamu menangkap yang tidak terucap, melihat apa yang tersembunyi di balik topeng sosial. Kelembutan kamu bukan kelemahan tetapi kekuatan sejati, mampu menyembuhkan dan melindungi. Kamu menciptakan ruang di mana orang bisa menjadi nyata.",
        "leo": "Sebagai <b>Leo</b>, kamu diciptakan untuk terlihat, terdengar, terasa. Energi kamu seperti matahari - menghangatkan, menerangi, memberi kehidupan pada segalanya di sekitar. Ketika kamu bersembunyi atau mengurangi diri - kamu benar-benar meredup, kehilangan cahayamu. Kehebatan kamu bukan dalam arogansi tetapi dalam kemurahan hati alami.",
        "virgo": "Sebagai <b>Virgo</b>, kamu memiliki hadiah langka - melihat bagaimana hal-hal bisa lebih baik. Ini bukan pilih-pilih atau kritik - ini kemampuan alami untuk membedakan detail dan menyempurnakan semua yang kamu sentuh. Kamu melayani dunia dengan keahlianmu, ketepatan kamu, kesiapan untuk mengambil langkah lain menuju ideal.",
        "libra": "Sebagai <b>Libra</b>, kamu mewujudkan keindahan dan keseimbangan. Kamu tahu bagaimana menjadi lembut tanpa kehilangan ketegasan, diplomatis tanpa kehilangan kejujuran. Orang mendengarkan kamu karena kamu tahu bagaimana memilih kata-kata yang tidak akan melukai tetapi akan menyampaikan esensi. Kamu tentang kecukupan dan keadilan.",
        "scorpio": "Sebagai <b>Scorpio</b>, kamu melihat lapisan bawah realitas - apa yang orang lain lewatkan atau hindari perhatikan. Dengan kamu tidak mungkin hidup secara dangkal, 'begitu saja' tidak berhasil. Kamu mencari kedalaman dalam hubungan, makna dalam peristiwa, kebenaran di balik fasad. Intensitas kamu mungkin menakutkan mereka yang tidak siap untuk yang nyata.",
        "sagittarius": "Sebagai <b>Sagittarius</b>, kamu tentang pertumbuhan, ekspansi dan cakrawala kemungkinan yang tak terbatas. Kamu tidak bisa dikunci di tempat kecil - tidak secara fisik, tidak secara mental, tidak secara spiritual. Kamu mencari makna, kebenaran, petualangan. Optimisme kamu menular, keyakinan kamu pada yang lebih baik menginspirasi.",
        "capricorn": "Sebagai <b>Capricorn</b>, kamu tahu bagaimana membawa tanggung jawab dan mengumpulkan hasil di mana orang lain menyerah. Kamu bisa diandalkan - kamu tidak akan mengecewakan, tidak akan menghilang, tidak akan meninggalkan apa yang telah kamu ambil. Disiplin kamu bukan hukuman tetapi alat untuk mencapai tujuan.",
        "aquarius": "Sebagai <b>Aquarius</b>, kamu tidak seperti orang lain - dan ini bukan cacat untuk diperbaiki tetapi fitur unik untuk dihargai. Pandangan dunia kamu berbeda dari standar, dan itulah mengapa kamu bisa melihat solusi di mana orang lain hanya melihat masalah. Kamu tentang masa depan, tentang inovasi, tentang apa yang menyatukan daripada memecah.",
        "pisces": "Sebagai <b>Pisces</b>, kamu milik dunia materi halus. Atmosfer, suasana hati, musik, gambar - semua ini adalah elemen kamu, bahasa komunikasi kamu dengan realitas. Kamu merasakan apa yang tidak terlihat oleh mata, menangkap apa yang tidak terdengar oleh telinga. Empati kamu tidak mengenal batas, imajinasi kamu dapat menciptakan seluruh dunia.",
    },
    "de": {
        "aries": "Als <b>Widder</b> verkörperst du reine Startenergie. Du reagierst schneller, als du denkst, und in dieser Impulsivität lebt deine Wahrheit. Deine Ehrlichkeit kennt keine Kompromisse - du sagst, was du fühlst, und tust, was du glaubst. Menschen sehen in dir die Kraft eines Pioniers, jemanden, der keine Angst hat, von Null anzufangen und dorthin zu gehen, wo andere nur planen.",
        "taurus": "Als <b>Stier</b> bist du gemacht, das Leben in all seiner Materialität zu genießen. Dinge, Menschen, Essen, Schönheit - das sind nicht nur Worte, sondern deine Realität, die du mit allen Sinnen fühlst. Du bist über 'behalten und genießen', über das Bauen dessen, was bleibt. Deine Ruhe ist ansteckend, deine Beharrlichkeit unerschütterlich. Erdweisheit lebt in dir.",
        "gemini": "Als <b>Zwillinge</b> lebst du durch Gespräche, Ideen und einen endlosen Strom von Interesse an der Welt. Dein Geist kennt keine Ruhe - er sucht immer nach neuen Verbindungen, neuen Geschichten, neuen Facetten der Realität. Das Wichtigste für dich - nicht gelangweilt zu sein und nicht an einem Ort stecken zu bleiben. Du kannst die Welt aus verschiedenen Blickwinkeln gleichzeitig sehen.",
        "cancer": "Als <b>Krebs</b> besitzt du eine einzigartige Gabe - Menschen tiefer zu fühlen, als sie sich der Welt zeigen. Du fängst das Unausgesprochene auf, siehst, was unter sozialen Masken verborgen ist. Deine Sanftheit ist keine Schwäche, sondern wahre Stärke, fähig zu heilen und zu schützen. Du erschaffst Räume, wo Menschen echt sein können, und das ist deine einzigartige Magie.",
        "leo": "Als <b>Löwe</b> bist du geschaffen, um sichtbar, hörbar, fühlbar zu sein. Deine Energie ist wie die Sonne - sie wärmt, erleuchtet, gibt allem um dich herum Leben. Wenn du dich versteckst oder dich verkleinerst - erlischst du buchstäblich, verlierst dein Licht. Deine Größe liegt nicht in Arroganz, sondern in natürlicher Großzügigkeit des Geistes, in der Fähigkeit, andere durch dein Beispiel zu inspirieren und zu erheben.",
        "virgo": "Als <b>Jungfrau</b> hast du eine seltene Gabe - zu sehen, wie Dinge besser sein können. Das ist keine Pingeligkei oder Kritik - es ist deine natürliche Fähigkeit, Details zu unterscheiden und alles zu perfektionieren, was du berührst. Du dienst der Welt mit deiner Meisterschaft, deiner Präzision, deiner Bereitschaft, noch einen Schritt zum Ideal zu machen. Im Chaos findest du Ordnung, in Unordnung siehst du System.",
        "libra": "Als <b>Waage</b> verkörperst du Schönheit und Gleichgewicht. Du weißt, wie man sanft ist, ohne Festigkeit zu verlieren, diplomatisch, ohne Ehrlichkeit zu verlieren. Menschen hören dir zu, weil du weißt, wie man Worte wählt, die nicht verletzen, aber die Essenz vermitteln. Du bist über Angemessenheit und Gerechtigkeit, darüber, dass jeder sein Recht bekommt, und dass es mehr Harmonie und weniger Grobheit in der Welt gibt.",
        "scorpio": "Als <b>Skorpion</b> siehst du die Unterschicht der Realität - was andere verpassen oder vermeiden zu bemerken. Mit dir ist es unmöglich, oberflächlich zu leben, 'einfach so' funktioniert nicht. Du suchst Tiefe in Beziehungen, Bedeutungen in Ereignissen, Wahrheit hinter Fassaden. Deine Intensität mag diejenigen erschrecken, die nicht für das Echte bereit sind, aber genau das macht dich fähig, dich selbst und andere zu transformieren.",
        "sagittarius": "Als <b>Schütze</b> stehst du für Wachstum, Expansion und endlose Horizonte von Möglichkeiten. Du kannst nicht im Kleinen eingesperrt werden - weder physisch, noch mental, noch spirituell. Du suchst Bedeutung, Wahrheit, Abenteuer. Dein Optimismus ist ansteckend, dein Glaube an Besseres inspiriert. Du bist Lehrer und ewiger Student gleichzeitig - immer bereit, sowohl Wissen zu teilen als auch Neues zu lernen.",
        "capricorn": "Als <b>Steinbock</b> weißt du, wie man Verantwortung trägt und Ergebnisse sammelt, wo andere aufgeben. Man kann sich auf dich verlassen - du wirst nicht im Stich lassen, nicht verschwinden, nicht aufgeben, was du übernommen hast. Deine Disziplin ist keine Strafe, sondern ein Werkzeug zum Erreichen von Zielen. Du baust langsam, aber solide, und was du erschaffst, besteht die Prüfung der Zeit.",
        "aquarius": "Als <b>Wassermann</b> bist du nicht wie alle anderen - und das ist kein Fehler, der behoben werden muss, sondern ein einzigartiges Merkmal, das geschätzt werden sollte. Deine Weltanschauung unterscheidet sich vom Standard, und genau deshalb kannst du Lösungen sehen, wo andere nur Probleme sehen. Du bist über die Zukunft, über Innovationen, über das, was vereint statt trennt. Deine Freiheit ist dein Hauptwert.",
        "pisces": "Als <b>Fische</b> gehörst du zur Welt der feinen Materie. Atmosphäre, Stimmung, Musik, Bilder - all das ist dein Element, deine Sprache der Kommunikation mit der Realität. Du fühlst, was dem Auge unsichtbar ist, fängst auf, was dem Ohr unhörbar ist. Deine Empathie kennt keine Grenzen, deine Vorstellungskraft kann ganze Welten erschaffen. In dir lebt ein Dichter, Mystiker, Träumer - und das ist deine Superkraft.",
    },
    "pt": {
        "aries": "Como <b>Áries</b>, você incorpora energia pura de início. Você reage mais rápido do que pensa, e nesta impulsividade vive sua verdade. Sua honestidade não conhece compromissos - você diz o que sente e faz o que acredita. As pessoas veem em você a força de um pioneiro, alguém que não tem medo de começar do zero e ir onde outros apenas planejam.",
        "taurus": "Como <b>Touro</b>, você é feito para desfrutar a vida em toda sua materialidade. Coisas, pessoas, comida, beleza - não são apenas palavras, mas sua realidade que você sente com todos os sentidos. Você é sobre 'guardar e desfrutar', sobre construir o que permanece. Sua calma é contagiante, sua persistência inabalável. A sabedoria da terra vive em você.",
        "gemini": "Como <b>Gêmeos</b>, você vive através de conversas, ideias e um fluxo interminável de interesse no mundo. Sua mente não conhece descanso - está sempre procurando novas conexões, novas histórias, novas facetas da realidade. O principal para você - não ficar entediado e não ficar preso em um lugar. Você pode ver o mundo de diferentes ângulos simultaneamente.",
        "cancer": "Como <b>Câncer</b>, você possui um dom único - sentir as pessoas mais profundamente do que elas se mostram ao mundo. Você capta o não dito, vê o que está escondido sob máscaras sociais. Sua suavidade não é fraqueza, mas verdadeira força, capaz de curar e proteger. Você cria espaços onde as pessoas podem ser reais, e essa é sua magia única.",
        "leo": "Como <b>Leão</b>, você foi criado para ser visível, ouvido, sentido. Sua energia é como o sol - aquece, ilumina, dá vida a tudo ao redor. Quando você se esconde ou se diminui - você literalmente se apaga, perde sua luz. Sua grandeza não está na arrogância, mas na generosidade natural do espírito, na capacidade de inspirar e elevar outros pelo seu exemplo.",
        "virgo": "Como <b>Virgem</b>, você tem um dom raro - ver como as coisas podem ser melhores. Isso não é exigência ou crítica - é sua habilidade natural de distinguir detalhes e aperfeiçoar tudo o que você toca. Você serve ao mundo com sua maestria, sua precisão, sua prontidão para dar mais um passo em direção ao ideal. No caos você encontra ordem, na desordem você vê sistema.",
        "libra": "Como <b>Libra</b>, você incorpora beleza e equilíbrio. Você sabe como ser suave sem perder firmeza, diplomático sem perder honestidade. As pessoas o ouvem porque você sabe como escolher palavras que não machucam, mas transmitem a essência. Você é sobre adequação e justiça, sobre cada um receber o que merece, e sobre mais harmonia e menos aspereza no mundo.",
        "scorpio": "Como <b>Escorpião</b>, você vê a subcamada da realidade - o que outros perdem ou evitam notar. Com você é impossível viver superficialmente, 'simplesmente assim' não funciona. Você busca profundidade nos relacionamentos, significados nos eventos, verdade por trás das fachadas. Sua intensidade pode assustar aqueles que não estão prontos para o real, mas é exatamente o que te torna capaz de transformar a si mesmo e aos outros.",
        "sagittarius": "Como <b>Sagitário</b>, você é sobre crescimento, expansão e horizontes infinitos de possibilidades. Você não pode ser trancado no pequeno - nem fisicamente, nem mentalmente, nem espiritualmente. Você busca significado, verdade, aventura. Seu otimismo é contagiante, sua fé no melhor inspira. Você é professor e eterno estudante simultaneamente - sempre pronto tanto para compartilhar conhecimento quanto para aprender coisas novas.",
        "capricorn": "Como <b>Capricórnio</b>, você sabe como carregar responsabilidade e colher resultados onde outros desistem. Você pode ser confiado - você não vai decepcionar, não vai desaparecer, não vai abandonar o que assumiu. Sua disciplina não é punição, mas uma ferramenta para alcançar objetivos. Você constrói devagar, mas solidamente, e o que você cria passa no teste do tempo.",
        "aquarius": "Como <b>Aquário</b>, você não é como todos os outros - e isso não é um defeito a ser corrigido, mas uma característica única a ser valorizada. Sua visão de mundo difere do padrão, e é exatamente por isso que você pode ver soluções onde outros veem apenas problemas. Você é sobre o futuro, sobre inovações, sobre o que une em vez de dividir. Sua liberdade é seu valor principal.",
        "pisces": "Como <b>Peixes</b>, você pertence ao mundo das matérias sutis. Atmosfera, humor, música, imagens - tudo isso é seu elemento, sua linguagem de comunicação com a realidade. Você sente o que é invisível ao olho, capta o que é inaudível ao ouvido. Sua empatia não conhece limites, sua imaginação pode criar mundos inteiros. Em você vive um poeta, místico, sonhador - e esse é seu superpoder.",
    },
}

def _map_gender(g:str, lang:str)->str:
    t = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    gl = g.lower()
    if gl in ["female","woman","f","w"]:
        return t["woman"]
    if gl in ["male","man","m"]:
        return t["man"]
    return t["nonbinary"]

def _gentle_name(u:dict, lang:str)->Optional[str]:
    raw = (u.get("name") or u.get("username") or "").strip()
    # Игнорируем placeholder имена
    placeholders = ["freund", "friend", "amigo", "ami", "amico", "hallo", "hi", "hello", "привет", "hola", "фвыфы"]
    if not raw or raw.lower() in placeholders:
        return None
    # Капитализируем первую букву имени
    return raw[0].upper() + raw[1:] if len(raw) > 1 else raw.upper()

# ---------------------------------------------------------------------------
# Тексты для всех блоков астро-профиля (расширенные версии)
# ---------------------------------------------------------------------------

# Стихии (расширенные тексты)
SIGN_ELEMENT = {
    "ru": {
        "fire": "Огонь - это стихия действия и желания. В тебе живёт тепло, которое зажигает и вдохновляет окружающих. Твоё 'я хочу' не просто слова - это сила, которая движет тебя вперёд и заставляет других верить в возможное. Ты не ждёшь разрешения жить яркой, полной жизнью - ты просто живёшь ею, и это меняет пространство вокруг.",
        "earth": "Земля - это стихия формы и реальности. В тебе живёт мудрость материального мира, понимание того, что настоящее требует времени, усилий, терпения. Ты знаешь цену вещам - не только деньгам, но и отношениям, обязательствам, слову. Твоя надёжность - не скучная обязанность, а драгоценный дар, который ценят те, кто понимает, что значит иметь опору в жизни.",
        "air": "Воздух - это стихия мысли и связи. В тебе живёт лёгкость восприятия, способность видеть паттерны и соединять несоединимое. Твой ум работает быстро, перескакивая с идеи на идею, находя неожиданные решения там, где другие видят тупик. Ты нужен миру как переводчик, как мост между людьми, мирами, концепциями. В этой способности соединять - твоя магия.",
        "water": "Вода - это стихия чувства и интуиции. В тебе живёт глубина эмоционального мира, способность чувствовать то, что спрятано под поверхностью. Ты видишь не только то, что люди говорят, но и то, что они не говорят. Твоя эмпатия - это дар, который может исцелять, но который также требует защиты. Ты текуч, как вода - адаптируешься, обходишь препятствия, находишь свой путь.",
    },
    "en": {
        "fire": "Fire is the element of action and desire. Warmth lives in you that ignites and inspires those around you. Your 'I want' isn't just words - it's a force that moves you forward and makes others believe in the possible. You don't wait for permission to live a bright, full life - you just live it, and this changes the space around you.",
        "earth": "Earth is the element of form and reality. The wisdom of the material world lives in you, understanding that the real requires time, effort, patience. You know the value of things - not just money, but relationships, commitments, words. Your reliability isn't a boring duty but a precious gift valued by those who understand what it means to have support in life.",
        "air": "Air is the element of thought and connection. Lightness of perception lives in you, the ability to see patterns and connect the unconnectable. Your mind works fast, jumping from idea to idea, finding unexpected solutions where others see dead ends. The world needs you as a translator, as a bridge between people, worlds, concepts. In this ability to connect lies your magic.",
        "water": "Water is the element of feeling and intuition. The depth of the emotional world lives in you, the ability to feel what's hidden beneath the surface. You see not only what people say but also what they don't say. Your empathy is a gift that can heal, but also requires protection. You're fluid like water - you adapt, go around obstacles, find your way.",
    },
    "es": {
        "fire": "Fuego es el elemento de acción y deseo. Calor vive en ti que enciende e inspira a quienes te rodean. Tu 'yo quiero' no son solo palabras - es una fuerza que te mueve hacia adelante y hace que otros crean en lo posible. No esperas permiso para vivir una vida brillante y plena - simplemente la vives, y esto cambia el espacio a tu alrededor.",
        "earth": "Tierra es el elemento de forma y realidad. La sabiduría del mundo material vive en ti, entendiendo que lo real requiere tiempo, esfuerzo, paciencia. Conoces el valor de las cosas - no solo dinero, sino relaciones, compromisos, palabras. Tu confiabilidad no es un deber aburrido sino un don precioso valorado por quienes entienden lo que significa tener apoyo en la vida.",
        "air": "Aire es el elemento de pensamiento y conexión. Ligereza de percepción vive en ti, la capacidad de ver patrones y conectar lo inconectable. Tu mente trabaja rápido, saltando de idea en idea, encontrando soluciones inesperadas donde otros ven callejones sin salida. El mundo te necesita como traductor, como puente entre personas, mundos, conceptos.",
        "water": "Agua es el elemento de sentimiento e intuición. La profundidad del mundo emocional vive en ti, la capacidad de sentir lo que está escondido bajo la superficie. Ves no solo lo que la gente dice sino también lo que no dicen. Tu empatía es un don que puede sanar, pero que también requiere protección. Eres fluido como el agua - te adaptas, rodeas obstáculos, encuentras tu camino.",
    },
    "id": {
        "fire": "Api adalah elemen tindakan dan keinginan. Kehangatan hidup dalam dirimu yang menyalakan dan menginspirasi orang-orang di sekitarmu. 'Aku ingin'mu bukan hanya kata-kata - ini adalah kekuatan yang menggerakkanmu maju dan membuat orang lain percaya pada yang mungkin. Kamu tidak menunggu izin untuk hidup hidup yang cerah dan penuh - kamu hanya menjalaninya.",
        "earth": "Bumi adalah elemen bentuk dan realitas. Kebijaksanaan dunia material hidup dalam dirimu, memahami bahwa yang nyata membutuhkan waktu, usaha, kesabaran. Kamu tahu nilai hal-hal - bukan hanya uang, tetapi hubungan, komitmen, kata-kata. Keandalanmu bukan tugas yang membosankan tetapi hadiah berharga yang dihargai oleh mereka yang memahami apa artinya memiliki dukungan dalam hidup.",
        "air": "Udara adalah elemen pemikiran dan koneksi. Keringanan persepsi hidup dalam dirimu, kemampuan untuk melihat pola dan menghubungkan yang tidak dapat dihubungkan. Pikiranmu bekerja cepat, melompat dari ide ke ide, menemukan solusi tak terduga di mana orang lain melihat jalan buntu. Dunia membutuhkanmu sebagai penerjemah, sebagai jembatan antara orang, dunia, konsep.",
        "water": "Air adalah elemen perasaan dan intuisi. Kedalaman dunia emosional hidup dalam dirimu, kemampuan untuk merasakan apa yang tersembunyi di bawah permukaan. Kamu melihat tidak hanya apa yang orang katakan tetapi juga apa yang tidak mereka katakan. Empatimu adalah hadiah yang dapat menyembuhkan, tetapi juga memerlukan perlindungan. Kamu cair seperti air - kamu beradaptasi, melewati hambatan, menemukan jalanmu.",
    },
    "de": {
        "fire": "Feuer ist das Element der Handlung und des Wunsches. Wärme lebt in dir, die andere entzündet und inspiriert. Dein 'ich will' ist nicht nur Worte - es ist eine Kraft, die dich vorwärts bewegt und andere an das Mögliche glauben lässt. Du wartest nicht auf Erlaubnis, ein helles, volles Leben zu leben - du lebst es einfach, und das verändert den Raum um dich herum.",
        "earth": "Erde ist das Element der Form und Realität. Weisheit der materiellen Welt lebt in dir, Verständnis, dass das Echte Zeit, Mühe, Geduld erfordert. Du kennst den Wert der Dinge - nicht nur Geld, sondern Beziehungen, Verpflichtungen, Wort. Deine Zuverlässigkeit ist keine langweilige Pflicht, sondern ein kostbares Geschenk, das von denen geschätzt wird, die verstehen, was es bedeutet, Unterstützung im Leben zu haben.",
        "air": "Luft ist das Element des Denkens und der Verbindung. Leichtigkeit der Wahrnehmung lebt in dir, die Fähigkeit, Muster zu sehen und das Unverbindbare zu verbinden. Dein Verstand arbeitet schnell, springt von Idee zu Idee, findet unerwartete Lösungen, wo andere Sackgassen sehen. Die Welt braucht dich als Übersetzer, als Brücke zwischen Menschen, Welten, Konzepten.",
        "water": "Wasser ist das Element des Gefühls und der Intuition. Tiefe der emotionalen Welt lebt in dir, die Fähigkeit zu fühlen, was unter der Oberfläche verborgen ist. Du siehst nicht nur, was Menschen sagen, sondern auch, was sie nicht sagen. Deine Empathie ist eine Gabe, die heilen kann, aber auch Schutz erfordert. Du bist fließend wie Wasser - du passt dich an, gehst um Hindernisse herum, findest deinen Weg.",
    },
    "pt": {
        "fire": "Fogo é o elemento de ação e desejo. Calor vive em você que acende e inspira aqueles ao seu redor. Seu 'eu quero' não é apenas palavras - é uma força que te move para frente e faz outros acreditarem no possível. Você não espera permissão para viver uma vida brilhante e plena - você simplesmente a vive, e isso muda o espaço ao seu redor.",
        "earth": "Terra é o elemento de forma e realidade. Sabedoria do mundo material vive em você, entendendo que o real requer tempo, esforço, paciência. Você conhece o valor das coisas - não apenas dinheiro, mas relacionamentos, compromissos, palavras. Sua confiabilidade não é um dever chato, mas um dom precioso valorizado por aqueles que entendem o que significa ter apoio na vida.",
        "air": "Ar é o elemento de pensamento e conexão. Leveza de percepção vive em você, a capacidade de ver padrões e conectar o inconectável. Sua mente trabalha rápido, pulando de ideia em ideia, encontrando soluções inesperadas onde outros veem becos sem saída. O mundo precisa de você como tradutor, como ponte entre pessoas, mundos, conceitos.",
        "water": "Água é o elemento de sentimento e intuição. Profundidade do mundo emocional vive em você, a capacidade de sentir o que está escondido sob a superfície. Você vê não apenas o que as pessoas dizem, mas também o que elas não dizem. Sua empatia é um dom que pode curar, mas também requer proteção. Você é fluido como água - você se adapta, contorna obstáculos, encontra seu caminho.",
    },
}

# Суперсилы (расширенные тексты)
SIGN_SUPERPOWER = {
    "ru": {
        "aries": "Начинать. Там, где другие ещё думают и сомневаются, ты уже действуешь. Твоя храбрость пробивает стены нерешительности и открывает дороги там, где их не было",
        "taurus": "Удерживать форму и создавать красоту. Ты превращаешь хаос в порядок, абстракцию в осязаемое, мечту в реальность",
        "gemini": "Соединять разное. Ты видишь связи там, где другие видят разрыв, находишь общий язык между непохожими мирами",
        "cancer": "Чувствовать правду. Твоя эмпатия - это радар, который улавливает истинные чувства и потребности, скрытые за словами",
        "leo": "Вдохновлять и светить. Твоё присутствие даёт другим разрешение быть яркими, смелыми, собой",
        "virgo": "Видеть, как сделать лучше. Твой дар - замечать детали и улучшать каждую систему, каждый процесс, каждое взаимодействие",
        "libra": "Создавать баланс. Ты умеешь видеть обе стороны и находить решения, в которых каждый чувствует себя услышанным",
        "scorpio": "Трансформировать. Ты способен погружаться в глубину, выдерживать интенсивность и выходить обновлённым",
        "sagittarius": "Заражать оптимизмом и расширять горизонты. Твоя вера в лучшее и готовность исследовать открывают двери для всех вокруг",
        "capricorn": "Выдерживать и достигать. Твоя выносливость и способность идти к цели, несмотря ни на что, вдохновляет",
        "aquarius": "Видеть будущее и изобретать новое. Твоя способность мыслить за пределами привычного создаёт инновации",
        "pisces": "Чувствовать невидимое и создавать миры. Твоё воображение и интуиция открывают то, что скрыто от логики",
    },
    "en": {
        "aries": "To start. Where others are still thinking and doubting, you're already acting. Your courage breaks walls of indecision and opens roads where there were none",
        "taurus": "To hold form and create beauty. You turn chaos into order, abstraction into tangible, dream into reality",
        "gemini": "To connect different things. You see connections where others see gaps, find common language between unlike worlds",
        "cancer": "To feel truth. Your empathy is a radar that catches true feelings and needs hidden behind words",
        "leo": "To inspire and shine. Your presence gives others permission to be bright, bold, themselves",
        "virgo": "To see how to make it better. Your gift is to notice details and improve every system, every process, every interaction",
        "libra": "To create balance. You know how to see both sides and find solutions where everyone feels heard",
        "scorpio": "To transform. You're capable of diving deep, withstanding intensity and emerging renewed",
        "sagittarius": "To infect with optimism and expand horizons. Your faith in better and readiness to explore opens doors for everyone around",
        "capricorn": "To endure and achieve. Your endurance and ability to move toward goals, no matter what, inspires",
        "aquarius": "To see the future and invent new things. Your ability to think beyond the familiar creates innovations",
        "pisces": "To feel the invisible and create worlds. Your imagination and intuition reveal what's hidden from logic",
    },
    "es": {
        "aries": "Comenzar. Donde otros aún están pensando y dudando, tú ya estás actuando. Tu valor rompe paredes de indecisión y abre caminos donde no los había",
        "taurus": "Mantener forma y crear belleza. Conviertes el caos en orden, abstracción en tangible, sueño en realidad",
        "gemini": "Conectar cosas diferentes. Ves conexiones donde otros ven brechas, encuentras lenguaje común entre mundos diferentes",
        "cancer": "Sentir la verdad. Tu empatía es un radar que capta verdaderos sentimientos y necesidades ocultos detrás de palabras",
        "leo": "Inspirar y brillar. Tu presencia da a otros permiso para ser brillantes, audaces, ellos mismos",
        "virgo": "Ver cómo hacerlo mejor. Tu don es notar detalles y mejorar cada sistema, cada proceso, cada interacción",
        "libra": "Crear equilibrio. Sabes cómo ver ambos lados y encontrar soluciones donde todos se sientan escuchados",
        "scorpio": "Transformar. Eres capaz de sumergirte profundo, soportar intensidad y emerger renovado",
        "sagittarius": "Contagiar con optimismo y expandir horizontes. Tu fe en lo mejor y disposición a explorar abre puertas para todos alrededor",
        "capricorn": "Resistir y lograr. Tu resistencia y capacidad de moverte hacia objetivos, sin importar qué, inspira",
        "aquarius": "Ver el futuro e inventar cosas nuevas. Tu capacidad de pensar más allá de lo familiar crea innovaciones",
        "pisces": "Sentir lo invisible y crear mundos. Tu imaginación e intuición revelan lo que está oculto de la lógica",
    },
    "id": {
        "aries": "Memulai. Di mana orang lain masih berpikir dan ragu, kamu sudah bertindak. Keberanianmu memecahkan dinding keraguan dan membuka jalan di mana tidak ada",
        "taurus": "Menahan bentuk dan menciptakan keindahan. Kamu mengubah kekacauan menjadi ketertiban, abstraksi menjadi nyata, mimpi menjadi kenyataan",
        "gemini": "Menghubungkan hal-hal berbeda. Kamu melihat koneksi di mana orang lain melihat celah, menemukan bahasa bersama antara dunia yang tidak mirip",
        "cancer": "Merasakan kebenaran. Empatimu adalah radar yang menangkap perasaan dan kebutuhan sejati yang tersembunyi di balik kata-kata",
        "leo": "Menginspirasi dan bersinar. Kehadiranmu memberi orang lain izin untuk menjadi cerah, berani, diri mereka sendiri",
        "virgo": "Melihat cara membuatnya lebih baik. Hadiah kamu adalah memperhatikan detail dan meningkatkan setiap sistem, setiap proses, setiap interaksi",
        "libra": "Menciptakan keseimbangan. Kamu tahu cara melihat kedua sisi dan menemukan solusi di mana semua orang merasa didengar",
        "scorpio": "Bertransformasi. Kamu mampu menyelam dalam, menahan intensitas dan muncul diperbarui",
        "sagittarius": "Menginfeksi dengan optimisme dan memperluas cakrawala. Imanmu pada yang lebih baik dan kesiapan untuk mengeksplorasi membuka pintu bagi semua orang di sekitar",
        "capricorn": "Bertahan dan mencapai. Daya tahanmu dan kemampuan untuk bergerak menuju tujuan, tidak peduli apa pun, menginspirasi",
        "aquarius": "Melihat masa depan dan menemukan hal-hal baru. Kemampuanmu untuk berpikir di luar yang familiar menciptakan inovasi",
        "pisces": "Merasakan yang tidak terlihat dan menciptakan dunia. Imajinasi dan intuisimu mengungkapkan apa yang tersembunyi dari logika",
    },
    "de": {
        "aries": "Anfangen. Wo andere noch denken und zweifeln, handelst du bereits. Dein Mut durchbricht Mauern der Unentschlossenheit und öffnet Wege, wo keine waren",
        "taurus": "Form halten und Schönheit schaffen. Du verwandelst Chaos in Ordnung, Abstraktion in Greifbares, Traum in Realität",
        "gemini": "Verschiedenes verbinden. Du siehst Verbindungen, wo andere Lücken sehen, findest gemeinsame Sprache zwischen unterschiedlichen Welten",
        "cancer": "Wahrheit fühlen. Deine Empathie ist ein Radar, das wahre Gefühle und Bedürfnisse erfasst, die hinter Worten verborgen sind",
        "leo": "Inspirieren und leuchten. Deine Präsenz gibt anderen die Erlaubnis, hell, mutig, sie selbst zu sein",
        "virgo": "Sehen, wie es besser gemacht werden kann. Deine Gabe ist es, Details zu bemerken und jedes System, jeden Prozess, jede Interaktion zu verbessern",
        "libra": "Balance schaffen. Du weißt, wie man beide Seiten sieht und Lösungen findet, bei denen sich jeder gehört fühlt",
        "scorpio": "Transformieren. Du bist fähig, tief einzutauchen, Intensität auszuhalten und erneuert hervorzugehen",
        "sagittarius": "Mit Zuversicht anstecken und Horizonte erweitern. Dein Glaube an Besseres und Bereitschaft zu erforschen öffnet Türen für alle um dich herum",
        "capricorn": "Aushalten und erreichen. Deine Ausdauer und Fähigkeit, auf Ziele zuzugehen, egal was passiert, inspiriert",
        "aquarius": "Zukunft sehen und Neues erfinden. Deine Fähigkeit, über das Vertraute hinaus zu denken, schafft Innovationen",
        "pisces": "Unsichtbares fühlen und Welten schaffen. Deine Vorstellungskraft und Intuition offenbaren, was vor der Logik verborgen ist",
    },
    "pt": {
        "aries": "Começar. Onde outros ainda estão pensando e duvidando, você já está agindo. Sua coragem quebra paredes de indecisão e abre caminhos onde não havia",
        "taurus": "Manter forma e criar beleza. Você transforma caos em ordem, abstração em tangível, sonho em realidade",
        "gemini": "Conectar coisas diferentes. Você vê conexões onde outros veem lacunas, encontra linguagem comum entre mundos diferentes",
        "cancer": "Sentir a verdade. Sua empatia é um radar que capta verdadeiros sentimentos e necessidades escondidos atrás de palavras",
        "leo": "Inspirar e brilhar. Sua presença dá aos outros permissão para ser brilhantes, ousados, eles mesmos",
        "virgo": "Ver como fazer melhor. Seu dom é notar detalhes e melhorar cada sistema, cada processo, cada interação",
        "libra": "Criar equilíbrio. Você sabe como ver ambos os lados e encontrar soluções onde todos se sintam ouvidos",
        "scorpio": "Transformar. Você é capaz de mergulhar fundo, suportar intensidade e emergir renovado",
        "sagittarius": "Infectar com otimismo e expandir horizontes. Sua fé no melhor e prontidão para explorar abre portas para todos ao redor",
        "capricorn": "Resistir e alcançar. Sua resistência e capacidade de mover-se em direção a objetivos, não importa o quê, inspira",
        "aquarius": "Ver o futuro e inventar coisas novas. Sua capacidade de pensar além do familiar cria inovações",
        "pisces": "Sentir o invisível e criar mundos. Sua imaginação e intuição revelam o que está escondido da lógica",
    },
}

# Синергия знаков
SIGN_SYNERGY = {
    "ru": {
        "aries": {"best": ["Лев", "Стрелец", "Овен"], "spark": "Водолей"},
        "taurus": {"best": ["Дева", "Козерог", "Телец"], "spark": "Скорпион"},
        "gemini": {"best": ["Весы", "Водолей", "Близнецы"], "spark": "Стрелец"},
        "cancer": {"best": ["Скорпион", "Рыбы", "Рак"], "spark": "Козерог"},
        "leo": {"best": ["Овен", "Стрелец", "Лев"], "spark": "Водолей"},
        "virgo": {"best": ["Телец", "Козерог", "Дева"], "spark": "Рыбы"},
        "libra": {"best": ["Близнецы", "Водолей", "Весы"], "spark": "Овен"},
        "scorpio": {"best": ["Рак", "Рыбы", "Скорпион"], "spark": "Телец"},
        "sagittarius": {"best": ["Овен", "Лев", "Стрелец"], "spark": "Близнецы"},
        "capricorn": {"best": ["Телец", "Дева", "Козерог"], "spark": "Рак"},
        "aquarius": {"best": ["Близнецы", "Весы", "Водолей"], "spark": "Лев"},
        "pisces": {"best": ["Рак", "Скорпион", "Рыбы"], "spark": "Дева"},
        "intro": "Лучше всего тебя понимают",
        "outro": "А с {} приносит полезные искры",
    },
    "en": {
        "aries": {"best": ["Leo", "Sagittarius", "Aries"], "spark": "Aquarius"},
        "taurus": {"best": ["Virgo", "Capricorn", "Taurus"], "spark": "Scorpio"},
        "gemini": {"best": ["Libra", "Aquarius", "Gemini"], "spark": "Sagittarius"},
        "cancer": {"best": ["Scorpio", "Pisces", "Cancer"], "spark": "Capricorn"},
        "leo": {"best": ["Aries", "Sagittarius", "Leo"], "spark": "Aquarius"},
        "virgo": {"best": ["Taurus", "Capricorn", "Virgo"], "spark": "Pisces"},
        "libra": {"best": ["Gemini", "Aquarius", "Libra"], "spark": "Aries"},
        "scorpio": {"best": ["Cancer", "Pisces", "Scorpio"], "spark": "Taurus"},
        "sagittarius": {"best": ["Aries", "Leo", "Sagittarius"], "spark": "Gemini"},
        "capricorn": {"best": ["Taurus", "Virgo", "Capricorn"], "spark": "Cancer"},
        "aquarius": {"best": ["Gemini", "Libra", "Aquarius"], "spark": "Leo"},
        "pisces": {"best": ["Cancer", "Scorpio", "Pisces"], "spark": "Virgo"},
        "intro": "You're best understood by",
        "outro": "And with {} brings useful sparks",
    },
    "es": {
        "aries": {"best": ["Leo", "Sagitario", "Aries"], "spark": "Acuario"},
        "taurus": {"best": ["Virgo", "Capricornio", "Tauro"], "spark": "Escorpio"},
        "gemini": {"best": ["Libra", "Acuario", "Géminis"], "spark": "Sagitario"},
        "cancer": {"best": ["Escorpio", "Piscis", "Cáncer"], "spark": "Capricornio"},
        "leo": {"best": ["Aries", "Sagitario", "Leo"], "spark": "Acuario"},
        "virgo": {"best": ["Tauro", "Capricornio", "Virgo"], "spark": "Piscis"},
        "libra": {"best": ["Géminis", "Acuario", "Libra"], "spark": "Aries"},
        "scorpio": {"best": ["Cáncer", "Piscis", "Escorpio"], "spark": "Tauro"},
        "sagittarius": {"best": ["Aries", "Leo", "Sagitario"], "spark": "Géminis"},
        "capricorn": {"best": ["Tauro", "Virgo", "Capricornio"], "spark": "Cáncer"},
        "aquarius": {"best": ["Géminis", "Libra", "Acuario"], "spark": "Leo"},
        "pisces": {"best": ["Cáncer", "Escorpio", "Piscis"], "spark": "Virgo"},
        "intro": "Te entienden mejor",
        "outro": "Y con {} trae chispas útiles",
    },
    "id": {
        "aries": {"best": ["Leo", "Sagittarius", "Aries"], "spark": "Aquarius"},
        "taurus": {"best": ["Virgo", "Capricorn", "Taurus"], "spark": "Scorpio"},
        "gemini": {"best": ["Libra", "Aquarius", "Gemini"], "spark": "Sagittarius"},
        "cancer": {"best": ["Scorpio", "Pisces", "Cancer"], "spark": "Capricorn"},
        "leo": {"best": ["Aries", "Sagittarius", "Leo"], "spark": "Aquarius"},
        "virgo": {"best": ["Taurus", "Capricorn", "Virgo"], "spark": "Pisces"},
        "libra": {"best": ["Gemini", "Aquarius", "Libra"], "spark": "Aries"},
        "scorpio": {"best": ["Cancer", "Pisces", "Scorpio"], "spark": "Taurus"},
        "sagittarius": {"best": ["Aries", "Leo", "Sagittarius"], "spark": "Gemini"},
        "capricorn": {"best": ["Taurus", "Virgo", "Capricorn"], "spark": "Cancer"},
        "aquarius": {"best": ["Gemini", "Libra", "Aquarius"], "spark": "Leo"},
        "pisces": {"best": ["Cancer", "Scorpio", "Pisces"], "spark": "Virgo"},
        "intro": "Kamu paling dipahami oleh",
        "outro": "Dan dengan {} membawa percikan yang berguna",
    },
    "de": {
        "aries": {"best": ["Löwe", "Schütze", "Widder"], "spark": "Wassermann"},
        "taurus": {"best": ["Jungfrau", "Steinbock", "Stier"], "spark": "Skorpion"},
        "gemini": {"best": ["Waage", "Wassermann", "Zwillinge"], "spark": "Schütze"},
        "cancer": {"best": ["Skorpion", "Fische", "Krebs"], "spark": "Steinbock"},
        "leo": {"best": ["Widder", "Schütze", "Löwe"], "spark": "Wassermann"},
        "virgo": {"best": ["Stier", "Steinbock", "Jungfrau"], "spark": "Fische"},
        "libra": {"best": ["Zwillinge", "Wassermann", "Waage"], "spark": "Widder"},
        "scorpio": {"best": ["Krebs", "Fische", "Skorpion"], "spark": "Stier"},
        "sagittarius": {"best": ["Widder", "Löwe", "Schütze"], "spark": "Zwillinge"},
        "capricorn": {"best": ["Stier", "Jungfrau", "Steinbock"], "spark": "Krebs"},
        "aquarius": {"best": ["Zwillinge", "Waage", "Wassermann"], "spark": "Löwe"},
        "pisces": {"best": ["Krebs", "Skorpion", "Fische"], "spark": "Jungfrau"},
        "intro": "Am besten verstehst du dich",
        "outro": "Und mit {} bringt nützliche Funken",
    },
    "pt": {
        "aries": {"best": ["Leão", "Sagitário", "Áries"], "spark": "Aquário"},
        "taurus": {"best": ["Virgem", "Capricórnio", "Touro"], "spark": "Escorpião"},
        "gemini": {"best": ["Libra", "Aquário", "Gêmeos"], "spark": "Sagitário"},
        "cancer": {"best": ["Escorpião", "Peixes", "Câncer"], "spark": "Capricórnio"},
        "leo": {"best": ["Áries", "Sagitário", "Leão"], "spark": "Aquário"},
        "virgo": {"best": ["Touro", "Capricórnio", "Virgem"], "spark": "Peixes"},
        "libra": {"best": ["Gêmeos", "Aquário", "Libra"], "spark": "Áries"},
        "scorpio": {"best": ["Câncer", "Peixes", "Escorpião"], "spark": "Touro"},
        "sagittarius": {"best": ["Áries", "Leão", "Sagitário"], "spark": "Gêmeos"},
        "capricorn": {"best": ["Touro", "Virgem", "Capricórnio"], "spark": "Câncer"},
        "aquarius": {"best": ["Gêmeos", "Libra", "Aquário"], "spark": "Leão"},
        "pisces": {"best": ["Câncer", "Escorpião", "Peixes"], "spark": "Virgem"},
        "intro": "Você é melhor compreendido por",
        "outro": "E com {} traz faíscas úteis",
    },
}

# Миссии знаков
SIGN_MISSION = {
    "ru": {
        "aries": "Ты здесь, чтобы показывать, что смелость начинать меняет всё.",
        "taurus": "Ты здесь, чтобы создавать красоту и учить ценить настоящее.",
        "gemini": "Ты здесь, чтобы соединять миры и делиться знанием.",
        "cancer": "Ты здесь, чтобы напоминать о важности заботы и эмоциональной правды.",
        "leo": "Ты здесь, чтобы вдохновлять и показывать пример щедрости духа.",
        "virgo": "Ты здесь, чтобы улучшать мир через мастерство и служение.",
        "libra": "Ты здесь, чтобы приносить баланс и красоту в отношения.",
        "scorpio": "Ты здесь, чтобы показывать силу трансформации и глубины.",
        "sagittarius": "Ты здесь, чтобы расширять и учить видеть больше.",
        "capricorn": "Ты здесь, чтобы строить и показывать силу выдержки.",
        "aquarius": "Ты здесь, чтобы приносить будущее в настоящее.",
        "pisces": "Ты здесь, чтобы напоминать о тонких мирах и мечтах.",
    },
    "en": {
        "aries": "You're here to show that courage to start changes everything.",
        "taurus": "You're here to create beauty and teach to value the present.",
        "gemini": "You're here to connect worlds and share knowledge.",
        "cancer": "You're here to remind about the importance of care and emotional truth.",
        "leo": "You're here to inspire and show example of spirit generosity.",
        "virgo": "You're here to improve the world through mastery and service.",
        "libra": "You're here to bring balance and beauty to relationships.",
        "scorpio": "You're here to show the power of transformation and depth.",
        "sagittarius": "You're here to expand and teach to see more.",
        "capricorn": "You're here to build and show the strength of endurance.",
        "aquarius": "You're here to bring the future into the present.",
        "pisces": "You're here to remind about subtle worlds and dreams.",
    },
    "es": {
        "aries": "Estás aquí para mostrar que el valor de comenzar lo cambia todo.",
        "taurus": "Estás aquí para crear belleza y enseñar a valorar el presente.",
        "gemini": "Estás aquí para conectar mundos y compartir conocimiento.",
        "cancer": "Estás aquí para recordar la importancia del cuidado y la verdad emocional.",
        "leo": "Estás aquí para inspirar y mostrar ejemplo de generosidad de espíritu.",
        "virgo": "Estás aquí para mejorar el mundo a través del dominio y el servicio.",
        "libra": "Estás aquí para traer equilibrio y belleza a las relaciones.",
        "scorpio": "Estás aquí para mostrar el poder de la transformación y la profundidad.",
        "sagittarius": "Estás aquí para expandir y enseñar a ver más.",
        "capricorn": "Estás aquí para construir y mostrar la fuerza de la resistencia.",
        "aquarius": "Estás aquí para traer el futuro al presente.",
        "pisces": "Estás aquí para recordar sobre mundos sutiles y sueños.",
    },
    "id": {
        "aries": "Kamu di sini untuk menunjukkan bahwa keberanian untuk memulai mengubah segalanya.",
        "taurus": "Kamu di sini untuk menciptakan keindahan dan mengajar untuk menghargai masa kini.",
        "gemini": "Kamu di sini untuk menghubungkan dunia dan berbagi pengetahuan.",
        "cancer": "Kamu di sini untuk mengingatkan tentang pentingnya perhatian dan kebenaran emosional.",
        "leo": "Kamu di sini untuk menginspirasi dan menunjukkan contoh kemurahan hati jiwa.",
        "virgo": "Kamu di sini untuk meningkatkan dunia melalui penguasaan dan pelayanan.",
        "libra": "Kamu di sini untuk membawa keseimbangan dan keindahan ke hubungan.",
        "scorpio": "Kamu di sini untuk menunjukkan kekuatan transformasi dan kedalaman.",
        "sagittarius": "Kamu di sini untuk memperluas dan mengajar untuk melihat lebih banyak.",
        "capricorn": "Kamu di sini untuk membangun dan menunjukkan kekuatan daya tahan.",
        "aquarius": "Kamu di sini untuk membawa masa depan ke masa kini.",
        "pisces": "Kamu di sini untuk mengingatkan tentang dunia halus dan mimpi.",
    },
    "de": {
        "aries": "Du bist hier, um zu zeigen, dass Mut zum Anfangen alles verändert.",
        "taurus": "Du bist hier, um Schönheit zu schaffen und zu lehren, das Gegenwärtige zu schätzen.",
        "gemini": "Du bist hier, um Welten zu verbinden und Wissen zu teilen.",
        "cancer": "Du bist hier, um an die Bedeutung von Fürsorge und emotionaler Wahrheit zu erinnern.",
        "leo": "Du bist hier, um zu inspirieren und ein Beispiel für Großzügigkeit des Geistes zu zeigen.",
        "virgo": "Du bist hier, um die Welt durch Meisterschaft und Dienst zu verbessern.",
        "libra": "Du bist hier, um Gleichgewicht und Schönheit in Beziehungen zu bringen.",
        "scorpio": "Du bist hier, um die Kraft der Transformation und Tiefe zu zeigen.",
        "sagittarius": "Du bist hier, um zu erweitern und zu lehren, mehr zu sehen.",
        "capricorn": "Du bist hier, um zu bauen und die Stärke der Ausdauer zu zeigen.",
        "aquarius": "Du bist hier, um die Zukunft in die Gegenwart zu bringen.",
        "pisces": "Du bist hier, um an feine Welten und Träume zu erinnern.",
    },
    "pt": {
        "aries": "Você está aqui para mostrar que a coragem de começar muda tudo.",
        "taurus": "Você está aqui para criar beleza e ensinar a valorizar o presente.",
        "gemini": "Você está aqui para conectar mundos e compartilhar conhecimento.",
        "cancer": "Você está aqui para lembrar sobre a importância do cuidado e verdade emocional.",
        "leo": "Você está aqui para inspirar e mostrar exemplo de generosidade de espírito.",
        "virgo": "Você está aqui para melhorar o mundo através do domínio e serviço.",
        "libra": "Você está aqui para trazer equilíbrio e beleza aos relacionamentos.",
        "scorpio": "Você está aqui para mostrar o poder da transformação e profundidade.",
        "sagittarius": "Você está aqui para expandir e ensinar a ver mais.",
        "capricorn": "Você está aqui para construir e mostrar a força da resistência.",
        "aquarius": "Você está aqui para trazer o futuro para o presente.",
        "pisces": "Você está aqui para lembrar sobre mundos sutis e sonhos.",
    },
}

# Тени знаков
SIGN_SHADOW = {
    "ru": {
        "aries": "Не торопись так, чтобы не замечать последствий. Храбрость без мудрости ранит.",
        "taurus": "Не застревай в комфорте настолько, что забываешь расти.",
        "gemini": "Не разбрасывайся так широко, что ничего не доводишь до глубины.",
        "cancer": "Не прячься в заботе о других от заботы о себе.",
        "leo": "Не путай величие с превосходством. Свети, не затмевая других.",
        "virgo": "Не теряй лес за деревьями. Совершенство не требует идеальности.",
        "libra": "Не теряй себя в попытках угодить всем. Баланс включает и тебя.",
        "scorpio": "Не используй свою силу, чтобы контролировать. Власть без любви разрушает.",
        "sagittarius": "Не убегай вперёд, не взяв с собой тело и быт.",
        "capricorn": "Не забывай про чувства в погоне за целями. Достижения без радости пусты.",
        "aquarius": "Не изолируйся в своей уникальности. Связь с людьми тоже важна.",
        "pisces": "Не растворяйся в мечтах. Мир нуждается в твоём воплощённом даре.",
    },
    "en": {
        "aries": "Don't rush so much that you miss consequences. Courage without wisdom wounds.",
        "taurus": "Don't get stuck in comfort so much that you forget to grow.",
        "gemini": "Don't spread so wide that you finish nothing deeply.",
        "cancer": "Don't hide in caring for others from caring for yourself.",
        "leo": "Don't confuse greatness with superiority. Shine without eclipsing others.",
        "virgo": "Don't lose the forest for the trees. Perfection doesn't require flawlessness.",
        "libra": "Don't lose yourself trying to please everyone. Balance includes you too.",
        "scorpio": "Don't use your power to control. Power without love destroys.",
        "sagittarius": "Don't run ahead without taking your body and daily life with you.",
        "capricorn": "Don't forget feelings in pursuit of goals. Achievement without joy is empty.",
        "aquarius": "Don't isolate in your uniqueness. Connection with people matters too.",
        "pisces": "Don't dissolve in dreams. The world needs your embodied gift.",
    },
    "es": {
        "aries": "No te apresures tanto que pierdas las consecuencias. El valor sin sabiduría hiere.",
        "taurus": "No te quedes atascado en la comodidad tanto que olvides crecer.",
        "gemini": "No te disperses tan ampliamente que no termines nada profundamente.",
        "cancer": "No te escondas en el cuidado de otros del cuidado de ti mismo.",
        "leo": "No confundas grandeza con superioridad. Brilla sin eclipsar a otros.",
        "virgo": "No pierdas el bosque por los árboles. La perfección no requiere impecabilidad.",
        "libra": "No te pierdas tratando de complacer a todos. El equilibrio también te incluye.",
        "scorpio": "No uses tu poder para controlar. El poder sin amor destruye.",
        "sagittarius": "No corras adelante sin llevar tu cuerpo y vida diaria contigo.",
        "capricorn": "No olvides los sentimientos en la búsqueda de objetivos. El logro sin alegría está vacío.",
        "aquarius": "No te aísles en tu singularidad. La conexión con la gente también importa.",
        "pisces": "No te disuelvas en sueños. El mundo necesita tu don encarnado.",
    },
    "id": {
        "aries": "Jangan terburu-buru sehingga kamu melewatkan konsekuensi. Keberanian tanpa kebijaksanaan melukai.",
        "taurus": "Jangan terjebak dalam kenyamanan sehingga kamu lupa tumbuh.",
        "gemini": "Jangan menyebar begitu luas sehingga kamu tidak menyelesaikan apa pun secara mendalam.",
        "cancer": "Jangan bersembunyi dalam merawat orang lain dari merawat dirimu sendiri.",
        "leo": "Jangan bingungkan kehebatan dengan superioritas. Bersinar tanpa mengaburkan orang lain.",
        "virgo": "Jangan kehilangan hutan karena pohon. Kesempurnaan tidak memerlukan ketidaksempurnaan.",
        "libra": "Jangan kehilangan dirimu mencoba menyenangkan semua orang. Keseimbangan juga termasuk kamu.",
        "scorpio": "Jangan gunakan kekuatanmu untuk mengontrol. Kekuatan tanpa cinta menghancurkan.",
        "sagittarius": "Jangan berlari ke depan tanpa membawa tubuh dan kehidupan sehari-harimu.",
        "capricorn": "Jangan lupakan perasaan dalam mengejar tujuan. Pencapaian tanpa kegembiraan kosong.",
        "aquarius": "Jangan mengisolasi diri dalam keunikanmu. Koneksi dengan orang juga penting.",
        "pisces": "Jangan larut dalam mimpi. Dunia membutuhkan hadiah terwujudmu.",
    },
    "de": {
        "aries": "Beeile dich nicht so sehr, dass du Konsequenzen verpasst. Mut ohne Weisheit verletzt.",
        "taurus": "Bleib nicht so sehr im Komfort stecken, dass du vergisst zu wachsen.",
        "gemini": "Verbreite dich nicht so weit, dass du nichts tief beendest.",
        "cancer": "Verstecke dich nicht in der Fürsorge für andere vor der Fürsorge für dich selbst.",
        "leo": "Verwechsle Größe nicht mit Überlegenheit. Strahle, ohne andere zu verdunkeln.",
        "virgo": "Verliere nicht den Wald vor lauter Bäumen. Perfektion erfordert keine Makellosigkeit.",
        "libra": "Verliere dich nicht, indem du versuchst, es allen recht zu machen. Gleichgewicht schließt auch dich ein.",
        "scorpio": "Nutze deine Kraft nicht zur Kontrolle. Macht ohne Liebe zerstört.",
        "sagittarius": "Laufe nicht voraus, ohne deinen Körper und Alltag mitzunehmen.",
        "capricorn": "Vergiss nicht die Gefühle im Streben nach Zielen. Leistung ohne Freude ist leer.",
        "aquarius": "Isoliere dich nicht in deiner Einzigartigkeit. Verbindung mit Menschen ist auch wichtig.",
        "pisces": "Löse dich nicht in Träumen auf. Die Welt braucht dein verkörpertes Geschenk.",
    },
    "pt": {
        "aries": "Não se apresse tanto que perca as consequências. Coragem sem sabedoria machuca.",
        "taurus": "Não fique preso no conforto tanto que esqueça de crescer.",
        "gemini": "Não se espalhe tão amplamente que não termine nada profundamente.",
        "cancer": "Não se esconda em cuidar dos outros de cuidar de si mesmo.",
        "leo": "Não confunda grandeza com superioridade. Brilhe sem eclipsar os outros.",
        "virgo": "Não perca a floresta pelas árvores. Perfeição não requer impecabilidade.",
        "libra": "Não se perca tentando agradar a todos. Equilíbrio também inclui você.",
        "scorpio": "Não use seu poder para controlar. Poder sem amor destrói.",
        "sagittarius": "Não corra à frente sem levar seu corpo e vida diária com você.",
        "capricorn": "Não esqueça sentimentos na busca de objetivos. Realização sem alegria é vazia.",
        "aquarius": "Não se isole em sua singularidade. Conexão com pessoas também importa.",
        "pisces": "Não se dissolva em sonhos. O mundo precisa do seu dom encarnado.",
    },
}

# Глубокие советы месяца
SIGN_DEEP_MONTH = {
    "ru": {
        "aries": ["Начни то, что давно откладывал - сейчас самое время", "Дай себе разрешение действовать импульсивно хотя бы раз на этой неделе"],
        "taurus": ["Создай что-то красивое своими руками - это твоя медитация", "Позволь себе удовольствие без вины и оправданий"],
        "gemini": ["Поговори с кем-то, с кем давно не общался - обновление связей даёт энергию", "Прочитай что-то совершенно не из твоей области"],
        "cancer": ["Позволь себе не быть сильным хотя бы один день", "Создай пространство, где ты можешь быть уязвимым безопасно"],
        "leo": ["Сделай что-то только для себя, не для аудитории", "Разреши себе быть видимым именно таким, какой ты есть, без маски"],
        "virgo": ["Отпусти одну задачу, которая 'должна' быть сделана идеально", "Позволь себе день без списков и планов"],
        "libra": ["Скажи 'нет' тому, что не резонирует, даже если это кого-то расстроит", "Проведи время наедине с собой, без необходимости кому-то нравиться"],
        "scorpio": ["Поделись тем, что обычно держишь в глубине", "Позволь кому-то увидеть твою уязвимость"],
        "sagittarius": ["Расширь свой горизонт - путешествие, книга, новые люди", "Поделись тем, что знаешь - это укрепит твою позицию"],
        "capricorn": ["Позволь себе отдых без чувства вины", "Сделай что-то бессмысленно приятное, что не приближает ни к одной цели"],
        "aquarius": ["Соединись с кем-то на эмоциональном уровне, а не только интеллектуальном", "Позволь себе быть обычным, не уникальным, хотя бы час"],
        "pisces": ["Воплоти хотя бы маленькую часть своей мечты в материю", "Установи одну конкретную границу в отношениях"],
    },
    "en": {
        "aries": ["Start what you've been postponing - now is the time", "Give yourself permission to act impulsively at least once this week"],
        "taurus": ["Create something beautiful with your hands - it's your meditation", "Allow yourself pleasure without guilt or justification"],
        "gemini": ["Talk to someone you haven't communicated with in a while - renewing connections gives energy", "Read something completely outside your field"],
        "cancer": ["Allow yourself not to be strong for at least one day", "Create a space where you can be vulnerable safely"],
        "leo": ["Do something just for yourself, not for an audience", "Allow yourself to be visible exactly as you are, without a mask"],
        "virgo": ["Let go of one task that 'should' be done perfectly", "Allow yourself a day without lists and plans"],
        "libra": ["Say 'no' to what doesn't resonate, even if it upsets someone", "Spend time alone with yourself, without needing to be liked"],
        "scorpio": ["Share what you usually keep in the depths", "Allow someone to see your vulnerability"],
        "sagittarius": ["Expand your horizon - travel, book, new people", "Share what you know - it will strengthen your position"],
        "capricorn": ["Allow yourself rest without guilt", "Do something meaninglessly pleasant that doesn't bring you closer to any goal"],
        "aquarius": ["Connect with someone on an emotional level, not just intellectual", "Allow yourself to be ordinary, not unique, for at least an hour"],
        "pisces": ["Embody at least a small part of your dream into matter", "Establish one specific boundary in relationships"],
    },
    "es": {
        "aries": ["Comienza lo que has estado posponiendo - ahora es el momento", "Date permiso para actuar impulsivamente al menos una vez esta semana"],
        "taurus": ["Crea algo hermoso con tus manos - es tu meditación", "Permítete placer sin culpa ni justificación"],
        "gemini": ["Habla con alguien con quien no te has comunicado en un tiempo - renovar conexiones da energía", "Lee algo completamente fuera de tu campo"],
        "cancer": ["Permítete no ser fuerte al menos un día", "Crea un espacio donde puedas ser vulnerable de manera segura"],
        "leo": ["Haz algo solo para ti, no para una audiencia", "Permítete ser visible exactamente como eres, sin máscara"],
        "virgo": ["Suelta una tarea que 'debería' hacerse perfectamente", "Permítete un día sin listas y planes"],
        "libra": ["Di 'no' a lo que no resuena, incluso si molesta a alguien", "Pasa tiempo a solas contigo mismo, sin necesidad de caer bien"],
        "scorpio": ["Comparte lo que usualmente guardas en las profundidades", "Permite que alguien vea tu vulnerabilidad"],
        "sagittarius": ["Expande tu horizonte - viaje, libro, nuevas personas", "Comparte lo que sabes - fortalecerá tu posición"],
        "capricorn": ["Permítete descansar sin culpa", "Haz algo sin sentido placentero que no te acerque a ningún objetivo"],
        "aquarius": ["Conéctate con alguien a nivel emocional, no solo intelectual", "Permítete ser ordinario, no único, al menos una hora"],
        "pisces": ["Encarna al menos una pequeña parte de tu sueño en materia", "Establece un límite específico en las relaciones"],
    },
    "id": {
        "aries": ["Mulai apa yang telah kamu tunda - sekarang adalah waktunya", "Beri dirimu izin untuk bertindak impulsif setidaknya sekali minggu ini"],
        "taurus": ["Buat sesuatu yang indah dengan tanganmu - itu meditasimu", "Izinkan dirimu kesenangan tanpa rasa bersalah atau pembenaran"],
        "gemini": ["Bicara dengan seseorang yang belum kamu komunikasi dalam beberapa waktu - memperbarui koneksi memberi energi", "Baca sesuatu yang benar-benar di luar bidangmu"],
        "cancer": ["Izinkan dirimu untuk tidak kuat setidaknya satu hari", "Buat ruang di mana kamu bisa rentan dengan aman"],
        "leo": ["Lakukan sesuatu hanya untuk dirimu sendiri, bukan untuk penonton", "Izinkan dirimu terlihat persis seperti dirimu, tanpa topeng"],
        "virgo": ["Lepaskan satu tugas yang 'seharusnya' dilakukan dengan sempurna", "Izinkan dirimu sehari tanpa daftar dan rencana"],
        "libra": ["Katakan 'tidak' pada apa yang tidak beresonansi, bahkan jika itu membuat seseorang kesal", "Habiskan waktu sendirian dengan dirimu sendiri, tanpa perlu disukai"],
        "scorpio": ["Bagikan apa yang biasanya kamu simpan di kedalaman", "Izinkan seseorang melihat kerentananmu"],
        "sagittarius": ["Perluas cakrawalamu - perjalanan, buku, orang baru", "Bagikan apa yang kamu tahu - itu akan memperkuat posisimu"],
        "capricorn": ["Izinkan dirimu istirahat tanpa rasa bersalah", "Lakukan sesuatu yang menyenangkan tanpa makna yang tidak membawamu lebih dekat ke tujuan apa pun"],
        "aquarius": ["Terhubung dengan seseorang pada tingkat emosional, bukan hanya intelektual", "Izinkan dirimu menjadi biasa, tidak unik, setidaknya satu jam"],
        "pisces": ["Wujudkan setidaknya sebagian kecil dari mimpimu ke dalam materi", "Tetapkan satu batasan spesifik dalam hubungan"],
    },
    "de": {
        "aries": ["Beginne, was du aufgeschoben hast - jetzt ist die Zeit", "Gib dir die Erlaubnis, mindestens einmal diese Woche impulsiv zu handeln"],
        "taurus": ["Erschaffe etwas Schönes mit deinen Händen - das ist deine Meditation", "Erlaube dir Vergnügen ohne Schuld oder Rechtfertigung"],
        "gemini": ["Sprich mit jemandem, mit dem du eine Weile nicht kommuniziert hast - Verbindungen erneuern gibt Energie", "Lies etwas völlig außerhalb deines Bereichs"],
        "cancer": ["Erlaube dir, mindestens einen Tag nicht stark zu sein", "Schaffe einen Raum, wo du sicher verletzlich sein kannst"],
        "leo": ["Tue etwas nur für dich selbst, nicht für ein Publikum", "Erlaube dir, genau so sichtbar zu sein, wie du bist, ohne Maske"],
        "virgo": ["Lass eine Aufgabe los, die 'sollte' perfekt gemacht werden", "Erlaube dir einen Tag ohne Listen und Pläne"],
        "libra": ["Sage 'nein' zu dem, was nicht resoniert, auch wenn es jemanden verärgert", "Verbringe Zeit allein mit dir selbst, ohne gemocht werden zu müssen"],
        "scorpio": ["Teile, was du normalerweise in der Tiefe hältst", "Erlaube jemandem, deine Verletzlichkeit zu sehen"],
        "sagittarius": ["Erweitere deinen Horizont - Reise, Buch, neue Menschen", "Teile, was du weißt - es wird deine Position stärken"],
        "capricorn": ["Erlaube dir Ruhe ohne Schuld", "Tue etwas sinnlos Angenehmes, das dich keinem Ziel näher bringt"],
        "aquarius": ["Verbinde dich mit jemandem auf emotionaler Ebene, nicht nur intellektuell", "Erlaube dir, mindestens eine Stunde gewöhnlich, nicht einzigartig zu sein"],
        "pisces": ["Verkörpere zumindest einen kleinen Teil deines Traums in Materie", "Setze eine spezifische Grenze in Beziehungen"],
    },
    "pt": {
        "aries": ["Comece o que você tem adiado - agora é a hora", "Dê a si mesmo permissão para agir impulsivamente pelo menos uma vez esta semana"],
        "taurus": ["Crie algo bonito com suas mãos - é sua meditação", "Permita-se prazer sem culpa ou justificativa"],
        "gemini": ["Converse com alguém com quem você não se comunicou há algum tempo - renovar conexões dá energia", "Leia algo completamente fora da sua área"],
        "cancer": ["Permita-se não ser forte por pelo menos um dia", "Crie um espaço onde você possa ser vulnerável com segurança"],
        "leo": ["Faça algo apenas para você, não para uma audiência", "Permita-se ser visível exatamente como você é, sem máscara"],
        "virgo": ["Deixe ir uma tarefa que 'deveria' ser feita perfeitamente", "Permita-se um dia sem listas e planos"],
        "libra": ["Diga 'não' ao que não ressoa, mesmo que perturbe alguém", "Passe tempo sozinho com você mesmo, sem precisar ser gostado"],
        "scorpio": ["Compartilhe o que você normalmente guarda nas profundezas", "Permita que alguém veja sua vulnerabilidade"],
        "sagittarius": ["Expanda seu horizonte - viagem, livro, novas pessoas", "Compartilhe o que você sabe - isso fortalecerá sua posição"],
        "capricorn": ["Permita-se descansar sem culpa", "Faça algo sem sentido agradável que não te aproxime de nenhum objetivo"],
        "aquarius": ["Conecte-se com alguém em nível emocional, não apenas intelectual", "Permita-se ser comum, não único, por pelo menos uma hora"],
        "pisces": ["Encarne pelo menos uma pequena parte do seu sonho em matéria", "Estabeleça um limite específico nos relacionamentos"],
    },
}

# Цитаты
QUOTES = {
    "ru": [
        "Ты не сложный - ты многогранный",
        "Твоя чувствительность - это сила, а не слабость",
        "Нормально не знать всех ответов",
        "Твои желания имеют право быть",
        "Ты не обязан быть понятым всеми",
        "Иногда лучший выбор - это не выбирать сейчас",
        "Твоя усталость реальна и заслуживает уважения",
    ],
    "en": [
        "You're not complicated - you're multifaceted",
        "Your sensitivity is strength, not weakness",
        "It's okay not to have all the answers",
        "Your desires have the right to exist",
        "You don't have to be understood by everyone",
        "Sometimes the best choice is not to choose now",
        "Your tiredness is real and deserves respect",
    ],
    "es": [
        "No eres complicado - eres multifacético",
        "Tu sensibilidad es fuerza, no debilidad",
        "Está bien no tener todas las respuestas",
        "Tus deseos tienen derecho a existir",
        "No tienes que ser entendido por todos",
        "A veces la mejor elección es no elegir ahora",
        "Tu cansancio es real y merece respeto",
    ],
    "id": [
        "Kamu tidak rumit - kamu multifaset",
        "Sensitivitasmu adalah kekuatan, bukan kelemahan",
        "Tidak apa-apa tidak memiliki semua jawaban",
        "Keinginanmu berhak ada",
        "Kamu tidak harus dipahami oleh semua orang",
        "Kadang pilihan terbaik adalah tidak memilih sekarang",
        "Kelelahanmu nyata dan layak dihormati",
    ],
    "de": [
        "Du bist nicht kompliziert - du bist vielschichtig",
        "Deine Sensibilität ist Stärke, keine Schwäche",
        "Es ist okay, nicht alle Antworten zu haben",
        "Deine Wünsche haben das Recht zu existieren",
        "Du musst nicht von allen verstanden werden",
        "Manchmal ist die beste Wahl, jetzt nicht zu wählen",
        "Deine Müdigkeit ist real und verdient Respekt",
    ],
    "pt": [
        "Você não é complicado - você é multifacetado",
        "Sua sensibilidade é força, não fraqueza",
        "Está tudo bem não ter todas as respostas",
        "Seus desejos têm o direito de existir",
        "Você não precisa ser entendido por todos",
        "Às vezes a melhor escolha é não escolher agora",
        "Seu cansaço é real e merece respeito",
    ],
}

# ---------------------------------------------------------------------------
# Функции для сборки блоков
# ---------------------------------------------------------------------------

def _header(u:dict, sign_code:Optional[str], lang:str)->str:
    sign = sign_code or sun_sign_from_date(u.get("birth_date")) or ""
    sign_name = ZOD_NAMES.get(lang, ZOD_NAMES["en"]).get(sign, "-")
    emoji = SIGN_EMOJI.get(sign, "")
    gender_raw = (u.get("gender") or "").strip()
    gender_txt = _map_gender(gender_raw, lang) if gender_raw else None
    
    t = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    
    info_lines = []
    if sign:
        info_lines.append(f"{t['you_are']} {emoji} {sign_name}")
    if gender_txt:
        info_lines.append(f"{t['gender']}: {gender_txt}")
    if sign:
        rulers = RULERS.get(lang, RULERS["en"]).get(sign, [])
        if rulers:
            info_lines.append(t["rulers"] + ": " + ", ".join(rulers))
    
    # Логика для асцендента
    asc_line = ""
    if u.get("birth_city"):
        asc_code = approx_asc_sign(u)
        if asc_code:
            asc_phrase = ASC_PHRASES.get(lang, ASC_PHRASES["en"]).get(asc_code, "known")
            asc_line = f"\n\n{t['ascendant']} {asc_phrase} (≈)"
    else:
        # Если нет полного онбординга, показываем подсказку
        asc_line = f"\n\n💫 {t['ascendant_hint']}"
    
    return "\n".join(info_lines) + asc_line

def _energy(u:dict, r:_R, sign:Optional[str], lang:str)->str:
    energy_texts = SIGN_ENERGY.get(lang, SIGN_ENERGY["en"])
    fallbacks = {
        "ru": "Ты живёшь в своём ритме - и тебе не нужно за это извиняться.",
        "en": "You live at your own pace-and you don't need to apologize for it.",
        "es": "Vives a tu propio ritmo, y no necesitas disculparte por ello.",
        "id": "Kamu hidup dengan kecepatanmu sendiri-dan kamu tidak perlu meminta maaf karenanya.",
        "de": "Du lebst in deinem eigenen Tempo-und du musst dich nicht dafür entschuldigen.",
        "pt": "Você vive no seu próprio ritmo-e não precisa se desculpar por isso.",
    }
    txt = energy_texts.get(sign or "", fallbacks.get(lang, fallbacks["en"]))
    headers = {
        "ru": "💫 Как ты звучишь для мира",
        "en": "💫 How you sound to the world",
        "es": "💫 Cómo suenas para el mundo",
        "id": "💫 Bagaimana kamu terdengar bagi dunia",
        "de": "💫 Wie du auf die Welt wirkst",
        "pt": "💫 Como você soa para o mundo",
    }
    return headers.get(lang, headers["en"]) + "\n" + txt

def _element(u:dict, r:_R, sign:Optional[str], lang:str)->str:
    elem = ELEMENT.get(sign or "", "")
    element_texts = SIGN_ELEMENT.get(lang, SIGN_ELEMENT["en"])
    headers = {
        "ru": {"air":"🜁 Твоя стихия - Воздух","earth":"🜃 Твоя стихия - Земля","fire":"🜂 Твоя стихия - Огонь","water":"🜄 Твоя стихия - Вода"},
        "en": {"air":"🜁 Your element - Air","earth":"🜃 Your element - Earth","fire":"🜂 Your element - Fire","water":"🜄 Your element - Water"},
        "es": {"air":"🜁 Tu elemento - Aire","earth":"🜃 Tu elemento - Tierra","fire":"🜂 Tu elemento - Fuego","water":"🜄 Tu elemento - Agua"},
        "id": {"air":"🜁 Elemenmu - Udara","earth":"🜃 Elemenmu - Bumi","fire":"🜂 Elemenmu - Api","water":"🜄 Elemenmu - Air"},
        "de": {"air":"🜁 Dein Element - Luft","earth":"🜃 Dein Element - Erde","fire":"🜂 Dein Element - Feuer","water":"🜄 Dein Element - Wasser"},
        "pt": {"air":"🜁 Seu elemento - Ar","earth":"🜃 Seu elemento - Terra","fire":"🜂 Seu elemento - Fogo","water":"🜄 Seu elemento - Água"},
    }
    if not elem:
        fallbacks = {
            "ru": "🜁 Твоя стихия\nТы подстраиваешься под сезон - это тоже талант.",
            "en": "🜁 Your element\nYou adapt to the season-that's also a talent.",
            "es": "🜁 Tu elemento\nTe adaptas a la estación-eso también es un talento.",
            "id": "🜁 Elemenmu\nKamu beradaptasi dengan musim-itu juga bakat.",
            "de": "🜁 Dein Element\nDu passt dich der Jahreszeit an-das ist auch ein Talent.",
            "pt": "🜁 Seu elemento\nVocê se adapta à estação-isso também é um talento.",
        }
        return fallbacks.get(lang, fallbacks["en"])
    header = headers.get(lang, headers["en"]).get(elem, "")
    return header + "\n" + element_texts.get(elem, "")

def _superpower(u:dict, r:_R, sign:Optional[str], lang:str)->str:
    superpower_texts = SIGN_SUPERPOWER.get(lang, SIGN_SUPERPOWER["en"])
    fallbacks = {
        "ru": "замечать важное и отбрасывать остальное",
        "en": "notice what matters and discard the rest",
        "es": "notar lo que importa y descartar el resto",
        "id": "memperhatikan apa yang penting dan membuang sisanya",
        "de": "bemerken, was wichtig ist, und den Rest verwerfen",
        "pt": "notar o que importa e descartar o resto",
    }
    txt = superpower_texts.get(sign or "", fallbacks.get(lang, fallbacks["en"]))
    headers = {
        "ru": "🌿 Твоя суперсила",
        "en": "🌿 Your superpower",
        "es": "🌿 Tu superpoder",
        "id": "🌿 Kekuatan supermu",
        "de": "🌿 Deine Superkraft",
        "pt": "🌿 Seu superpoder",
    }
    if lang == "de":
        txt_formatted = txt
        if txt_formatted and not txt_formatted[0].isupper():
            txt_formatted = txt_formatted[0].upper() + txt_formatted[1:] if len(txt_formatted) > 1 else txt_formatted.upper()
    else:
        txt_formatted = txt.capitalize()
    return headers.get(lang, headers["en"]) + "\n" + txt_formatted + "."

def _synergy(sign:Optional[str], lang:str)->str:
    synergy_data = SIGN_SYNERGY.get(lang, SIGN_SYNERGY["en"])
    intro = synergy_data.get("intro", "You're best understood by")
    outro = synergy_data.get("outro", "And with {} brings useful sparks")
    headers = {
        "ru": "🤝 Синергия знаков",
        "en": "🤝 Sign synergy",
        "es": "🤝 Sinergia de signos",
        "id": "🤝 Sinergi tanda",
        "de": "🤝 Zeichen-Synergie",
        "pt": "🤝 Sinergia de signos",
    }
    fallback_endings = {
        "ru": "все, кто ценит подлинность",
        "en": "all who value authenticity",
        "es": "todos los que valoran la autenticidad",
        "id": "semua yang menghargai keaslian",
        "de": "alle, die Authentizität schätzen",
        "pt": "todos que valorizam a autenticidade",
    }
    if not sign or sign not in synergy_data:
        return headers.get(lang, headers["en"]) + "\n" + intro + " - " + fallback_endings.get(lang, fallback_endings["en"]) + "."
    info = synergy_data[sign]
    best = info.get("best", [])
    spark = info.get("spark", "")
    parts = [intro + " - " + ", ".join(best) + "."]
    if spark:
        parts.append(outro.format(spark) + ".")
    return headers.get(lang, headers["en"]) + "\n" + " ".join(parts)

def _love(u:dict, r:_R, sign:Optional[str], lang:str)->Optional[str]:
    love_data = {
        "ru": {
            "libra": "Тебе важно, чтобы тебя уважали и красиво с тобой говорили. Любовь для тебя - это диалог и уважение.",
            "taurus": "Ты любишь телом, домом и заботой. С тобой хочется остаться.",
            "aquarius": "Тебе нужен партнёр-друг, с которым можно говорить о будущем и не притворяться.",
            "fallback": "Честность важна для тебя, и ощущение 'мы на одной стороне'.",
            "asc_taurus": " Асцендент в Тельце добавляет телесности и уюта: общие ритуалы, еда, касания.",
            "asc_gemini": " Асцендент в Близнецах добавляет разговорчивости: живые переписки и шутки для тебя важны.",
            "header": "💞 Твоя любовь",
        },
        "en": {
            "libra": "It's important for you to be respected and spoken to beautifully. Love for you is dialogue and respect.",
            "taurus": "You love with body, home, and care. People want to stay with you.",
            "aquarius": "You need a partner-friend with whom you can talk about the future and not pretend.",
            "fallback": "Honesty matters to you and the feeling of 'we're on the same side'.",
            "asc_taurus": " Ascendant in Taurus adds physicality and coziness: shared rituals, food, touch.",
            "asc_gemini": " Ascendant in Gemini adds talkativeness: lively texting and jokes matter to you.",
            "header": "💞 Your love",
        },
        "es": {
            "libra": "Es importante para ti que te respeten y te hablen hermosamente. El amor para ti es diálogo y respeto.",
            "taurus": "Amas con cuerpo, hogar y cuidado. La gente quiere quedarse contigo.",
            "aquarius": "Necesitas un compañero-amigo con quien puedas hablar sobre el futuro y no fingir.",
            "fallback": "La honestidad te importa y la sensación de 'estamos del mismo lado'.",
            "asc_taurus": " Ascendente en Tauro añade físico y comodidad: rituales compartidos, comida, contacto.",
            "asc_gemini": " Ascendente en Géminis añade conversación: los mensajes vivos y las bromas te importan.",
            "header": "💞 Tu amor",
        },
        "id": {
            "libra": "Penting bagimu untuk dihormati dan diajak bicara dengan indah. Cinta bagimu adalah dialog dan rasa hormat.",
            "taurus": "Kamu mencintai dengan tubuh, rumah, dan perhatian. Orang ingin tinggal bersamamu.",
            "aquarius": "Kamu butuh pasangan-teman dengan siapa kamu bisa bicara tentang masa depan dan tidak berpura-pura.",
            "fallback": "Kejujuran penting bagimu dan perasaan 'kita di sisi yang sama'.",
            "asc_taurus": " Ascendant di Taurus menambahkan fisik dan kenyamanan: ritual bersama, makanan, sentuhan.",
            "asc_gemini": " Ascendant di Gemini menambahkan kecerewetan: pesan yang hidup dan lelucon penting bagimu.",
            "header": "💞 Cintamu",
        },
        "de": {
            "libra": "Es ist dir wichtig, dass man dich respektiert und schön mit dir spricht. Liebe bedeutet für dich Dialog und Respekt.",
            "taurus": "Du liebst mit Körper, Zuhause und Fürsorge. Menschen wollen bei dir bleiben.",
            "aquarius": "Du brauchst einen Partner-Freund, mit dem du über die Zukunft sprechen kannst, ohne dich zu verstellen.",
            "fallback": "Ehrlichkeit ist dir wichtig und das Gefühl 'wir sind auf derselben Seite'.",
            "asc_taurus": " Aszendent in Stier fügt Körperlichkeit und Gemütlichkeit hinzu: gemeinsame Rituale, Essen, Berührung.",
            "asc_gemini": " Aszendent in Zwillinge fügt Gesprächigkeit hinzu: lebendige Nachrichten und Witze sind dir wichtig.",
            "header": "💞 Deine Liebe",
        },
        "pt": {
            "libra": "É importante para você que te respeitem e falem lindamente. Amor para você é diálogo e respeito.",
            "taurus": "Você ama com corpo, casa e cuidado. As pessoas querem ficar com você.",
            "aquarius": "Você precisa de um parceiro-amigo com quem possa falar sobre o futuro e não fingir.",
            "fallback": "Honestidade importa para você e a sensação de 'estamos do mesmo lado'.",
            "asc_taurus": " Ascendente em Touro adiciona fisicalidade e aconchego: rituais compartilhados, comida, toque.",
            "asc_gemini": " Ascendente em Gêmeos adiciona conversa: mensagens vivas e piadas importam para você.",
            "header": "💞 Seu amor",
        },
    }
    data = love_data.get(lang, love_data["en"])
    asc = None
    if u.get("birth_city"):
        asc = approx_asc_sign(u)
    base = data.get(sign or "", data["fallback"])
    extra = ""
    if asc == "taurus":
        extra = data["asc_taurus"]
    elif asc == "gemini":
        extra = data["asc_gemini"]
    return data["header"] + "\n" + base + extra

def _planet_pulse(u:dict, r:_R, sign:Optional[str], lang:str)->Optional[str]:
    if not r.sample([1],1):
        return None
    rulers = RULERS.get(lang, RULERS["en"]).get(sign or "", [])
    if not rulers:
        return None
    pulse_data = {
        "ru": ("🪙 Планетный импульс\nСейчас на тебя мягко давят: {}. Используй моменты ясности - они будут короткими."),
        "en": ("🪙 Planetary pulse\nRight now you're softly pressed by: {}. Use moments of clarity - they'll be brief."),
        "es": ("🪙 Pulso planetario\nAhora te presionan suavemente: {}. Usa momentos de claridad - serán breves."),
        "id": ("🪙 Denyut planet\nSekarang kamu ditekan lembut oleh: {}. Gunakan momen kejernihan - mereka akan singkat."),
        "de": ("🪙 Planetenimpuls\nGerade jetzt drückt dich sanft: {}. Nutze Momente der Klarheit - sie werden kurz sein."),
        "pt": ("🪙 Pulso planetário\nAgora você está sendo pressionado suavemente por: {}. Use momentos de clareza - eles serão breves."),
    }
    template = pulse_data.get(lang, pulse_data["en"])
    return template.format(", ".join(rulers))

def _mission(u:dict, r:_R, sign:Optional[str], lang:str)->str:
    mission_texts = SIGN_MISSION.get(lang, SIGN_MISSION["en"])
    fallbacks = {
        "ru": "Ты здесь, чтобы быть собой и показывать это другим.",
        "en": "You're here to be yourself and show it to others.",
        "es": "Estás aquí para ser tú mismo y mostrarlo a los demás.",
        "id": "Kamu di sini untuk menjadi dirimu sendiri dan menunjukkannya kepada orang lain.",
        "de": "Du bist hier, um du selbst zu sein und es anderen zu zeigen.",
        "pt": "Você está aqui para ser você mesmo e mostrar isso aos outros.",
    }
    txt = mission_texts.get(sign or "", fallbacks.get(lang, fallbacks["en"]))
    headers = {
        "ru": "🪐 Твоя миссия",
        "en": "🪐 Your mission",
        "es": "🪐 Tu misión",
        "id": "🪐 Misimu",
        "de": "🪐 Deine Mission",
        "pt": "🪐 Sua missão",
    }
    return headers.get(lang, headers["en"]) + "\n" + txt

def _shadow(u:dict, r:_R, sign:Optional[str], lang:str)->str:
    shadow_texts = SIGN_SHADOW.get(lang, SIGN_SHADOW["en"])
    fallbacks = {
        "ru": "Не подменяй настоящее желание идеей 'как должно быть'.",
        "en": "Don't replace genuine desire with the idea of 'how it should be'.",
        "es": "No reemplaces el deseo genuino con la idea de 'cómo debería ser'.",
        "id": "Jangan ganti keinginan asli dengan ide 'bagaimana seharusnya'.",
        "de": "Ersetze echtes Verlangen nicht durch die Idee von 'wie es sein sollte'.",
        "pt": "Não substitua o desejo genuíno pela ideia de 'como deveria ser'.",
    }
    txt = shadow_texts.get(sign or "", fallbacks.get(lang, fallbacks["en"]))
    headers = {
        "ru": "🌗 Тень и свет",
        "en": "🌗 Shadow and light",
        "es": "🌗 Sombra y luz",
        "id": "🌗 Bayangan dan cahaya",
        "de": "🌗 Schatten und Licht",
        "pt": "🌗 Sombra e luz",
    }
    return headers.get(lang, headers["en"]) + "\n" + txt

def _advice(u:dict, r:_R, sign:Optional[str], lang:str)->str:
    advice_texts = SIGN_DEEP_MONTH.get(lang, SIGN_DEEP_MONTH["en"])
    fallbacks = {
        "ru": [
            "Сделай честный шаг для себя - даже если это неудобно для кого-то.",
            "Оставь время, где ты никому не отвечаешь и не объясняешься.",
        ],
        "en": [
            "Take an honest step for yourself-even if it's inconvenient for someone.",
            "Leave time where you don't answer or explain to anyone.",
        ],
        "es": [
            "Da un paso honesto para ti, incluso si es inconveniente para alguien.",
            "Deja tiempo donde no respondas ni expliques a nadie.",
        ],
        "id": [
            "Ambil langkah jujur untuk dirimu sendiri-bahkan jika itu tidak nyaman bagi seseorang.",
            "Tinggalkan waktu di mana kamu tidak menjawab atau menjelaskan kepada siapa pun.",
        ],
        "de": [
            "Mache einen ehrlichen Schritt für dich selbst - auch wenn es für jemanden unbequem ist.",
            "Lass dir Zeit, wo du niemandem antwortest oder dich erklärst.",
        ],
        "pt": [
            "Dê um passo honesto para si mesmo-mesmo que seja inconveniente para alguém.",
            "Deixe tempo onde você não responde ou explica para ninguém.",
        ],
    }
    tips = advice_texts.get(sign or "", fallbacks.get(lang, fallbacks["en"]))
    headers = {
        "ru": "🌠 Глубокая настройка месяца",
        "en": "🌠 Deep month tuning",
        "es": "🌠 Ajuste profundo del mes",
        "id": "🌠 Penyetelan bulan mendalam",
        "de": "🌠 Tiefe Monatsausrichtung",
        "pt": "🌠 Sintonia profunda mensal",
    }
    return headers.get(lang, headers["en"]) + "\n" + "\n".join("- " + t for t in tips)

def _quote(u:dict, r:_R, sign:Optional[str], lang:str)->str:
    pool = QUOTES.get(lang, QUOTES["en"])
    headers = {
        "ru": "💬 Цитата звёзд",
        "en": "💬 Quote from the stars",
        "es": "💬 Cita de las estrellas",
        "id": "💬 Kutipan dari bintang",
        "de": "💬 Zitat der Sterne",
        "pt": "💬 Citação das estrelas",
    }
    return headers.get(lang, headers["en"]) + "\n" + r.choice(pool)

# ---------------------------------------------------------------------------
# Основная функция сборки
# ---------------------------------------------------------------------------

def build_cosmic_portrait(u:dict)->str:
    lang = (u.get("lang") or u.get("language") or "ru").lower()
    if lang not in ["ru", "en", "es", "id", "de", "pt"]:
        lang = "en"
    
    sign = (u.get("zodiac_sign") or "").strip() or sun_sign_from_date(u.get("birth_date")) or ""
    seed = f"{u.get('id') or ''}|{u.get('name') or ''}|{u.get('birth_date') or ''}|{sign}"
    r = _R(seed)

    parts = [
        _header(u, sign, lang),
        _energy(u, r, sign, lang),
        _element(u, r, sign, lang),
        _superpower(u, r, sign, lang),
        _synergy(sign, lang),
        _love(u, r, sign, lang),
    ]
    pp = _planet_pulse(u, r, sign, lang)
    if pp:
        parts.append(pp)
    parts.append(_mission(u, r, sign, lang))
    parts.append(_shadow(u, r, sign, lang))
    parts.append(_advice(u, r, sign, lang))
    parts.append(_quote(u, r, sign, lang))
    return "\n\n".join(parts).strip()

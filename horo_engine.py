from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional, Tuple, Dict

# пытаемся использовать Swiss Ephemeris; если нет — дадим мягкий фолбэк
try:
    import swisseph as swe  # macOS: пакет называется swisseph
except Exception:
    swe = None  # гороскоп всё равно соберем, просто без точной фазы

# ---------- локализация знаков ----------
SIGNS_EN = [
    "aries","taurus","gemini","cancer","leo","virgo",
    "libra","scorpio","sagittarius","capricorn","aquarius","pisces"
]

SIGNS_LOC: Dict[str, Dict[str, Dict[str,str]]] = {
    # nom — как знак называется сам по себе, prep — «в ком/чем» (Солнце в Деве)
    "ru": {
        "nom": {
            "aries":"Овен","taurus":"Телец","gemini":"Близнецы","cancer":"Рак",
            "leo":"Лев","virgo":"Дева","libra":"Весы","scorpio":"Скорпион",
            "sagittarius":"Стрелец","capricorn":"Козерог","aquarius":"Водолей","pisces":"Рыбы",
        },
        "prep": {
            "aries":"Овне","taurus":"Тельце","gemini":"Близнецах","cancer":"Раке",
            "leo":"Льве","virgo":"Деве","libra":"Весах","scorpio":"Скорпионе",
            "sagittarius":"Стрельце","capricorn":"Козероге","aquarius":"Водолее","pisces":"Рыбах",
        },
        "sun":"Солнце","moon":"Луна","asc":"Асцендент","venus":"Венера",
        "hi":"Привет","today":"Сегодня","moon_word":"Луна","phase":"Фаза",
        "general":"Общий прогноз","money":"Финансы","love":"Любовь","health":"Здоровье",
        "warn":"Астролог предупреждает","tip":"Совет дня","affirm":"Аффирмация",
    },
    "en": {
        "nom": {k:v.title() for k,v in {
            "aries":"Aries","taurus":"Taurus","gemini":"Gemini","cancer":"Cancer",
            "leo":"Leo","virgo":"Virgo","libra":"Libra","scorpio":"Scorpio",
            "sagittarius":"Sagittarius","capricorn":"Capricorn","aquarius":"Aquarius","pisces":"Pisces",
        }.items()},
        "prep": {k:v.title() for k,v in {
            "aries":"Aries","taurus":"Taurus","gemini":"Gemini","cancer":"Cancer",
            "leo":"Leo","virgo":"Virgo","libra":"Libra","scorpio":"Scorpio",
            "sagittarius":"Sagittarius","capricorn":"Capricorn","aquarius":"Aquarius","pisces":"Pisces",
        }.items()},
        "sun":"Sun","moon":"Moon","asc":"Ascendant","venus":"Venus",
        "hi":"Hi","today":"Today","moon_word":"Moon","phase":"Phase",
        "general":"General","money":"Money","love":"Love","health":"Health",
        "warn":"Astrologer’s note","tip":"Tip of the day","affirm":"Affirmation",
    },
    "es": {
        "nom": {
            "aries":"Aries","taurus":"Tauro","gemini":"Géminis","cancer":"Cáncer",
            "leo":"Leo","virgo":"Virgo","libra":"Libra","scorpio":"Escorpio",
            "sagittarius":"Sagitario","capricorn":"Capricornio","aquarius":"Acuario","pisces":"Piscis",
        },
        "prep": {
            "aries":"Aries","taurus":"Tauro","gemini":"Géminis","cancer":"Cáncer",
            "leo":"Leo","virgo":"Virgo","libra":"Libra","scorpio":"Escorpio",
            "sagittarius":"Sagitario","capricorn":"Capricornio","aquarius":"Acuario","pisces":"Piscis",
        },
        "sun":"Sol","moon":"Luna","asc":"Ascendente","venus":"Venus",
        "hi":"¡Hola","today":"Hoy","moon_word":"Luna","phase":"Fase",
        "general":"General","money":"Finanzas","love":"Amor","health":"Salud",
        "warn":"Aviso astrológico","tip":"Consejo del día","affirm":"Afirmación",
    },
    "de": {
        "nom": {
            "aries":"Widder","taurus":"Stier","gemini":"Zwillinge","cancer":"Krebs",
            "leo":"Löwe","virgo":"Jungfrau","libra":"Waage","scorpio":"Skorpion",
            "sagittarius":"Schütze","capricorn":"Steinbock","aquarius":"Wassermann","pisces":"Fische",
        },
        "prep": {
            "aries":"Widder","taurus":"Stier","gemini":"Zwillingen","cancer":"Krebs",
            "leo":"Löwen","virgo":"Jungfrau","libra":"Waage","scorpio":"Skorpion",
            "sagittarius":"Schützen","capricorn":"Steinbock","aquarius":"Wassermann","pisces":"Fischen",
        },
        "sun":"Sonne","moon":"Mond","asc":"Aszendent","venus":"Venus",
        "hi":"Hallo","today":"Heute","moon_word":"Mond","phase":"Phase",
        "general":"Allgemein","money":"Finanzen","love":"Liebe","health":"Gesundheit",
        "warn":"Hinweis","tip":"Tagesrat","affirm":"Affirmation",
    },
    "id": {
        "nom": {
            "aries":"Aries","taurus":"Taurus","gemini":"Gemini","cancer":"Cancer",
            "leo":"Leo","virgo":"Virgo","libra":"Libra","scorpio":"Scorpio",
            "sagittarius":"Sagittarius","capricorn":"Capricorn","aquarius":"Aquarius","pisces":"Pisces",
        },
        "prep": {
            "aries":"Aries","taurus":"Taurus","gemini":"Gemini","cancer":"Cancer",
            "leo":"Leo","virgo":"Virgo","libra":"Libra","scorpio":"Scorpio",
            "sagittarius":"Sagittarius","capricorn":"Capricorn","aquarius":"Aquarius","pisces":"Pisces",
        },
        "sun":"Matahari","moon":"Bulan","asc":"Ascendant","venus":"Venus",
        "hi":"Hai","today":"Hari ini","moon_word":"Bulan","phase":"Fase",
        "general":"Umum","money":"Keuangan","love":"Cinta","health":"Kesehatan",
        "warn":"Catatan astrolog","tip":"Saran hari ini","affirm":"Afirmasi",
    },
    "pt": {
        "nom": {
            "aries":"Áries","taurus":"Touro","gemini":"Gêmeos","cancer":"Câncer",
            "leo":"Leão","virgo":"Virgem","libra":"Libra","scorpio":"Escorpião",
            "sagittarius":"Sagitário","capricorn":"Capricórnio","aquarius":"Aquário","pisces":"Peixes",
        },
        "prep": {
            "aries":"Áries","taurus":"Touro","gemini":"Gêmeos","cancer":"Câncer",
            "leo":"Leão","virgo":"Virgem","libra":"Libra","scorpio":"Escorpião",
            "sagittarius":"Sagitário","capricorn":"Capricórnio","aquarius":"Aquário","pisces":"Peixes",
        },
        "sun":"Sol","moon":"Lua","asc":"Ascendente","venus":"Vênus",
        "hi":"Olá","today":"Hoje","moon_word":"Lua","phase":"Fase",
        "general":"Geral","money":"Finanças","love":"Amor","health":"Saúde",
        "warn":"Aviso astrológico","tip":"Dica do dia","affirm":"Afirmação",
    },
}

DAYS = {
    "ru":["Понедельник","Вторник","Среда","Четверг","Пятница","Суббота","Воскресенье"],
    "en":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],
    "es":["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"],
    "de":["Montag","Dienstag","Mittwoch","Donnerstag","Freitag","Samstag","Sonntag"],
    "id":["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"],
    "pt":["Segunda","Terça","Quarta","Quinta","Sexta","Sábado","Domingo"],
}

MONTHS = {
    "ru":["января","февраля","марта","апреля","мая","июня","июля","августа","сентября","октября","ноября","декабря"],
    "en":["January","February","March","April","May","June","July","August","September","October","November","December"],
    "es":["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"],
    "de":["Januar","Februar","März","April","Mai","Juni","Juli","August","September","Oktober","November","Dezember"],
    "id":["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"],
    "pt":["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"],
}

def _loc(lang:str) -> dict:
    return SIGNS_LOC.get(lang, SIGNS_LOC["ru"])

def _sign_name(sign_en: Optional[str], lang:str, case:str="nom") -> str:
    if not sign_en:
        return "—"
    sign_en = sign_en.lower()
    d = _loc(lang)[case]
    return d.get(sign_en, sign_en.title())

def _fmt_date_now(lang:str) -> str:
    now = datetime.now()
    dname = DAYS.get(lang, DAYS["ru"])[(now.weekday())]
    month = MONTHS.get(lang, MONTHS["ru"])[now.month-1]
    if lang in ("en","de"):
        return f"{dname}, {month} {now.day}, {now.year}"
    if lang == "es":
        return f"{dname}, {now.day} {month} {now.year}"
    if lang == "pt":
        return f"{dname}, {now.day} de {month} de {now.year}"
    if lang == "id":
        return f"{dname}, {now.day} {month} {now.year}"
    # ru
    return f"{dname}, {now.day} {month} {now.year}"

def _moon_phase_now() -> Tuple[str,int]:
    """Возвращает (ключ фазы, освещённость ~0..100)."""
    if swe is None:
        return "gibbous", 75
    dt = datetime.now(timezone.utc)
    jd = swe.julday(dt.year, dt.month, dt.day,
                    dt.hour + dt.minute/60 + dt.second/3600)
    mlon = swe.calc_ut(jd, swe.MOON)[0][0]
    slon = swe.calc_ut(jd, swe.SUN)[0][0]
    diff = (mlon - slon) % 360.0
    illum = int((1 - (swe.cos(diff * 3.14159265/180))) * 50)  # ~0..100
    # фазы
    if diff < 10 or diff > 350:
        phase = "new"
    elif 10 <= diff < 80:
        phase = "waxing_crescent"
    elif 80 <= diff < 100:
        phase = "first_quarter"
    elif 100 <= diff < 170:
        phase = "waxing_gibbous"
    elif 170 <= diff < 190:
        phase = "full"
    elif 190 <= diff < 260:
        phase = "waning_gibbous"
    elif 260 <= diff < 280:
        phase = "last_quarter"
    else:
        phase = "waning_crescent"
    return phase, illum

def _phase_text(lang:str, phase_key:str) -> str:
    data = {
        "ru":{
            "new":"Новолуние — начало цикла, время намерений и планирования.",
            "waxing_crescent":"Растущий серп — мягкий старт, наращивание усилий.",
            "first_quarter":"Первая четверть — решения и действие.",
            "waxing_gibbous":"Растущая выпуклая — шлифуем детали, готовим результат.",
            "full":"Полнолуние — кульминации, ясность и эмоции.",
            "waning_gibbous":"Убывающая выпуклая — делимся опытом и завершаем.",
            "last_quarter":"Последняя четверть — пересмотр и корректировки.",
            "waning_crescent":"Стареющая Луна — отпускание, отдых и восстановление.",
        },
        "en":{
            "new":"New Moon — intentions and fresh starts.",
            "waxing_crescent":"Waxing Crescent — gentle build-up.",
            "first_quarter":"First Quarter — decisions and action.",
            "waxing_gibbous":"Waxing Gibbous — refine and prepare.",
            "full":"Full Moon — culmination and clarity.",
            "waning_gibbous":"Waning Gibbous — share and wrap up.",
            "last_quarter":"Last Quarter — review and adjust.",
            "waning_crescent":"Waning Crescent — release and rest.",
        },
        "es":{
            "new":"Luna nueva — inicios y propósitos.",
            "waxing_crescent":"Creciente — impulso suave.",
            "first_quarter":"Cuarto creciente — decisiones y acción.",
            "waxing_gibbous":"Gibosa creciente — pulir y preparar.",
            "full":"Luna llena — culminaciones y claridad.",
            "waning_gibbous":"Gibosa menguante — compartir y cerrar.",
            "last_quarter":"Cuarto menguante — revisión y ajuste.",
            "waning_crescent":"Menguante — soltar y descansar.",
        },
        "de":{
            "new":"Neumond — Absichten und Neustart.",
            "waxing_crescent":"Zunehmende Sichel — behutsamer Aufbau.",
            "first_quarter":"Erstes Viertel — Entscheidung und Handlung.",
            "waxing_gibbous":"Zunehmender Mond — Feinschliff vor dem Ergebnis.",
            "full":"Vollmond — Höhepunkt und Klarheit.",
            "waning_gibbous":"Abnehmender Mond — teilen und abschließen.",
            "last_quarter":"Letztes Viertel — prüfen und anpassen.",
            "waning_crescent":"Abnehmende Sichel — loslassen und ruhen.",
        },
        "id":{
            "new":"Bulan baru — niat dan awal segar.",
            "waxing_crescent":"Bulan sabit tumbuh — bangun perlahan.",
            "first_quarter":"Kuartal pertama — keputusan dan tindakan.",
            "waxing_gibbous":"Cembung tumbuh — haluskan dan siapkan.",
            "full":"Bulan purnama — puncak dan kejelasan.",
            "waning_gibbous":"Cembung menyusut — berbagi dan menutup.",
            "last_quarter":"Kuartal terakhir — tinjau dan sesuaikan.",
            "waning_crescent":"Sabit menyusut — lepaskan dan istirahat.",
        },
        "pt":{
            "new":"Lua nova — intenções e recomeços.",
            "waxing_crescent":"Crescente — avanço suave.",
            "first_quarter":"Quarto crescente — decisão e ação.",
            "waxing_gibbous":"Gibosa crescente — lapidar e preparar.",
            "full":"Lua cheia — culminação e clareza.",
            "waning_gibbous":"Gibosa minguante — compartilhar e concluir.",
            "last_quarter":"Quarto minguante — rever e ajustar.",
            "waning_crescent":"Minguante — soltar e descansar.",
        },
    }
    return data.get(lang, data["ru"]).get(phase_key, "")

def _username(user: dict) -> str:
    for k in ("birth_name","first_name","username"):
        v = (user or {}).get(k)
        if v: return str(v).split()[0]
    return "друг"

# ---------- ПОРТРЕТ ----------
def build_cosmic_portrait(user: dict, lang: str, chart) -> str:
    L = _loc(lang)
    name = _username(user)
    sun = getattr(chart, "sun_sign", None)
    moon = getattr(chart, "moon_sign", None)
    asc = getattr(chart, "asc_sign", None) or getattr(chart, "ascendant_sign", None)
    ven = getattr(chart, "venus_sign", None)

    sun_nom  = _sign_name(sun, lang, "nom")
    sun_prep = _sign_name(sun, lang, "prep")
    moon_prep = _sign_name(moon, lang, "prep")
    asc_nom = _sign_name(asc, lang, "nom")
    ven_prep = _sign_name(ven, lang, "prep")

    lines = []
    lines.append(f"✨ {name}, твой космический портрет готов." if lang=="ru" else
                 f"✨ {L['hi']}, {name}! Your cosmic portrait is ready." if lang=="en" else
                 f"✨ {name}, tu retrato cósmico está listo." if lang=="es" else
                 f"✨ {name}, dein kosmisches Porträt ist bereit." if lang=="de" else
                 f"✨ {name}, potret kosmismu siap." if lang=="id" else
                 f"✨ {name}, teu retrato cósmico está pronto.")

    # Заголовок «Ты — [Знак]»
    head = {
        "ru": f"Ты — ♈ {sun_nom}." if sun_nom!="—" else "Твой знак уточним позже.",
        "en": f"You are ♈ {sun_nom}." if sun_nom!="—" else "We will refine your Sun sign later.",
        "es": f"Eres ♈ {sun_nom}." if sun_nom!="—" else "Ajustaremos tu signo más tarde.",
        "de": f"Du bist ♈ {sun_nom}." if sun_nom!="—" else "Wir präzisieren dein Zeichen später.",
        "id": f"Kamu adalah ♈ {sun_nom}." if sun_nom!="—" else "Tanda akan kami lengkapi nanti.",
        "pt": f"Você é ♈ {sun_nom}." if sun_nom!="—" else "Ajustaremos seu signo depois.",
    }[lang]
    lines.append("")
    lines.append(head)

    # Солнце
    sun_line = {
        "ru": f"☀️ {L['sun']} в {sun_prep} — ядро твоей личности: как ты сияешь и в чём твой стержень.",
        "en": f"☀️ {L['sun']} in {sun_nom} — the core of your personality and vitality.",
        "es": f"☀️ {L['sun']} en {sun_nom} — el núcleo de tu personalidad y vitalidad.",
        "de": f"☀️ {L['sun']} in {sun_nom} — der Kern deiner Persönlichkeit und Lebenskraft.",
        "id": f"☀️ {L['sun']} di {sun_nom} — inti kepribadian dan vitalitasmu.",
        "pt": f"☀️ {L['sun']} em {sun_nom} — o núcleo da sua personalidade e vitalidade.",
    }[lang]
    lines.append(sun_line)

    # Луна
    moon_line = {
        "ru": f"🌙 {L['moon']} в {moon_prep} — твои эмоции, интуиция и то, что по-настоящему успокаивает.",
        "en": f"🌙 {L['moon']} in {moon and _sign_name(moon, lang) or '—'} — emotions, instincts and inner comfort.",
        "es": f"🌙 {L['moon']} en {moon and _sign_name(moon, lang) or '—'} — emociones, instintos y calma interna.",
        "de": f"🌙 {L['moon']} in {moon and _sign_name(moon, lang) or '—'} — Gefühle, Instinkte und innerer Trost.",
        "id": f"🌙 {L['moon']} di {moon and _sign_name(moon, lang) or '—'} — emosi, intuisi, dan kenyamanan batin.",
        "pt": f"🌙 {L['moon']} em {moon and _sign_name(moon, lang) or '—'} — emoções, instintos e aconchego interno.",
    }[lang]
    lines.append(moon_line)

    # Асцендент
    if asc_nom != "—":
        asc_line = {
            "ru": f"🌀 {L['asc']} в {asc_nom} — как тебя видят при знакомстве, стиль поведения и внешняя подача.",
            "en": f"🌀 {L['asc']} in {asc_nom} — first impression, behaviour and style.",
            "es": f"🌀 {L['asc']} en {asc_nom} — primera impresión, conducta y estilo.",
            "de": f"🌀 {L['asc']} in {asc_nom} — erster Eindruck, Verhalten und Stil.",
            "id": f"🌀 {L['asc']} di {asc_nom} — kesan pertama, perilaku, dan gaya.",
            "pt": f"🌀 {L['asc']} em {asc_nom} — primeira impressão, comportamento e estilo.",
        }[lang]
        lines.append(asc_line)
    else:
        # подсказка, что нужен город/время
        if lang=="ru":
            lines.append("🌀 Асцендент появится, когда укажешь точный город и время рождения.")
        elif lang=="en":
            lines.append("🌀 Add your birth city & exact time to reveal your Ascendant.")
        elif lang=="es":
            lines.append("🌀 Añade ciudad y hora exacta de nacimiento para ver tu Ascendente.")
        elif lang=="de":
            lines.append("🌀 Füge Geburtsort und genaue Zeit hinzu, um den Aszendenten zu verarbeiten.")
        elif lang=="id":
            lines.append("🌀 Tambahkan kota & waktu lahir untuk menampilkan Ascendant.")
        else:
            lines.append("🌀 Adicione cidade e hora de nascimento para ver o Ascendente.")

    # Венера
    ven_line = {
        "ru": f"💕 {L['venus']} в {ven_prep} — про любовь, вкус и магнитику отношений.",
        "en": f"💕 {L['venus']} in {ven and _sign_name(ven,lang) or '—'} — love, aesthetics and relating.",
        "es": f"💕 {L['venus']} en {ven and _sign_name(ven,lang) or '—'} — amor, estética y vínculos.",
        "de": f"💕 {L['venus']} in {ven and _sign_name(ven,lang) or '—'} — Liebe, Ästhetik und Beziehungen.",
        "id": f"💕 {L['venus']} di {ven and _sign_name(ven,lang) or '—'} — cinta, estetika, dan relasi.",
        "pt": f"💕 {L['venus']} em {ven and _sign_name(ven,lang) or '—'} — amor, estética e vínculos.",
    }[lang]
    lines.append(ven_line)

    # финальная строчка
    lines.append("")
    tail = {
        "ru":"Открой меню ниже, чтобы продолжить 🌌",
        "en":"Open the menu below to continue 🌌",
        "es":"Abre el menú de abajo para seguir 🌌",
        "de":"Öffne das Menü unten, um fortzufahren 🌌",
        "id":"Buka menu di bawah untuk lanjut 🌌",
        "pt":"Abra o menu abaixo para continuar 🌌",
    }[lang]
    lines.append(tail)
    return "\n".join(lines)

# ---------- ДНЕВНОЙ ГОРОСКОП ----------
def render_daily(user: dict, lang: str, chart) -> str:
    L = _loc(lang)
    name = _username(user)
    sun = getattr(chart, "sun_sign", None)
    moon = getattr(chart, "moon_sign", None)
    asc = getattr(chart, "asc_sign", None) or getattr(chart, "ascendant_sign", None)
    sun_nom  = _sign_name(sun, lang, "nom")
    moon_nom = _sign_name(moon, lang, "nom")
    asc_nom  = _sign_name(asc, lang, "nom")

    # дата
    date_str = _fmt_date_now(lang)

    # луна
    phase_key, illum = _moon_phase_now()
    phase_hint = _phase_text(lang, phase_key)
    moon_line = f"{L['moon_word']} — {moon_nom} · {L['phase']}: {phase_hint} (~{illum}%)."

    # блоки (по 5+ предложений; персонализируем упоминаниями знаков)
    if lang == "ru":
        general = (
            f"День помогает {sun_nom} расставить приоритеты и вернуться к тому, что действительно важно. "
            f"{name}, не торопись: лучше меньше, но точнее. "
            f"Лунный ритм в знаке {moon_nom} делает интуицию громче обычного — прислушайся к телу. "
            f"Асцендент {('в ' + asc_nom) if asc_nom!='—' else 'по твоему стилю'} добавляет оттенок, как ты проявляешься внешне — используй это в переговорах. "
            f"Доверяй фактам, но оставь место знакам: сегодня их будет больше обычного."
        )
        money = (
            f"Финансовые идеи принесут результат, если проверишь цифры и сроки. "
            f"Избегай импульсивных покупок — особенно в онлайн-магазинах. "
            f"Хороший день для ревизии подписок, тарифов и мелких расходов. "
            f"Если обсуждаешь оплату или бюджет — готовь варианты и аргументы. "
            f"Ставь реалистичную цель на неделю и сделай первый шаг уже сегодня."
        )
        love = (
            f"В любви важны простота и ясность намерений. "
            f"Партнёру будет ценно услышать, что ты чувствуешь и чего хочешь. "
            f"Если ты в поиске — обрати внимание на людей из круга интересов: общие темы разожгут искру. "
            f"В долгих отношениях пригодится совместный план на ближайший месяц. "
            f"Маленький ритуал нежности вечером усилит взаимное тепло."
        )
        health = (
            f"Тело откликается на мягкую дисциплину: вода, прогулка, растяжка. "
            f"Сон сегодня особенно важен — постарайся лечь чуть раньше. "
            f"Минимум сахара и максимум простых продуктов помогут стабилизировать фон. "
            f"Если чувствуешь напряжение — дыхание по счёту 4-4-6 быстро вернёт баланс. "
            f"Не перегружай график: один перерыв в середине дня — обязательный."
        )
        warn = (
            f"Слова сильнее, чем кажутся — избегай категоричности. "
            f"Не подменяй требовательность к себе критикой, она выжигает ресурс. "
            f"Ревность к успехам других — сигнал заняться собственным фокусом. "
            f"Отложи решения, где ставки высоки и фактов мало. "
            f"И помни: молчание иногда тоже ответ."
        )
        tip = (
            f"Запиши три дела, которые реально улучшат твою неделю, и сделай одно. "
            f"Остальное — бонус."
        )
        affirm = "«Я действую спокойно и последовательно. Моё время и энергия — мои союзники»."
    elif lang == "es":
        general = (
            f"El día ayuda a {sun_nom} a ordenar prioridades y volver a lo esencial. "
            f"{name}, no corras: mejor menos, pero con precisión. "
            f"La Luna en {moon_nom} amplifica la intuición: escucha a tu cuerpo. "
            f"El Ascendente {asc_nom if asc_nom!='—' else ''} matiza tu presencia pública — aprovéchalo al comunicar. "
            f"Confía en los hechos y deja espacio a las señales."
        )
        money = (
            f"Revisa números, plazos y comisiones. "
            f"Evita compras impulsivas. "
            f"Buen día para renegociar tarifas o depurar gastos pequeños. "
            f"Si discutes presupuestos, prepara alternativas y justificaciones. "
            f"Define un objetivo realista para la semana y empieza hoy."
        )
        love = (
            f"En el amor, claridad y ternura. "
            f"Tu pareja necesita escuchar lo que sientes y deseas. "
            f"Si buscas, mira en grupos afines: los intereses comunes encienden la chispa. "
            f"En relaciones estables, planeen algo juntos para este mes. "
            f"Un pequeño gesto por la noche refuerza la conexión."
        )
        health = (
            f"Cuerpo pide disciplina suave: agua, paseo, estiramientos. "
            f"Prioriza el descanso nocturno. "
            f"Menos azúcar y comida simple estabilizan la energía. "
            f"Respirar 4-4-6 reduce la tensión. "
            f"No sobrecargues la agenda: haz una pausa a mitad del día."
        )
        warn = (
            f"Evita palabras tajantes. "
            f"No confundas exigencia con dureza. "
            f"La comparación con otros drena tu foco. "
            f"Pospone decisiones críticas si faltan datos. "
            f"El silencio también comunica."
        )
        tip = "Escribe tres acciones que mejoren tu semana y haz una hoy."
        affirm = "«Camino con calma y constancia. Mi tiempo y mi energía son aliados»."
    elif lang == "en":
        general = (
            f"The day helps {sun_nom} set priorities and return to essentials. "
            f"{name}, go slow and precise. "
            f"The Moon in {moon_nom} amplifies intuition — listen to your body. "
            f"Ascendant {asc_nom if asc_nom!='—' else ''} shades how you show up — use it in conversations. "
            f"Trust facts, leave room for signs."
        )
        money = (
            f"Review numbers, deadlines and fees. "
            f"Avoid impulsive purchases. "
            f"Great for renegotiating subscriptions and trimming small expenses. "
            f"If you discuss budgets, prepare options and reasoning. "
            f"Set a realistic weekly target and make the first move today."
        )
        love = (
            f"In love, clarity and kindness matter. "
            f"Say what you feel and need. "
            f"If single, look where your interests live — shared topics spark. "
            f"In long-term bonds, plan one concrete step together. "
            f"A small evening ritual warms the connection."
        )
        health = (
            f"Gentle discipline: hydration, walk, stretching. "
            f"Prioritize sleep. "
            f"Less sugar, simpler food — steadier energy. "
            f"Use 4-4-6 breathing to release tension. "
            f"Keep a midday pause."
        )
        warn = (
            f"Watch categorical statements. "
            f"Don’t turn self-demand into self-criticism. "
            f"Comparison drains focus. "
            f"Postpone high-stakes decisions if data is thin. "
            f"Silence can be an answer."
        )
        tip = "List three actions to improve your week and do one today."
        affirm = "“I move calmly and consistently. My time and energy are allies.”"
    elif lang == "de":
        general = (
            f"Der Tag hilft {sun_nom}, Prioritäten zu setzen und zum Wesentlichen zurückzukehren. "
            f"{name}, langsam und präzise ist besser. "
            f"Der Mond in {moon_nom} verstärkt die Intuition — höre auf den Körper. "
            f"Der Aszendent {asc_nom if asc_nom!='—' else ''} färbt deinen Auftritt — nutze das im Gespräch. "
            f"Vertraue Fakten und achte auf Zeichen."
        )
        money = (
            f"Zahlen, Fristen, Gebühren prüfen. "
            f"Keine Impulskäufe. "
            f"Gut für Tarifverhandlungen und kleine Ausgaben kürzen. "
            f"Bei Budgetgesprächen: Optionen und Begründungen vorbereiten. "
            f"Setze ein realistisches Wochenziel und beginne heute."
        )
        love = (
            f"Klarheit und Zärtlichkeit zählen. "
            f"Sag, was du fühlst und brauchst. "
            f"Singles finden Funken dort, wo gemeinsame Interessen sind. "
            f"In festen Beziehungen: ein konkreter Plan für diesen Monat. "
            f"Ein kleines Abendritual wärmt die Verbindung."
        )
        health = (
            f"Sanfte Disziplin: Wasser, Spaziergang, Dehnung. "
            f"Schlaf priorisieren. "
            f"Weniger Zucker, einfache Kost — stabilere Energie. "
            f"Atmen 4-4-6 baut Spannung ab. "
            f"Mittagspause nicht vergessen."
        )
        warn = (
            f"Vermeide kategorische Aussagen. "
            f"Strenge nicht mit Härte verwechseln. "
            f"Vergleiche rauben Fokus. "
            f"Hochriskante Entscheidungen verschieben, wenn Daten fehlen. "
            f"Schweigen spricht auch."
        )
        tip = "Schreibe drei Taten für diese Woche und erledige heute eine."
        affirm = "„Ich handle ruhig und konsequent. Zeit und Energie sind Verbündete.“"
    elif lang == "id":
        general = (
            f"Hari ini membantu {sun_nom} menata prioritas dan kembali ke inti. "
            f"{name}, berjalanlah pelan namun presisi. "
            f"Bulan di {moon_nom} menajamkan intuisi — dengarkan tubuhmu. "
            f"Ascendant {asc_nom if asc_nom!='—' else ''} mewarnai cara kamu tampil — manfaatkan saat berkomunikasi. "
            f"Percaya data, beri ruang pada tanda-tanda."
        )
        money = (
            f"Tinjau angka, tenggat, dan biaya. "
            f"Hindari belanja impulsif. "
            f"Bagus untuk negosiasi ulang langganan dan memangkas pengeluaran kecil. "
            f"Jika bahas anggaran, siapkan opsi dan argumen. "
            f"Tetapkan target mingguan yang realistis dan mulai hari ini."
        )
        love = (
            f"Dalam cinta, kejernihan dan kelembutan penting. "
            f"Ucapkan apa yang kamu rasakan dan butuhkan. "
            f"Jika lajang, cari di komunitas minat — topik bersama menyalakan kilau. "
            f"Untuk hubungan lama, rencanakan satu langkah nyata bulan ini. "
            f"Ritual kecil di malam hari menghangatkan koneksi."
        )
        health = (
            f"Disiplin lembut: hidrasi, jalan kaki, peregangan. "
            f"Utamakan tidur. "
            f"Kurangi gula, makanan sederhana — energi lebih stabil. "
            f"Pernapasan 4-4-6 melepaskan tegang. "
            f"Sediakan jeda tengah hari."
        )
        warn = (
            f"Hindari pernyataan mutlak. "
            f"Jangan ubah tuntutan diri menjadi kritik diri. "
            f"Perbandingan menguras fokus. "
            f"Tunda keputusan berisiko jika data tipis. "
            f"Diam juga jawaban."
        )
        tip = "Tulis tiga aksi untuk minggu ini dan lakukan satu hari ini."
        affirm = "“Aku bergerak tenang dan konsisten. Waktu dan energiku adalah sekutu.”"
    else:  # pt
        general = (
            f"O dia ajuda {sun_nom} a definir prioridades e voltar ao essencial. "
            f"{name}, vá devagar e com precisão. "
            f"A Lua em {moon_nom} amplia a intuição — ouça seu corpo. "
            f"O Ascendente {asc_nom if asc_nom!='—' else ''} colore sua presença — use isso nas conversas. "
            f"Confie nos fatos e nas pistas sutis."
        )
        money = (
            f"Revise números, prazos e taxas. "
            f"Evite compras por impulso. "
            f"Bom para renegociar assinaturas e cortar gastos pequenos. "
            f"Se for discutir orçamento, leve opções e argumentos. "
            f"Defina uma meta realista para a semana e comece hoje."
        )
        love = (
            f"No amor, clareza e carinho. "
            f"Diga o que sente e precisa. "
            f"Se solteiro(a), procure onde vivem seus interesses — temas comuns acendem faíscas. "
            f"Em vínculos estáveis, façam um plano concreto para este mês. "
            f"Um pequeno ritual noturno aquece a conexão."
        )
        health = (
            f"Disciplina suave: água, caminhada, alongamento. "
            f"Priorize o sono. "
            f"Menos açúcar e comida simples — energia mais estável. "
            f"Respiração 4-4-6 reduz tensão. "
            f"Faça uma pausa no meio do dia."
        )
        warn = (
            f"Evite declarações categóricas. "
            f"Não confunda exigência com dureza. "
            f"A comparação mina o foco. "
            f"Adie decisões críticas com poucos dados. "
            f"O silêncio também fala."
        )
        tip = "Liste três ações para melhorar sua semana e faça uma hoje."
        affirm = "“Eu ajo com calma e constância. Meu tempo e minha energia são aliados.”"

    intro = f"✨ {L['hi'] if lang!='ru' else 'Привет'}, {name}! {L['today']}: {_fmt_date_now(lang)}\n{moon_line}"
    parts = [
        f"\n# {L['general']}\n{general}",
        f"\n# {L['money']}\n{money}",
        f"\n# {L['love']}\n{love}",
        f"\n# {L['health']}\n{health}",
        f"\n# {L['warn']}\n{warn}",
        f"\n# {L['tip']}\n{tip}",
        f"\n# {L['affirm']}\n{affirm}",
    ]
    return intro + "\n" + "\n".join(parts) + "\n"

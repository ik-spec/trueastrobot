from __future__ import annotations
from datetime import datetime, timedelta
try:
    from zoneinfo import ZoneInfo
except Exception:  # pragma: no cover
    ZoneInfo = None

# =========================
# Dictionaries & constants
# =========================

SIGN_NAMES = {
    "ru": {"aries":"Овен","taurus":"Телец","gemini":"Близнецы","cancer":"Рак","leo":"Лев","virgo":"Дева","libra":"Весы","scorpio":"Скорпион","sagittarius":"Стрелец","capricorn":"Козерог","aquarius":"Водолей","pisces":"Рыбы"},
    "en": {"aries":"Aries","taurus":"Taurus","gemini":"Gemini","cancer":"Cancer","leo":"Leo","virgo":"Virgo","libra":"Libra","scorpio":"Scorpio","sagittarius":"Sagittarius","capricorn":"Capricorn","aquarius":"Aquarius","pisces":"Pisces"},
    "de": {"aries":"Widder","taurus":"Stier","gemini":"Zwillinge","cancer":"Krebs","leo":"Löwe","virgo":"Jungfrau","libra":"Waage","scorpio":"Skorpion","sagittarius":"Schütze","capricorn":"Steinbock","aquarius":"Wassermann","pisces":"Fische"},
    "es": {"aries":"Aries","taurus":"Tauro","gemini":"Géminis","cancer":"Cáncer","leo":"Leo","virgo":"Virgo","libra":"Libra","scorpio":"Escorpio","sagittarius":"Sagitario","capricorn":"Capricornio","aquarius":"Acuario","pisces":"Piscis"},
    "pt": {"aries":"Áries","taurus":"Touro","gemini":"Gêmeos","cancer":"Câncer","leo":"Leão","virgo":"Virgem","libra":"Libra","scorpio":"Escorpião","sagittarius":"Sagitário","capricorn":"Capricórnio","aquarius":"Aquário","pisces":"Peixes"},
    "id": {"aries":"Aries","taurus":"Taurus","gemini":"Gemini","cancer":"Cancer","leo":"Leo","virgo":"Virgo","libra":"Libra","scorpio":"Scorpio","sagittarius":"Sagittarius","capricorn":"Capricorn","aquarius":"Aquarius","pisces":"Pisces"},
}

ELEMENT_NAMES = {
    "ru": {"fire":"Огонь","earth":"Земля","air":"Воздух","water":"Вода"},
    "en": {"fire":"Fire","earth":"Earth","air":"Air","water":"Water"},
    "de": {"fire":"Feuer","earth":"Erde","air":"Luft","water":"Wasser"},
    "es": {"fire":"Fuego","earth":"Tierra","air":"Aire","water":"Agua"},
    "pt": {"fire":"Fogo","earth":"Terra","air":"Ar","water":"Água"},
    "id": {"fire":"Api","earth":"Tanah","air":"Udara","water":"Air"},
}

SIGN_EMOJI = {
    "aries":"♈","taurus":"♉","gemini":"♊","cancer":"♋","leo":"♌",
    "virgo":"♍","libra":"♎","scorpio":"♏","sagittarius":"♐",
    "capricorn":"♑","aquarius":"♒","pisces":"♓",
}

EMOJI_DOW = ["🌱","⚡","🎯","🧵","💞","🚨","🌈"]

DOW = {
    "ru": ["Понедельник","Вторник","Среда","Четверг","Пятница","Суббота","Воскресенье"],
    "en": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],
    "de": ["Montag","Dienstag","Mittwoch","Donnerstag","Freitag","Samstag","Sonntag"],
    "es": ["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"],
    "pt": ["Segunda","Terça","Quarta","Quinta","Sexta","Sábado","Domingo"],
    "id": ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"],
}

MONTHS_LONG = {
    "ru": ["","января","февраля","марта","апреля","мая","июня","июля","августа","сентября","октября","ноября","декабря"],
    "en": ["","January","February","March","April","May","June","July","August","September","October","November","December"],
    "de": ["","Januar","Februar","März","April","Mai","Juni","Juli","August","September","Oktober","November","Dezember"],
    "es": ["","enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"],
    "pt": ["","janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"],
    "id": ["","Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"],
}

# Short, safe identity line formats per language (no f-strings in dicts)
HEADER_TEXTS = {
    "ru": "🗓 НЕДЕЛЯ • {from_date} - {to_date}\nдля тебя, {name} {sign_emoji} {sign_name}",
    "en": "🗓 WEEK • {from_date} - {to_date}\nfor you, {name} {sign_emoji} {sign_name}",
    "de": "🗓 WOCHE • {from_date} - {to_date}\nfür dich, {name} {sign_emoji} {sign_name}",
    "es": "🗓 SEMANA • {from_date} - {to_date}\npara ti, {name} {sign_emoji} {sign_name}",
    "pt": "🗓 SEMANA • {from_date} - {to_date}\npara você, {name} {sign_emoji} {sign_name}",
    "id": "🗓 MINGGU • {from_date} - {to_date}\nuntuk kamu, {name} {sign_emoji} {sign_name}",
}

# Element-based mid-lines (Moon/Retro summary) per language
MIDLINES = {
    "ru": {
        "air":  ("🌖 Пик Луны во вторник-среду: ясная голова, быстрые инсайты.",
                 "🌀 Ретроград всю неделю: возвращаются письма/клиенты - проверь детали."),
        "earth":("🌖 Пик Луны: практичность и собранность - удобно оформлять сделки.",
                 "🌀 Ретроград: ревизия бюджета/подписок даёт спокойствие."),
        "fire": ("🌖 Пик Луны: решительность и цельность - хорошо «добить» важное.",
                 "🌀 Ретроград: большие ставки - только после проб."),
        "water":("🌖 Пик Луны: эмоциональная ясность и мягкая интуиция.",
                 "🌀 Ретроград: старые темы всплывают без драм - говори прямо."),
        "short": "Коротко: вт-ср собранные; к пт легче договориться; сб - много шума."
    },
    "en": {
        "air":  ("🌖 Moon peaks Tue-Wed: clear head, fast insights.",
                 "🌀 Retrograde all week: returns & reviews - double-check details."),
        "earth":("🌖 Peak: practical focus - great for paperwork & deals.",
                 "🌀 Retrograde: budget/subscription audit brings calm."),
        "fire": ("🌖 Peak: decisive drive - finish key moves.",
                 "🌀 Retrograde: test small before big bets."),
        "water":("🌖 Peak: emotional clarity & soft intuition.",
                 "🌀 Retrograde: old topics resurface - speak plainly."),
        "short": "Summary: Tue-Wed sharp; by Fri easier agreements; Sat noisy signals."
    },
    "de": {
        "air":  ("🌖 Höhepunkt Di-Mi: klarer Kopf, schnelle Einsichten.",
                 "🌀 Rückläufig: Rückläufer & Korrekturen - Details doppelt prüfen."),
        "earth":("🌖 Peak: praktische Ordnung - ideal für Verträge & Abschlüsse.",
                 "🌀 Rückläufig: Budget/Abos prüfen gibt Ruhe."),
        "fire": ("🌖 Peak: entschlossener Drive - Wichtiges abschließen.",
                 "🌀 Rückläufig: erst klein testen, dann groß setzen."),
        "water":("🌖 Peak: emotionale Klarheit & feine Intuition.",
                 "🌀 Rückläufig: Altes taucht ruhig auf - klar aussprechen."),
        "short": "Kurz: Di-Mi fokussiert; bis Fr leichter Einigen; Sa viel Lärm."
    },
    "es": {
        "air":  ("🌖 Pico lunar mar-mié: mente clara, ideas rápidas.",
                 "🌀 Retrógrado: regresan temas - verifica detalles."),
        "earth":("🌖 Pico: enfoque práctico - contratos & cierres.",
                 "🌀 Retrógrado: revisar presupuesto/suscripciones calma el sistema."),
        "fire": ("🌖 Pico: empuje para cerrar lo clave.",
                 "🌀 Retrógrado: prueba pequeño antes de apostar grande."),
        "water":("🌖 Pico: claridad emocional & intuición suave.",
                 "🌀 Retrógrado: vuelven asuntos - habla directo."),
        "short": "Resumen: mar-mié nítidos; para vie acuerdos fáciles; sáb ruido."
    },
    "pt": {
        "air":  ("🌖 Pico lunar ter-qua: mente clara, insights rápidos.",
                 "🌀 Retrógrado: retornos & revisões - confira detalhes."),
        "earth":("🌖 Pico: foco prático - contratos e fechamentos.",
                 "🌀 Retrógrado: revisar orçamento/assinaturas traz calma."),
        "fire": ("🌖 Pico: impulso para concluir o essencial.",
                 "🌀 Retrógrado: teste pequeno antes de apostar alto."),
        "water":("🌖 Pico: clareza emocional & intuição suave.",
                 "🌀 Retrógrado: temas antigos retornam - fale claro."),
        "short": "Resumo: ter-qua focados; até sex acordos fluem; sáb ruidoso."
    },
    "id": {
        "air":  ("🌖 Puncak Bulan Sel-Rab: pikiran jernih, ide cepat.",
                 "🌀 Retrograde: hal lama kembali - cek detail dua kali."),
        "earth":("🌖 Puncak: fokus praktis - kontrak & penutupan.",
                 "🌀 Retrograde: audit anggaran/layanan bikin tenang."),
        "fire": ("🌖 Puncak: dorongan menuntaskan yang penting.",
                 "🌀 Retrograde: uji kecil dulu sebelum taruhan besar."),
        "water":("🌖 Puncak: kejernihan emosi & intuisi lembut.",
                 "🌀 Retrograde: topik lama muncul - bicara jelas."),
        "short": "Ringkas: Sel-Rab tajam; jelang Jum lebih mudah sepakat; Sab ramai."
    },
}

DAY_BODIES = {
    "ru": [
        "Понедельник начинает неделю с высокой энергии.",
        "Вторник — день действий и решений.",
        "Среда требует баланса и внимательности.",
        "Четверг благоприятен для переговоров.",
        "Пятница даёт результаты недели.",
        "Суббота — осторожность в выборе.",
        "Воскресенье — отдых и планирование.",
    ],
    "en": [
        "Monday starts the week with high energy.",
        "Tuesday — day of actions and decisions.",
        "Wednesday requires balance and attention.",
        "Thursday favors negotiations.",
        "Friday brings week's results.",
        "Saturday — caution in choices.",
        "Sunday — rest and planning.",
    ],
    "de": [
        "Montag startet die Woche mit hoher Energie.",
        "Dienstag — Tag der Taten und Entscheidungen.",
        "Mittwoch erfordert Balance und Aufmerksamkeit.",
        "Donnerstag begünstigt Verhandlungen.",
        "Freitag bringt Wochenergebnisse.",
        "Samstag — Vorsicht bei Entscheidungen.",
        "Sonntag — Ruhe und Planung.",
    ],
    "es": [
        "Lunes comienza la semana con alta energía.",
        "Martes — día de acciones y decisiones.",
        "Miércoles requiere equilibrio y atención.",
        "Jueves favorece negociaciones.",
        "Viernes trae resultados de la semana.",
        "Sábado — precaución en elecciones.",
        "Domingo — descanso y planificación.",
    ],
    "pt": [
        "Segunda começa a semana com alta energia.",
        "Terça — dia de ações e decisões.",
        "Quarta requer equilíbrio e atenção.",
        "Quinta favorece negociações.",
        "Sexta traz resultados da semana.",
        "Sábado — cautela nas escolhas.",
        "Domingo — descanso e planejamento.",
    ],
    "id": [
        "Senin memulai minggu dengan energi tinggi.",
        "Selasa — hari tindakan dan keputusan.",
        "Rabu memerlukan keseimbangan dan perhatian.",
        "Kamis mendukung negosiasi.",
        "Jumat membawa hasil minggu.",
        "Sabtu — kehati-hatian dalam pilihan.",
        "Minggu — istirahat dan perencanaan.",
    ],
}


def _element(sign: str) -> str:
    """Return element (fire, earth, air, water) for given zodiac sign."""
    m = {
        "aries": "fire", "leo": "fire", "sagittarius": "fire",
        "taurus": "earth", "virgo": "earth", "capricorn": "earth",
        "gemini": "air", "libra": "air", "aquarius": "air",
        "cancer": "water", "scorpio": "water", "pisces": "water",
    }
    return m.get(sign.lower(), "air")


def _section(section: str, sign: str, lang: str, name_display: str = "Friend") -> str:
    """
    Return short per-section text block for a given sign/lang.
    section in: moon, facts, career, love, health, advice
    """
    sign = sign.lower()
    sign_emoji = SIGN_EMOJI.get(sign, "✨")
    sign_name = SIGN_NAMES.get(lang, SIGN_NAMES["en"]).get(sign, sign.title())

    if section == "moon":
        base = {
            "ru": "🌙 **Луна для {n} ({s_emoji} {s})**\n\n🌓 Пик вт–ср — интуиция как радар.\n\n",
            "en": "🌙 **Moon for {n} ({s_emoji} {s})**\n\n🌓 Peak Tue–Wed — intuition like radar.\n\n",
            "de": "🌙 **Mond für {n} ({s_emoji} {s})**\n\n🌓 Peak Di–Mi — Intuition wie ein Radar.\n\n",
            "es": "🌙 **La Luna para {n} ({s_emoji} {s})**\n\n🌓 Pico mar–mié — intuición como radar.\n\n",
            "pt": "🌙 **A Lua para {n} ({s_emoji} {s})**\n\n🌓 Pico ter–qua — intuição como radar.\n\n",
            "id": "🌙 **Bulan untuk {n} ({s_emoji} {s})**\n\n🌓 Puncak Sel–Rab — intuisi seperti radar.\n\n",
        }[lang].format(n=name_display, s_emoji=sign_emoji, s=sign_name)

        elem_text = {
            "air": {
                "ru": "💨 Идеи сериями; важные переговоры — вт–ср.",
                "en": "💨 Ideas in series; key talks Tue–Wed.",
                "de": "💨 Ideen in Serie; wichtige Gespräche Di–Mi.",
                "es": "💨 Ideas en serie; diálogos clave mar–mié.",
                "pt": "💨 Ideias em série; conversas-chave ter–qua.",
                "id": "💨 Ide beruntun; obrolan penting Sel–Rab.",
            },
            "earth": {
                "ru": "🌍 Практичные шаги видны — оформляй и закрывай.",
                "en": "🌍 Practical steps are clear — sign and close.",
                "de": "🌍 Praktische Schritte klar — unterschreiben & schließen.",
                "es": "🌍 Pasos prácticos claros — firma y cierra.",
                "pt": "🌍 Passos práticos claros — assine e feche.",
                "id": "🌍 Langkah praktis jelas — teken & tutup.",
            },
            "fire": {
                "ru": "🔥 Решительность высока — действуй, но не жги мосты.",
                "en": "🔥 High decisiveness — act, don't burn bridges.",
                "de": "🔥 Hohe Entschlossenheit — handeln, Brücken nicht verbrennen.",
                "es": "🔥 Alta decisión — actúa, sin quemar puentes.",
                "pt": "🔥 Decisão alta — aja, sem queimar pontes.",
                "id": "🔥 Tekad tinggi — bertindak tanpa bakar jembatan.",
            },
            "water": {
                "ru": "💧 Эмоциональная ясность — говори мягко и прямо.",
                "en": "💧 Emotional clarity — speak softly and plainly.",
                "de": "💧 Emotionale Klarheit — sanft & klar sprechen.",
                "es": "💧 Claridad emocional — habla suave y claro.",
                "pt": "💧 Clareza emocional — fale com suavidade e clareza.",
                "id": "💧 Kejernihan emosi — bicara lembut & jelas.",
            },
        }[_element(sign)]

        return base + elem_text[lang]

    if section == "facts":
        return {
            "ru": "✨ Факты недели: ретроград возвращает темы; небольшие траты на связь/софт; к пятнице легче договориться.",
            "en": "✨ Week facts: retrograde brings returns; small comms/software costs; easier agreements by Friday.",
            "de": "✨ Wochenfakten: Rückläufig bringt Rückläufer; kleine Kosten; bis Freitag leichter einigen.",
            "es": "✨ Datos: el retrógrado trae regresos; gastos pequeños; para el viernes acuerdos más fáciles.",
            "pt": "✨ Fatos: retrógrado traz retornos; pequenos custos; até sexta acordos fluem.",
            "id": "✨ Fakta: retrograde membawa kembali; biaya kecil; jelang Jumat mudah sepakat.",
        }[lang]

    if section == "career":
        base = {
            "ru": "💼 Карьера: командные идеи > соло; возвраты — шанс улучшить.\n",
            "en": "💼 Career: team ideas > solo; returns = chance to improve.\n",
            "de": "💼 Karriere: Teamideen > Solo; Rückläufer = Chance zur Verbesserung.\n",
            "es": "💼 Carrera: ideas en equipo > solo; regresos = oportunidad de mejorar.\n",
            "pt": "💼 Carreira: ideias em equipe > solo; retornos = chance de melhorar.\n",
            "id": "💼 Karier: ide tim > solo; kembali = peluang perbaikan.\n",
        }[lang]
        elem = _element(sign)
        addon = {
            "air": {
                "ru":"💨 Ключ — коммуникация вт–ср.", "en":"💨 Key: comms Tue–Wed.",
                "de":"💨 Schlüssel: Kommunikation Di–Mi.", "es":"💨 Clave: comunicación mar–mié.",
                "pt":"💨 Chave: comunicação ter–qua.", "id":"💨 Kunci: komunikasi Sel–Rab."
            },
            "earth": {
                "ru":"🌍 Стандартизируй процессы.", "en":"🌍 Standardize processes.",
                "de":"🌍 Prozesse standardisieren.", "es":"🌍 Estandariza procesos.",
                "pt":"🌍 Padronize processos.", "id":"🌍 Standarkan proses."
            },
            "fire": {
                "ru":"🔥 Доводи важное до релиза.", "en":"🔥 Drive key items to release.",
                "de":"🔥 Bis zum Release bringen.", "es":"🔥 Lleva lo clave a release.",
                "pt":"🔥 Leve o essencial a release.", "id":"🔥 Bawa yang utama ke rilis."
            },
            "water": {
                "ru":"💧 Используй эмоциональный интеллект.", "en":"💧 Use emotional intelligence.",
                "de":"💧 Emotionalen IQ nutzen.", "es":"💧 Usa inteligencia emocional.",
                "pt":"💧 Use IE emocional.", "id":"💧 Gunakan kecerdasan emosional."
            },
        }[elem][lang]
        return base + addon

    if section == "love":
        base = {
            "ru": "💖 Любовь: меньше намёков — больше слов.\n",
            "en": "💖 Love: fewer hints — more words.\n",
            "de": "💖 Liebe: weniger Andeutungen — mehr Worte.\n",
            "es": "💖 Amor: menos indirectas — más palabras.\n",
            "pt": "💖 Amor: menos indiretas — mais palavras.\n",
            "id": "💖 Cinta: lebih sedikit kode — lebih banyak kata.\n",
        }[lang]
        elem = _element(sign)
        addon = {
            "air": {"ru":"💨 Разговоры о смыслах сближают.","en":"💨 Talks about meaning bring closeness.","de":"💨 Gespräche über Sinn verbinden.","es":"💨 Conversar sobre sentido acerca.","pt":"💨 Conversas de sentido aproximam.","id":"💨 Bicara makna mendekatkan."},
            "earth":{"ru":"🌍 Конкретные жесты и планы.","en":"🌍 Concrete gestures & plans.","de":"🌍 Konkrete Gesten & Pläne.","es":"🌍 Gestos y planes concretos.","pt":"🌍 Gestos e planos concretos.","id":"🌍 Gestur & rencana konkret."},
            "fire": {"ru":"🔥 Страсть + нежность, не дави.","en":"🔥 Passion + gentleness, no pressure.","de":"🔥 Leidenschaft + Sanftheit, kein Druck.","es":"🔥 Pasión + ternura, sin presión.","pt":"🔥 Paixão + gentileza, sem pressão.","id":"🔥 Gairah + lembut, tanpa tekanan."},
            "water":{"ru":"💧 Прямо называй потребности.","en":"💧 Name needs directly.","de":"💧 Bedürfnisse direkt benennen.","es":"💧 Nombra necesidades directamente.","pt":"💧 Nomeie necessidades diretamente.","id":"💧 Sebutkan kebutuhan secara jelas."},
        }[elem][lang]
        return base + addon

    if section == "health":
        return {
            "ru": "🌿 Здоровье: сон+вода — основа. Пики умственной нагрузки — вт–ср; суббота не для резких решений.",
            "en": "🌿 Health: sleep+water are base. Mental peaks Tue–Wed; Saturday not for rash moves.",
            "de": "🌿 Gesundheit: Schlaf+Wasser als Basis. Mentale Peaks Di–Mi; Samstag ohne Hauruck.",
            "es": "🌿 Salud: sueño+agua base. Picos mentales mar–mié; sábado sin impulsos.",
            "pt": "🌿 Saúde: sono+água base. Picos mentais ter–qua; sábado sem impulsos.",
            "id": "🌿 Kesehatan: tidur+air dasar. Puncak mental Sel–Rab; Sabtu hindari impulsif.",
        }[lang]

    if section == "advice":
        return {
            "ru": "🔮 Совет: думай сериями маленьких тестов; ретроград награждает за проверку деталей.",
            "en": "🔮 Advice: think in small tests; retrograde rewards detail checks.",
            "de": "🔮 Rat: in kleinen Tests denken; Rückläufigkeit belohnt Details.",
            "es": "🔮 Consejo: piensa en pruebas pequeñas; el retrógrado premia el detalle.",
            "pt": "🔮 Conselho: pense em testes pequenos; o retrógrado premia detalhes.",
            "id": "🔮 Saran: pikirkan tes kecil; retrograde menghargai detail.",
        }[lang]

    return {"ru":"—","en":"—","de":"—","es":"—","pt":"—","id":"—"}[lang]

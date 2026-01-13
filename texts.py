# Языки + эмодзи-глобусы по регионам
LANG_OPTIONS = [
    ("🌎 English",    "en"),
    ("🌍 Español",    "es"),
    ("🌍 Deutsch",    "de"),
    ("🌏 Indonesian", "id"),
    ("🌍 Русский",    "ru"),
    ("🌎 Português",  "pt"),
]

# Символы знаков
ZODIAC_SYMBOLS = {
    "aries": "♈", "taurus": "♉", "gemini": "♊", "cancer": "♋",
    "leo": "♌", "virgo": "♍", "libra": "♎", "scorpio": "♏",
    "sagittarius": "♐", "capricorn": "♑", "aquarius": "♒", "pisces": "♓"
}
ZODIAC_ORDER = ["aries","taurus","gemini","cancer","leo","virgo","libra","scorpio","sagittarius","capricorn","aquarius","pisces"]

# Локализованные названия знаков
ZODIAC_NAMES = {
    "en": {"aries":"Aries","taurus":"Taurus","gemini":"Gemini","cancer":"Cancer","leo":"Leo","virgo":"Virgo","libra":"Libra","scorpio":"Scorpio","sagittarius":"Sagittarius","capricorn":"Capricorn","aquarius":"Aquarius","pisces":"Pisces"},
    "es": {"aries":"Aries","taurus":"Tauro","gemini":"Géminis","cancer":"Cáncer","leo":"Leo","virgo":"Virgo","libra":"Libra","scorpio":"Escorpio","sagittarius":"Sagitario","capricorn":"Capricornio","aquarius":"Acuario","pisces":"Piscis"},
    "de": {"aries":"Widder","taurus":"Stier","gemini":"Zwillinge","cancer":"Krebs","leo":"Löwe","virgo":"Jungfrau","libra":"Waage","scorpio":"Skorpion","sagittarius":"Schütze","capricorn":"Steinbock","aquarius":"Wassermann","pisces":"Fische"},
    "id": {"aries":"Aries","taurus":"Taurus","gemini":"Gemini","cancer":"Cancer","leo":"Leo","virgo":"Virgo","libra":"Libra","scorpio":"Scorpio","sagittarius":"Sagittarius","capricorn":"Capricorn","aquarius":"Aquarius","pisces":"Pisces"},
    "ru": {"aries":"Овен","taurus":"Телец","gemini":"Близнецы","cancer":"Рак","leo":"Лев","virgo":"Дева","libra":"Весы","scorpio":"Скорпион","sagittarius":"Стрелец","capricorn":"Козерог","aquarius":"Водолей","pisces":"Рыбы"},
    "pt": {"aries":"Áries","taurus":"Touro","gemini":"Gêmeos","cancer":"Câncer","leo":"Leão","virgo":"Virgem","libra":"Libra","scorpio":"Escorpião","sagittarius":"Sagitário","capricorn":"Capricórnio","aquarius":"Aquário","pisces":"Peixes"},
}

T = {

    "prompt_user_tz": {
        "en": "🌍 Pick your time zone for daily delivery:",
        "es": "🌍 Elige tu zona horaria para el envío diario:",
        "de": "🌍 Wähle deine Zeitzone für die tägliche Zustellung:",
        "id": "🌍 Pilih zona waktu untuk kiriman harian:",
        "ru": "🌍 Выбери свой часовой пояс для ежедневной рассылки:",
        "pt": "🌍 Escolha seu fuso horário para o envio diário:"
    },
    "saved_user_tz": {
        "en": "✅ Time zone set: {tz}.",
        "es": "✅ Zona horaria guardada: {tz}.",
        "de": "✅ Zeitzone gesetzt: {tz}.",
        "id": "✅ Zona waktu disetel: {tz}.",
        "ru": "✅ Часовой пояс сохранён: {tz}.",
        "pt": "✅ Fuso horário salvo: {tz}."
    },

    "prompt_language_multiline": {
        "any": (
            "✨ Which language will the stars speak with you?\n"
            "✨ ¿En qué idioma hablarán las estrellas contigo?\n"
            "✨ In welcher Sprache sprechen die Sterne mit dir?\n"
            "✨ Dalam bahasa apa bintang-bintang akan berbicara denganmu?\n"
            "✨ На каком языке звёзды будут разговаривать с тобой?\n"
            "✨ Em que idioma as estrelas vão falar com você?"
        )
    },

    "prompt_language": {
        "en": "✨ Which language will the stars speak with you?",
        "es": "✨ ¿En qué idioma hablarán las estrellas contigo?",
        "de": "✨ In welcher Sprache sprechen die Sterne mit dir?",
        "id": "✨ Dalam bahasa apa bintang-bintang akan berbicara denganmu?",
        "ru": "✨ На каком языке звёзды будут разговаривать с тобой?",
        "pt": "✨ Em que idioma as estrelas vão falar com você?",
        "_fallback": "✨ Which language will the stars speak with you?"
    },

    "prompt_birth_name": {
        "en": "✨ What name were you given at birth?",
        "es": "✨ ¿Qué nombre te dieron al nacer?",
        "de": "✨ Welchen Namen hat man dir bei der Geburt gegeben?",
        "id": "✨ Nama apa yang diberikan saat lahir?",
        "ru": "✨ Какое имя тебе было дано при рождении?",
        "pt": "✨ Qual foi o nome que você recebeu ao nascer?",
    },
    "saved_name": {
        "en": "💫 Got it, {name}! Saved.",
        "es": "💫 ¡Listo, {name}! Guardado.",
        "de": "💫 Alles klar, {name}! Gespeichert.",
        "id": "💫 Siap, {name}! Disimpan.",
        "ru": "💫 Приняла, {name}! Сохранила.",
        "pt": "💫 Entendido, {name}! Salvo.",
    },

    "prompt_consent": {
        "en": "🌌 Do you want the stars to guide you *personally*?",
        "es": "🌌 ¿Quieres que las estrellas te guíen de forma *personal*?",
        "de": "🌌 Möchtest du, dass die Sterne dich *persönlich* leiten?",
        "id": "🌌 Ingin bintang membimbingmu secara *personal*?",
        "ru": "🌌 Хочешь, чтобы звёзды подсказывали *лично для тебя*?",
        "pt": "🌌 Quer que as estrelas te guiem de forma *pessoal*?",
        "_fallback": "🌌 Do you want the stars to guide you *personally*?"
    },
    "saved_consent_personal": {
        "en": "✅ Personalized mode enabled.",
        "es": "✅ Modo personalizado activado.",
        "de": "✅ Personalisierter Modus aktiviert.",
        "id": "✅ Mode personal diaktifkan.",
        "ru": "✅ Персональный режим включён.",
        "pt": "✅ Modo personalizado ativado.",
    },
    "saved_consent_general": {
        "en": "✅ General horoscope it is.",
        "es": "✅ Será un horóscopo general.",
        "de": "✅ Es wird ein allgemeines Horoskop.",
        "id": "✅ Gunakan horoskop umum.",
        "ru": "✅ Делаем общий гороскоп.",
        "pt": "✅ Faremos horóscopo geral.",
    },

    "prompt_mode": {
        "en": "🔮 How shall we tune the connection?",
        "es": "🔮 ¿Cómo afinamos la conexión?",
        "de": "🔮 Wie stimmen wir die Verbindung ab?",
        "id": "🔮 Bagaimana kita menyetel koneksinya?",
        "ru": "🔮 Как настроим связь?",
        "pt": "🔮 Como ajustamos a conexão?",
        "_fallback": "🔮 How shall we tune the connection?"
    },
    "saved_mode_quick": {
        "en": "⚡ Quick mode selected: zodiac sign only.",
        "es": "⚡ Modo rápido: solo signo zodiacal.",
        "de": "⚡ Schnellmodus: nur Sternzeichen.",
        "id": "⚡ Mode cepat: hanya zodiak.",
        "ru": "⚡ Выбран быстрый режим: только знак зодиака.",
        "pt": "⚡ Modo rápido: apenas signo.",
    },
    "saved_mode_full": {
        "en": "🌙 Deep mode selected: date, time and birthplace.",
        "es": "🌙 Modo profundo: fecha, hora y lugar de nacimiento.",
        "de": "🌙 Tiefer Modus: Datum, Zeit und Geburtsort.",
        "id": "🌙 Mode mendalam: tanggal, waktu, dan tempat lahir.",
        "ru": "🌙 Выбран глубокий режим: дата, время и место рождения.",
        "pt": "🌙 Modo profundo: data, hora e local de nascimento.",
    },

    # 4A — быстрый: выбор знака
    "prompt_sign": {
        "en": "♈ Tell me your zodiac sign:",
        "es": "♈ Dime tu signo del zodiaco:",
        "de": "♈ Nenne mir dein Sternzeichen:",
        "id": "♈ Sebutkan zodiakmu:",
        "ru": "♈ Подскажи свой знак зодиака:",
        "pt": "♈ Qual é o teu signo?",
        "_fallback": "♈ Tell me your zodiac sign:"
    },
    "saved_sign": {
        "en": "✨ Noted: {sign}.",
        "es": "✨ Listo: {sign}.",
        "de": "✨ Notiert: {sign}.",
        "id": "✨ Tersimpan: {sign}.",
        "ru": "✨ Записала: {sign}.",
        "pt": "✨ Anotado: {sign}.",
    },

    # 4B — дата/время/город
    "prompt_birth_date": {
        "en": "📅 When were you born? (e.g., 21.03.1995 / 1995-03-21 / 03/21/1995)",
        "es": "📅 ¿Cuándo naciste? (p. ej., 21.03.1995 / 1995-03-21 / 21/03/1995)",
        "de": "📅 Wann wurdest du geboren? (z. B. 21.03.1995 / 1995-03-21 / 21/03/1995)",
        "id": "📅 Kapan kamu lahir? (mis. 21.03.1995 / 1995-03-21 / 21/03/1995)",
        "ru": "📅 Когда ты родился(лась)? (напр., 21.03.1995 / 1995-03-21 / 21/03/1995)",
        "pt": "📅 Quando você nasceu? (ex.: 21.03.1995 / 1995-03-21 / 21/03/1995)",
        "_fallback": "📅 When were you born? (e.g., 21.03.1995)"
    },
    "error_birth_date": {
        "en": "⚠️ Couldn't read the date. Try 21.03.1995, 1995-03-21, 21/03/1995 or 03/21/1995.",
        "es": "⚠️ No pude leer la fecha. Prueba 21.03.1995, 1995-03-21, 21/03/1995 o 03/21/1995.",
        "de": "⚠️ Datum nicht erkannt. Versuche 21.03.1995, 1995-03-21, 21/03/1995 oder 03/21/1995.",
        "id": "⚠️ Tanggal tidak terbaca. Coba 21.03.1995, 1995-03-21, 21/03/1995 atau 03/21/1995.",
        "ru": "⚠️ Не удалось распознать дату. Попробуй 21.03.1995, 1995-03-21, 21/03/1995 или 03/21/1995.",
        "pt": "⚠️ Não consegui ler a data. Tente 21.03.1995, 1995-03-21, 21/03/1995 ou 03/21/1995.",
        "_fallback": "⚠️ Couldn't read the date. Try 21.03.1995 or 1995-03-21."
    },
    "saved_birth_date": {
        "en": "✅ Birth date saved: {date}.",
        "es": "✅ Fecha de nacimiento guardada: {date}.",
        "de": "✅ Geburtsdatum gespeichert: {date}.",
        "id": "✅ Tanggal lahir tersimpan: {date}.",
        "ru": "✅ Дата рождения сохранена: {date}.",
        "pt": "✅ Data de nascimento salva: {date}.",
    },
    "saved_birth_time_exact": {
        "en": "✅ Birth time saved: {time}.",
        "es": "✅ Hora de nacimiento guardada: {time}.",
        "de": "✅ Geburtszeit gespeichert: {time}.",
        "id": "✅ Waktu lahir tersimpan: {time}.",
        "ru": "✅ Время рождения сохранено: {time}.",
        "pt": "✅ Hora de nascimento salva: {time}."
    },


    "prompt_birth_time": {
        "en": "⏰ What time were you born?",
        "es": "⏰ ¿A qué hora naciste?",
        "de": "⏰ Um wie viel Uhr wurdest du geboren?",
        "id": "⏰ Jam berapa kamu lahir?",
        "ru": "⏰ А во сколько это было?",
        "pt": "⏰ A que horas você nasceu?",
        "_fallback": "⏰ What time were you born?"
    },
    "saved_birth_time_bucket": {
        "en": "🕰 Noted: {bucket}.",
        "es": "🕰 Anotado: {bucket}.",
        "de": "🕰 Notiert: {bucket}.",
        "id": "🕰 Tersimpan: {bucket}.",
        "ru": "🕰 Записала: {bucket}.",
        "pt": "🕰 Anotado: {bucket}.",
    },

    "prompt_birth_city": {
        "en": "🌍 And in which city were you born? (City, Country)",
        "es": "🌍 ¿Y en qué ciudad naciste? (Ciudad, País)",
        "de": "🌍 Und in welcher Stadt wurdest du geboren? (Stadt, Land)",
        "id": "🌍 Di kota mana kamu lahir? (Kota, Negara)",
        "ru": "🌍 И в каком городе ты родился(лась)? (Город, Страна)",
        "pt": "🌍 Em que cidade você nasceu? (Cidade, País)",
        "_fallback": "🌍 In which city were you born? (City, Country)"
    },
    "saved_birth_city": {
        "en": "🏙 Birthplace noted: {city}.",
        "es": "🏙 Lugar de nacimiento anotado: {city}.",
        "de": "🏙 Geburtsort notiert: {city}.",
        "id": "🏙 Tempat lahir tersimpan: {city}.",
        "ru": "🏙 Город рождения записан: {city}.",
        "pt": "🏙 Local de nascimento anotado: {city}.",
    },
    "error_birth_city": {
        "en": "⚠️ Please write the city (you can add country, e.g., “Berlin, Germany”).",
        "es": "⚠️ Escribe la ciudad (puedes añadir el país, p. ej., «Madrid, España»).",
        "de": "⚠️ Bitte gib die Stadt an (Land optional, z. B. „Berlin, Deutschland“).",
        "id": "⚠️ Tulis kota (boleh tambah negara, mis. “Jakarta, Indonesia”).",
        "ru": "⚠️ Напиши город (можно со страной, например: «Берлин, Германия»).",
        "pt": "⚠️ Escreva a cidade (pode incluir o país, ex.: “Porto, Portugal”).",
    },

    # 🔄 Гендер (опционально)
    "prompt_gender": {
        "en": "🌈 Would you like forecasts to reflect your gender?",
        "es": "🌈 ¿Quieres que el pronóstico tenga en cuenta tu género?",
        "de": "🌈 Möchtest du, dass die Prognosen dein Geschlecht berücksichtigen?",
        "id": "🌈 Ingin ramalan menyesuaikan gendermu?",
        "ru": "🌈 Хочешь, чтобы прогноз учитывал твой гендер?",
        "pt": "🌈 Quer que as previsões considerem seu gênero?",
        "_fallback": "🌈 Would you like forecasts to reflect your gender?"
    },
    "saved_gender": {
        "en": "✅ Gender set: {gender}.",
        "es": "✅ Género guardado: {gender}.",
        "de": "✅ Geschlecht gesetzt: {gender}.",
        "id": "✅ Gender disetel: {gender}.",
        "ru": "✅ Гендер сохранён: {gender}.",
        "pt": "✅ Gênero definido: {gender}.",
    },
    "skipped_gender": {
        "en": "⏭ Skipped.",
        "es": "⏭ Omitido.",
        "de": "⏭ Übersprungen.",
        "id": "⏭ Dilewati.",
        "ru": "⏭ Пропущено.",
        "pt": "⏭ Ignorado.",
    },

    # Шаг 6: Категории
    "prompt_categories": {
        "en": "✨ What should the stars talk about more often?",
        "es": "✨ ¿De qué te hablarán las estrellas más a menudo?",
        "de": "✨ Wovon sollen die Sterne dir öfter erzählen?",
        "id": "✨ Topik apa yang ingin kamu dengar lebih sering?",
        "ru": "✨ О чём звезды будут говорить с тобой чаще?",
        "pt": "✨ Sobre o que as estrelas falarão com você?",
    },
    "categories_labels": {
        "en": [("gen","General horoscope"),("love","Love"),("work","Career"),("advice","Advice of the day")],
        "es": [("gen","Horóscopo general"),("love","Amor"),("work","Carrera"),("advice","Consejo del día")],
        "de": [("gen","Allgemeines Horoskop"),("love","Liebe"),("work","Karriere"),("advice","Rat des Tages")],
        "id": [("gen","Horoskop umum"),("love","Cinta"),("work","Karier"),("advice","Saran hari ini")],
        "ru": [("gen","Общий гороскоп"),("love","Любовь"),("work","Карьера"),("advice","Совет дня")],
        "pt": [("gen","Horóscopo geral"),("love","Amor"),("work","Carreira"),("advice","Conselho do dia")],
    },
    "categories_actions": {
        "en": ("Select all", "Done"),
        "es": ("Seleccionar todo", "Listo"),
        "de": ("Alles auswählen", "Fertig"),
        "id": ("Pilih semua", "Selesai"),
        "ru": ("Выбрать всё", "Готово"),
        "pt": ("Selecionar tudo", "Concluir"),
    },

    # Шаг 7: Время рассылки
    "prompt_timepref": {
        "en": "🕒 When is it best to hear the stars?",
        "es": "🕒 ¿Cuándo es mejor escuchar a las estrellas?",
        "de": "🕒 Wann hörst du die Sterne am liebsten?",
        "id": "🕒 Kapan waktu terbaik menerima pesan bintang?",
        "ru": "🕒 Когда тебе удобнее слышать голос звёзд?",
        "pt": "🕒 Quando prefere ouvir as estrelas?",
    },
    "timepref_labels": {
        "en": ("🌅 Morning (07:30)","☕ Day (09:00)","🌙 Evening (20:00)","📝 Custom time"),
        "es": ("🌅 Mañana (07:30)","☕ Día (09:00)","🌙 Tarde/Noche (20:00)","📝 Hora personalizada"),
        "de": ("🌅 Morgen (07:30)","☕ Tag (09:00)","🌙 Abend (20:00)","📝 Eigene Zeit"),
        "id": ("🌅 Pagi (07:30)","☕ Siang (09:00)","🌙 Malam (20:00)","📝 Waktu sendiri"),
        "ru": ("🌅 Утром (07:30)","☕ Днём (09:00)","🌙 Вечером (20:00)","📝 Другое время"),
        "pt": ("🌅 Manhã (07:30)","☕ Dia (09:00)","🌙 Noite (20:00)","📝 Outro horário"),
    },
    "prompt_custom_time": {
        "en": "⌚ Type time in HH:MM (24h), e.g. 07:45",
        "es": "⌚ Escribe la hora en formato HH:MM (24h), p. ej. 07:45",
        "de": "⌚ Zeit im Format HH:MM (24h) eingeben, z. B. 07:45",
        "id": "⌚ Tulis waktu HH:MM (24 jam), mis. 07:45",
        "ru": "⌚ Введи время в формате ЧЧ:ММ (24ч), например 07:45",
        "pt": "⌚ Digite o horário HH:MM (24h), ex. 07:45",
    },
    "error_custom_time": {
        "en": "⚠️ Time format should be HH:MM (00–23:59).",
        "es": "⚠️ El formato debe ser HH:MM (00–23:59).",
        "de": "⚠️ Zeitformat HH:MM (00–23:59).",
        "id": "⚠️ Format HH:MM (00–23:59).",
        "ru": "⚠️ Время должно быть ЧЧ:ММ (00–23:59).",
        "pt": "⚠️ Horário deve ser HH:MM (00–23:59).",
    },
    "saved_timepref": {
        "en": "✅ Delivery time set: {time}.",
        "es": "✅ Hora de envío: {time}.",
        "de": "✅ Versandzeit gesetzt: {time}.",
        "id": "✅ Waktu kirim: {time}.",
        "ru": "✅ Время рассылки: {time}.",
        "pt": "✅ Horário de envio: {time}.",
    },

    # Шаг 8: Премиум
    "prompt_premium": {
        "en": "👑 Want full access: love, career, compatibility and future?",
        "es": "👑 ¿Quieres acceso completo: amor, carrera, compatibilidad y futuro?",
        "de": "👑 Vollzugang zu Liebe, Karriere, Kompatibilität und Zukunft?",
        "id": "👑 Akses penuh: cinta, karier, kecocokan & masa depan?",
        "ru": "👑 Хочешь полный доступ: любовь, карьера, совместимость и будущее?",
        "pt": "👑 Quer acesso total: amor, carreira, compatibilidade e futuro?",
    },
    "premium_labels": {
        "en": ("👑 Absolutely", "Later"),
        "es": ("👑 Por supuesto", "Después"),
        "de": ("👑 Natürlich", "Später"),
        "id": ("👑 Tentu", "Nanti"),
        "ru": ("👑 Конечно", "Позже"),
        "pt": ("👑 Claro", "Depois"),
    },
    "saved_premium_yes": {
        "en": "✨ Great, I'll tell you about Premium later!",
        "es": "✨ ¡Genial, te hablaré del Premium más tarde!",
        "de": "✨ Super, ich erzähle dir später über Premium!",
        "id": "✨ Bagus, aku akan ceritakan tentang Premium nanti!",
        "ru": "✨ Отлично, я расскажу тебе о Премиуме позже!",
        "pt": "✨ Ótimo, vou te contar sobre o Premium mais tarde!",
    },
    "saved_premium_later": {
        "en": "💫 Of course, you can always come back to this later.",
        "es": "💫 Por supuesto, siempre puedes volver a esto más tarde.",
        "de": "💫 Natürlich, du kannst jederzeit darauf zurückkommen.",
        "id": "💫 Tentu, kamu bisa kembali ke ini nanti.",
        "ru": "💫 Конечно, к этому всегда можно вернуться позже.",
        "pt": "💫 Claro, você sempre pode voltar a isso mais tarde.",
    },
}

def t(lang: str, key: str, **kwargs) -> str:
    if key == "prompt_language_multiline":
        return T[key]["any"]
    lang_map = T.get(key, {})
    msg = lang_map.get(lang) or lang_map.get("_fallback") or ""
    return msg.format(**kwargs)

# Короткие подписи — согласие/режим
_CONSENT_BTN = {
    "en": ("✅ Yes, personal", "❌ No, general"),
    "es": ("✅ Sí, personal", "❌ No, general"),
    "de": ("✅ Ja, personal", "❌ Nein, allgemein"),
    "id": ("✅ Ya, personal", "❌ Tidak, umum"),
    "ru": ("✅ Да, лично", "❌ Нет, общий"),
    "pt": ("✅ Sim, pessoal", "❌ Não, geral"),
}
def consent_labels(lang: str) -> tuple[str, str]:
    return _CONSENT_BTN.get(lang) or _CONSENT_BTN["en"]

_MODE_BTN = {
    "en": ("⚡ Quick · sign", "🌙 Deeper · data"),
    "es": ("⚡ Rápido · signo", "🌙 Más profundo · datos"),
    "de": ("⚡ Schnell · Zeichen", "🌙 Tiefer · Geburt"),
    "id": ("⚡ Cepat · zodiak", "🌙 Dalam · data"),
    "ru": ("⚡ Быстро · знак", "🌙 Глубже · рождение"),
    "pt": ("⚡ Rápido · signo", "🌙 Profundo · dados"),
}
def mode_labels(lang: str) -> tuple[str, str]:
    return _MODE_BTN.get(lang) or _MODE_BTN["en"]

# Время рождения — подписи
_TIME_BTN = {
    "en": ("🌅 Morning", "☀️ Day", "🌆 Evening", "🌙 Night", "⚪ I don't know"),
    "es": ("🌅 Mañana", "☀️ Día", "🌆 Tarde", "🌙 Noche", "⚪ No lo sé"),
    "de": ("🌅 Morgen", "☀️ Tag", "🌆 Abend", "🌙 Nacht", "⚪ Weiß nicht"),
    "id": ("🌅 Pagi", "☀️ Siang", "🌆 Sore", "🌙 Malam", "⚪ Tidak tahu"),
    "ru": ("🌅 Утро", "☀️ День", "🌆 Вечер", "🌙 Ночь", "⚪ Не знаю"),
    "pt": ("🌅 Manhã", "☀️ Dia", "🌆 Tarde", "🌙 Noite", "⚪ Não sei"),
}
def time_bucket_labels(lang: str) -> tuple[str, str, str, str, str]:
    return _TIME_BTN.get(lang) or _TIME_BTN["en"]

# Гендер — подписи
_GENDER_BTN = {
    "en": ("👩 Female", "👨 Male", "🌈 Non-binary", "⚪ Not important", "⏭ Skip"),
    "es": ("👩 Femenino", "👨 Masculino", "🌈 No binario", "⚪ Indiferente", "⏭ Omitir"),
    "de": ("👩 Weiblich", "👨 Männlich", "🌈 Nicht-binär", "⚪ Egal", "⏭ Überspringen"),
    "id": ("👩 Perempuan", "👨 Laki-laki", "🌈 Nonbiner", "⚪ Tidak penting", "⏭ Lewati"),
    "ru": ("👩 Женский", "👨 Мужской", "🌈 Небинарный", "⚪ Неважно", "⏭ Пропустить"),
    "pt": ("👩 Feminino", "👨 Masculino", "🌈 Não binár.", "⚪ Tanto faz", "⏭ Pular"),
}
def gender_labels(lang: str) -> tuple[str, str, str, str, str]:
    return _GENDER_BTN.get(lang) or _GENDER_BTN["en"]

# Категории — подписи
def categories_labels(lang: str):
    return T["categories_labels"].get(lang) or T["categories_labels"]["en"]

def categories_actions_labels(lang: str):
    return T["categories_actions"].get(lang) or T["categories_actions"]["en"]

# Время рассылки — подписи
def timepref_labels(lang: str):
    return T["timepref_labels"].get(lang) or T["timepref_labels"]["en"]

# Премиум — подписи
def premium_labels(lang: str):
    return T["premium_labels"].get(lang) or T["premium_labels"]["en"]

# Знаки — подписи
def zodiac_labels(lang: str):
    names = ZODIAC_NAMES.get(lang) or ZODIAC_NAMES["en"]
    return [(code, f"{ZODIAC_SYMBOLS[code]} {names[code]}") for code in ZODIAC_ORDER]

def zodiac_label(lang: str, code: str) -> str:
    names = ZODIAC_NAMES.get(lang) or ZODIAC_NAMES["en"]
    return f"{ZODIAC_SYMBOLS[code]} {names[code]}"


# --- injected TZ texts ---
T.update({
    "prompt_tz_pick": {
        "ru": "🌍 Выбери свой часовой пояс:",
        "en": "🌍 Choose your time zone:",
        "es": "🌍 Elige tu zona horaria:",
        "de": "🌍 Wähle deine Zeitzone:",
        "id": "🌍 Pilih zona waktumu:",
        "pt": "🌍 Escolha seu fuso horário:",
        "_fallback": "🌍 Choose your time zone:"
    },
    "saved_tz": {
        "ru": "✅ Часовой пояс сохранён: {tz}.",
        "en": "✅ Time zone saved: {tz}.",
        "es": "✅ Zona horaria guardada: {tz}.",
        "de": "✅ Zeitzone gespeichert: {tz}.",
        "id": "✅ Zona waktu disimpan: {tz}.",
        "pt": "✅ Fuso horário salvo: {tz}.",
        "_fallback": "✅ Time zone saved: {tz}."
    },
    "restart_prompt": {
        "ru": "💫 О, мы уже знакомы!\n\nХочешь пройти онбординг заново и обновить свои данные?",
        "en": "💫 Oh, we already know each other!\n\nWould you like to go through onboarding again and update your data?",
        "es": "💫 ¡Oh, ya nos conocemos!\n\n¿Quieres pasar por el onboarding de nuevo y actualizar tus datos?",
        "de": "💫 Oh, wir kennen uns bereits!\n\nMöchtest du das Onboarding erneut durchlaufen und deine Daten aktualisieren?",
        "id": "💫 Oh, kita sudah saling kenal!\n\nMau melalui onboarding lagi dan memperbarui datamu?",
        "pt": "💫 Oh, já nos conhecemos!\n\nQuer passar pelo onboarding novamente e atualizar seus dados?",
        "_fallback": "💫 Oh, we already know each other!\n\nWould you like to go through onboarding again and update your data?"
    },
    "restart_yes": {
        "ru": "✅ Да, начать заново",
        "en": "✅ Yes, start over",
        "es": "✅ Sí, empezar de nuevo",
        "de": "✅ Ja, neu starten",
        "id": "✅ Ya, mulai lagi",
        "pt": "✅ Sim, começar de novo",
        "_fallback": "✅ Yes, start over"
    },
    "restart_no": {
        "ru": "❌ Нет, вернуться обратно",
        "en": "❌ No, go back",
        "es": "❌ No, volver atrás",
        "de": "❌ Nein, zurück",
        "id": "❌ Tidak, kembali",
        "pt": "❌ Não, voltar",
        "_fallback": "❌ No, go back"
    },

})

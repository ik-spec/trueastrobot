LANGS=[("en","English"),("ru","Русский"),("de","Deutsch"),("es","Español"),("id","Bahasa Indonesia"),("pt","Português")]
def language_label(code:str)->str: return dict(LANGS).get((code or "").lower(), (code or "").upper())
CATS={"en":{"gen":"🪐 General","love":"❤️ Love","work":"💼 Career","advice":"🧘 Tip of the day"},"ru":{"gen":"🪐 Общий","love":"❤️ Любовь","work":"💼 Карьера","advice":"🧘 Совет дня"},"de":{"gen":"🪐 Allgemein","love":"❤️ Liebe","work":"💼 Karriere","advice":"🧘 Tipp des Tages"},"es":{"gen":"🪐 General","love":"❤️ Amor","work":"💼 Carrera","advice":"🧘 Consejo del día"},"id":{"gen":"🪐 Umum","love":"❤️ Cinta","work":"💼 Karier","advice":"🧘 Saran hari ini"},"pt":{"gen":"🪐 Geral","love":"❤️ Amor","work":"💼 Carreira","advice":"🧘 Dica do dia"}}
T={
"en":{
    "settings.title":"⚙️ Settings\n\n✨ Your personal cosmic panel.",
    "btn.profile":"🪐 Profile","btn.delivery":"🚀 Delivery","btn.categories":"📂 Topics","btn.notifs":"🔔 Notifications",
    "btn.lang":"🌍 Language","btn.premium":"👑 Premium","btn.reset":"♻️ Reset","btn.back":"⬅️ Back",
    "profile.title":"🪐 Profile","profile.name":"Name","profile.birth_date":"Birth date","profile.birth_time":"Birth time",
    "profile.birth_place":"Birth place","profile.gender":"Gender","profile.not_set":"not set",
    "profile.intro":"💫 Your birth chart shines. What shall we update?",
    "profile.hint":"→ Update if needed.",
    "gender.m":"🧔 Male","gender.f":"👩 Female","gender.nb":"🌈 Non-binary","gender.na":"🙈 Prefer not to say",
    "overview.settings":"Settings","overview.profile":"Profile","overview.horoscope_delivery":"Horoscope delivery",
    "overview.time":"Time","overview.timezone":"Time zone","overview.topics":"Topics","overview.notifications":"Notifications",
    "menu.profile":"🪐 Profile","menu.delivery":"🚀 Delivery","menu.notifications":"⭐️ Notifications","menu.language":"🌍 Language",
    "menu.main":"🏠 Main",
    "delivery.title":"🌟 Horoscope delivery",
    "delivery.intro":"Let the Universe knock gently at a convenient moment. Choose time and topics — your personal cosmic notifications on schedule ✨",
    "delivery.time":"⏱️ Notification time","delivery.freq":"Frequency","delivery.tz":"Time zone","delivery.topics":"🪐 Topics",
    "delivery.notification_time_btn":"⏱️ Notification time","delivery.topics_btn":"🪐 Topics","delivery.timezone_btn":"🌍 Time zone",
    "delivery.enter_custom_time":"⏰ Introduzir hora personalizada",
    "delivery.enter_custom_time":"⏰ Enter custom time",
    "freq.daily":"Every day","freq.events":"Event-based","freq.ondemand":"On request","tz.choose":"Choose a timezone:",
    "topic.love_display":"❤️ Love","topic.career_display":"💼 Career","topic.daily_display":"✨ Daily","topic.events_display":"🌟 Events",
    "notifs.title":"🔔 Notifications","notifs.select_types":"Select notification types:",
    "notifs.daily_horoscope":"Daily horoscope","notifs.important_events":"Important events",
    "notifs.lunar_calendar":"Lunar calendar","notifs.mercury_retro":"Mercury retrograde",
    "notifs.quiet_mode":"🌙 Quiet mode","notifs.daily":"Daily","notifs.events":"Event-based",
    "v.on":"On","v.off":"Off","lang.title":"Choose interface language:",
    "reset.ask":"Reset all settings and profile?","reset.done":"Data reset. Open /settings to configure again.",
    "ask.name":"✍️ Please, type your name (2–40).","ask.birth_date":"🌙 Please enter your birth date.\nFormat: DD.MM.YYYY or DD/MM/YYYY (e.g., 07.05.1996).",
    "ask.birth_time":"⏰ And your birth time.\nFormat: HH:MM (24h) or type 'don't know'.",
    "ask.birth_place":"📍 Birth place (city, country). Any language is fine.",
    "ask.delivery_time":"⏰ Preferred delivery time — HH:MM (e.g., 09:00).",
    "ask.gender":"⚧ Choose a button or type: Male / Female / Non-binary / Prefer not to say.",
    "ok.name":"{v}, lovely! Name updated ✨","ok.birth_date":"{name}, perfect — birth date saved ✨",
    "ok.birth_time":"{name}, got it — birth time saved ✨","ok.birth_place":"{name}, saved your birth place ✨",
    "ok.delivery_time":"{name}, delivery time updated: {time} ✨","ok.gender":"{name}, gender saved ✨",
    "err.date":"Use DD.MM.YYYY or DD/MM/YYYY.","err.time":"Use HH:MM (24h).",
    "err.time_or_unknown":"Use HH:MM or 'don't know'.","err.short":"Too short. Try again.","err.tz_format":"Invalid format",
    "topics.title":"📂 Topics"
},
"ru":{
    "settings.title":"⚙️ Настройки\n\n✨ Твоя личная космическая панель.",
    "btn.profile":"🪐 Профиль","btn.delivery":"🚀 Доставка","btn.categories":"📂 Темы","btn.notifs":"🔔 Уведомления",
    "btn.lang":"🌍 Язык","btn.premium":"👑 Premium","btn.reset":"♻️ Сброс","btn.back":"⬅️ Назад",
    "profile.title":"🪐 Профиль","profile.name":"Имя","profile.birth_date":"Дата рождения","profile.birth_time":"Время рождения",
    "profile.birth_place":"Место рождения","profile.gender":"Гендер","profile.not_set":"не указано",
    "profile.intro":"💫 Твоя карта рождения сияет. Что обновим?",
    "profile.hint":"→ Обнови данные при необходимости.",
    "gender.m":"🧔 Мужчина","gender.f":"👩 Женщина","gender.nb":"🌈 Небинарный","gender.na":"🙈 Не указывать",
    "overview.settings":"Настройки","overview.profile":"Профиль","overview.horoscope_delivery":"Доставка гороскопа",
    "overview.time":"Время","overview.timezone":"Часовой пояс","overview.topics":"Темы","overview.notifications":"Уведомления",
    "menu.profile":"🪐 Профиль","menu.delivery":"🚀 Доставка","menu.notifications":"⭐️ Уведомления","menu.language":"🌍 Язык",
    "menu.main":"🏠 Главная",
    "delivery.title":"🌟 Доставка гороскопа",
    "delivery.intro":"Пусть Вселенная стучится мягко и в удобный момент. Выбери время и темы — твои персональные космо-уведомления по расписанию ✨",
    "delivery.time":"⏱️ Время уведомлений","delivery.freq":"Частота","delivery.tz":"Часовой пояс","delivery.topics":"🪐 Темы",
    "delivery.notification_time_btn":"⏱️ Время уведомлений","delivery.topics_btn":"🪐 Темы","delivery.timezone_btn":"🌍 Часовой пояс",
    "delivery.enter_custom_time":"⏰ Ввести своё время",
    "freq.daily":"Каждый день","freq.events":"По событиям","freq.ondemand":"По запросу","tz.choose":"Выбери часовой пояс:",
    "topic.love_display":"❤️ Любовь","topic.career_display":"💼 Карьера","topic.daily_display":"✨ Совет дня","topic.events_display":"🌟 Астро-события",
    "notifs.title":"🔔 Уведомления","notifs.select_types":"Выбери типы уведомлений:",
    "notifs.daily_horoscope":"Ежедневный гороскоп","notifs.important_events":"Важные события",
    "notifs.lunar_calendar":"Лунный календарь","notifs.mercury_retro":"Ретроградный Меркурий",
    "notifs.quiet_mode":"🌙 Тихий режим","notifs.daily":"Ежедневные","notifs.events":"Событийные",
    "v.on":"Вкл","v.off":"Выкл","lang.title":"Выбери язык интерфейса:",
    "reset.ask":"Точно сбросить все настройки и профиль?","reset.done":"Данные сброшены. Открой /settings, чтобы настроить заново.",
    "ask.name":"✍️ Введи, пожалуйста, своё имя (2–40).","ask.birth_date":"🌙 Укажи, пожалуйста, дату рождения.\nФормат: DD.MM.YYYY или DD/MM/YYYY (например, 07.05.1996).",
    "ask.birth_time":"⏰ Укажи время рождения.\nФормат: HH:MM (24ч) или напиши «не знаю».",
    "ask.birth_place":"📍 Введи место рождения (город, страна). На любом языке.",
    "ask.delivery_time":"⏰ Удобное время доставки — HH:MM (например, 09:00).",
    "ask.gender":"⚧ Выбери кнопку или напиши: Мужской / Женский / Небинарный / Не указывать.",
    "ok.name":"{v}, прекрасно! Имя обновлено ✨","ok.birth_date":"{name}, отлично — дата рождения сохранена ✨",
    "ok.birth_time":"{name}, супер — время рождения сохранено ✨","ok.birth_place":"{name}, место рождения сохранено ✨",
    "ok.delivery_time":"{name}, время доставки обновлено: {time} ✨","ok.gender":"{name}, гендер сохранён ✨",
    "err.date":"Формат: DD.MM.YYYY или DD/MM/YYYY.","err.time":"Формат: HH:MM (24ч).",
    "err.time_or_unknown":"Формат: HH:MM или «не знаю».","err.short":"Слишком коротко. Попробуй ещё раз.","err.tz_format":"Неверный формат",
    "topics.title":"📂 Темы"
},
"de":{
    "settings.title":"⚙️ Einstellungen\n\n✨ Dein persönliches kosmisches Panel.",
    "btn.profile":"🪐 Profil","btn.delivery":"🚀 Zustellung","btn.categories":"📂 Themen","btn.notifs":"🔔 Benachrichtigungen",
    "btn.lang":"🌍 Sprache","btn.premium":"👑 Premium","btn.reset":"♻️ Zurücksetzen","btn.back":"⬅️ Zurück",
    "profile.title":"🪐 Profil","profile.name":"Name","profile.birth_date":"Geburtsdatum","profile.birth_time":"Geburtszeit",
    "profile.birth_place":"Geburtsort","profile.gender":"Geschlecht","profile.not_set":"nicht angegeben",
    "profile.intro":"💫 Deine Geburtskarte leuchtet. Was möchtest du aktualisieren?",
    "profile.hint":"→ Bei Bedarf aktualisieren.",
    "gender.m":"🧔 Männlich","gender.f":"👩 Weiblich","gender.nb":"🌈 Nichtbinär","gender.na":"🙈 Keine Angabe",
    "overview.settings":"Einstellungen","overview.profile":"Profil","overview.horoscope_delivery":"Horoskop-Zustellung",
    "overview.time":"Uhrzeit","overview.timezone":"Zeitzone","overview.topics":"Themen","overview.notifications":"Benachrichtigungen",
    "menu.profile":"🪐 Profil","menu.delivery":"🚀 Zustellung","menu.notifications":"⭐️ Benachrichtigungen","menu.language":"🌍 Sprache",
    "menu.main":"🏠 Hauptseite",
    "delivery.title":"🌟 Horoskop-Zustellung",
    "delivery.intro":"Lass das Universum sanft zu einem günstigen Zeitpunkt anklopfen. Wähle Zeit und Themen — deine persönlichen kosmischen Benachrichtigungen nach Plan ✨",
    "delivery.time":"⏱️ Benachrichtigungszeit","delivery.freq":"Häufigkeit","delivery.tz":"Zeitzone","delivery.topics":"🪐 Themen",
    "delivery.notification_time_btn":"⏱️ Benachrichtigungszeit","delivery.topics_btn":"🪐 Themen","delivery.timezone_btn":"🌍 Zeitzone",
    "delivery.enter_custom_time":"⏰ Eigene Zeit eingeben",
    "freq.daily":"Jeden Tag","freq.events":"Nach Ereignissen","freq.ondemand":"Auf Anfrage","tz.choose":"Wähle eine Zeitzone:",
    "topic.love_display":"❤️ Liebe","topic.career_display":"💼 Karriere","topic.daily_display":"✨ Täglich","topic.events_display":"🌟 Ereignisse",
    "notifs.title":"🔔 Benachrichtigungen","notifs.select_types":"Wähle Benachrichtigungstypen:",
    "notifs.daily_horoscope":"Tägliches Horoskop","notifs.important_events":"Wichtige Ereignisse",
    "notifs.lunar_calendar":"Mondkalender","notifs.mercury_retro":"Merkur rückläufig",
    "notifs.quiet_mode":"🌙 Ruhemodus","notifs.daily":"Täglich","notifs.events":"Ereignisbasiert",
    "v.on":"An","v.off":"Aus","lang.title":"Wähle die Sprache:",
    "reset.ask":"Alle Einstellungen & Profil zurücksetzen?","reset.done":"Daten zurückgesetzt. Öffne /settings zur erneuten Einrichtung.",
    "ask.name":"✍️ Bitte gib deinen Namen ein (2–40).","ask.birth_date":"🌙 Geburtsdatum bitte.\nFormat: DD.MM.YYYY oder DD/MM/YYYY (z. B. 07.05.1996).",
    "ask.birth_time":"⏰ Geburtszeit bitte.\nFormat: HH:MM (24h) oder 'ich weiß nicht'.",
    "ask.birth_place":"📍 Geburtsort (Stadt, Land). Beliebige Sprache.",
    "ask.delivery_time":"⏰ Bevorzugte Uhrzeit — HH:MM (z. B. 09:00).",
    "ask.gender":"⚧ Wähle oder tippe: Männlich / Weiblich / Nichtbinär / Keine Angabe.",
    "ok.name":"{v}, wunderbar! Name aktualisiert ✨","ok.birth_date":"{name}, perfekt — Datum gespeichert ✨",
    "ok.birth_time":"{name}, super — Zeit gespeichert ✨","ok.birth_place":"{name}, Ort gespeichert ✨",
    "ok.delivery_time":"{name}, Uhrzeit aktualisiert: {time} ✨","ok.gender":"{name}, Geschlecht gespeichert ✨",
    "err.date":"Nutze DD.MM.YYYY oder DD/MM/YYYY.","err.time":"Nutze HH:MM (24h).",
    "err.time_or_unknown":"Nutze HH:MM oder 'ich weiß nicht'.","err.short":"Zu kurz.","err.tz_format":"Ungültiges Format",
    "topics.title":"📂 Themen"
},
"es":{
    "settings.title":"⚙️ Ajustes\n\n✨ Tu panel cósmico personal.",
    "btn.profile":"🪐 Perfil","btn.delivery":"🚀 Envío","btn.categories":"📂 Temas","btn.notifs":"🔔 Notificaciones",
    "btn.lang":"🌍 Idioma","btn.premium":"👑 Premium","btn.reset":"♻️ Restablecer","btn.back":"⬅️ Atrás",
    "profile.title":"🪐 Perfil","profile.name":"Nombre","profile.birth_date":"Fecha de nacimiento","profile.birth_time":"Hora de nacimiento",
    "profile.birth_place":"Lugar de nacimiento","profile.gender":"Género","profile.not_set":"no configurado",
    "profile.intro":"💫 Tu carta natal brilla. ¿Qué actualizamos?",
    "profile.hint":"→ Actualiza si es necesario.",
    "gender.m":"🧔 Hombre","gender.f":"👩 Mujer","gender.nb":"🌈 No binario","gender.na":"🙈 Prefiero no decir",
    "overview.settings":"Ajustes","overview.profile":"Perfil","overview.horoscope_delivery":"Envío del horóscopo",
    "overview.time":"Hora","overview.timezone":"Zona horaria","overview.topics":"Temas","overview.notifications":"Notificaciones",
    "menu.profile":"🪐 Perfil","menu.delivery":"🚀 Envío","menu.notifications":"⭐️ Notificaciones","menu.language":"🌍 Idioma",
    "menu.main":"🏠 Principal",
    "delivery.title":"🌟 Envío del horóscopo",
    "delivery.intro":"Deja que el Universo llame suavemente en un momento conveniente. Elige hora y temas — tus notificaciones cósmicas personales programadas ✨",
    "delivery.time":"⏱️ Hora de notificación","delivery.freq":"Frecuencia","delivery.tz":"Zona horaria","delivery.topics":"🪐 Temas",
    "delivery.notification_time_btn":"⏱️ Hora de notificación","delivery.topics_btn":"🪐 Temas","delivery.timezone_btn":"🌍 Zona horaria",
    "delivery.enter_custom_time":"⏰ Introducir hora personalizada",
    "freq.daily":"Cada día","freq.events":"Por eventos","freq.ondemand":"A demanda","tz.choose":"Elige una zona horaria:",
    "topic.love_display":"❤️ Amor","topic.career_display":"💼 Carrera","topic.daily_display":"✨ Diario","topic.events_display":"🌟 Eventos",
    "notifs.title":"🔔 Notificaciones","notifs.select_types":"Selecciona tipos de notificación:",
    "notifs.daily_horoscope":"Horóscopo diario","notifs.important_events":"Eventos importantes",
    "notifs.lunar_calendar":"Calendario lunar","notifs.mercury_retro":"Mercurio retrógrado",
    "notifs.quiet_mode":"🌙 Modo silencioso","notifs.daily":"Diario","notifs.events":"Por eventos",
    "v.on":"Activado","v.off":"Desactivado","lang.title":"Elige el idioma de la interfaz:",
    "reset.ask":"¿Restablecer todos los ajustes y el perfil?","reset.done":"Datos restablecidos. Abre /settings para configurar de nuevo.",
    "ask.name":"✍️ Escribe, por favor, tu nombre (2–40).","ask.birth_date":"🌙 Indica tu fecha de nacimiento.\nFormato: DD.MM.YYYY o DD/MM/YYYY (p. ej., 07.05.1996).",
    "ask.birth_time":"⏰ Indica la hora de nacimiento.\nFormato: HH:MM (24h) o 'no lo sé'.",
    "ask.birth_place":"📍 Lugar de nacimiento (ciudad, país). Cualquier idioma.",
    "ask.delivery_time":"⏰ Hora preferida — HH:MM (p. ej., 09:00).",
    "ask.gender":"⚧ Elige o escribe: Hombre / Mujer / No binario / Prefiero no decir.",
    "ok.name":"{v}, ¡genial! Nombre actualizado ✨","ok.birth_date":"{name}, perfecto — fecha guardada ✨",
    "ok.birth_time":"{name}, listo — hora guardada ✨","ok.birth_place":"{name}, lugar guardado ✨",
    "ok.delivery_time":"{name}, hora de envío actualizada: {time} ✨","ok.gender":"{name}, género guardado ✨",
    "err.date":"Usa DD.MM.YYYY o DD/MM/YYYY.","err.time":"Usa HH:MM (24h).",
    "err.time_or_unknown":"Usa HH:MM o 'no lo sé'.","err.short":"Demasiado corto.","err.tz_format":"Formato no válido",
    "topics.title":"📂 Temas"
},
"id":{
    "settings.title":"⚙️ Pengaturan\n\n✨ Panel kosmik pribadimu.",
    "btn.profile":"🪐 Profil","btn.delivery":"🚀 Pengiriman","btn.categories":"📂 Topik","btn.notifs":"🔔 Notifikasi",
    "btn.lang":"🌍 Bahasa","btn.premium":"👑 Premium","btn.reset":"♻️ Atur ulang","btn.back":"⬅️ Kembali",
    "profile.title":"🪐 Profil","profile.name":"Nama","profile.birth_date":"Tanggal lahir","profile.birth_time":"Waktu lahir",
    "profile.birth_place":"Tempat lahir","profile.gender":"Gender","profile.not_set":"belum diatur",
    "profile.intro":"💫 Bagan kelahiranmu bersinar. Apa yang akan kita perbarui?",
    "profile.hint":"→ Perbarui bila perlu.",
    "gender.m":"🧔 Laki-laki","gender.f":"👩 Perempuan","gender.nb":"🌈 Non-biner","gender.na":"🙈 Tidak ingin sebutkan",
    "overview.settings":"Pengaturan","overview.profile":"Profil","overview.horoscope_delivery":"Pengiriman horoskop",
    "overview.time":"Waktu","overview.timezone":"Zona waktu","overview.topics":"Topik","overview.notifications":"Notifikasi",
    "menu.profile":"🪐 Profil","menu.delivery":"🚀 Pengiriman","menu.notifications":"⭐️ Notifikasi","menu.language":"🌍 Bahasa",
    "menu.main":"🏠 Utama",
    "delivery.title":"🌟 Pengiriman horoskop",
    "delivery.intro":"Biarkan Alam Semesta mengetuk lembut di saat yang tepat. Pilih waktu dan topik — notifikasi kosmik pribadimu sesuai jadwal ✨",
    "delivery.time":"⏱️ Waktu notifikasi","delivery.freq":"Frekuensi","delivery.tz":"Zona waktu","delivery.topics":"🪐 Topik",
    "delivery.notification_time_btn":"⏱️ Waktu notifikasi","delivery.topics_btn":"🪐 Topik","delivery.timezone_btn":"🌍 Zona waktu",
    "delivery.enter_custom_time":"⏰ Masukkan waktu sendiri",
    "freq.daily":"Setiap hari","freq.events":"Berdasarkan acara","freq.ondemand":"Sesuai permintaan","tz.choose":"Pilih zona waktu:",
    "topic.love_display":"❤️ Cinta","topic.career_display":"💼 Karier","topic.daily_display":"✨ Harian","topic.events_display":"🌟 Acara",
    "notifs.title":"🔔 Notifikasi","notifs.select_types":"Pilih jenis notifikasi:",
    "notifs.daily_horoscope":"Horoskop harian","notifs.important_events":"Acara penting",
    "notifs.lunar_calendar":"Kalender bulan","notifs.mercury_retro":"Merkurius retrograde",
    "notifs.quiet_mode":"🌙 Mode senyap","notifs.daily":"Harian","notifs.events":"Berdasarkan acara",
    "v.on":"Aktif","v.off":"Nonaktif","lang.title":"Pilih bahasa antarmuka:",
    "reset.ask":"Setel ulang semua pengaturan dan profil?","reset.done":"Data disetel ulang. Buka /settings untuk mengatur lagi.",
    "ask.name":"✍️ Tolong ketik namamu (2–40).","ask.birth_date":"🌙 Tanggal lahir, ya.\nFormat: DD.MM.YYYY atau DD/MM/YYYY (mis. 07.05.1996).",
    "ask.birth_time":"⏰ Jam lahir.\nFormat: HH:MM (24j) atau 'tidak tahu'.",
    "ask.birth_place":"📍 Tempat lahir (kota, negara). Bahasa apa saja boleh.",
    "ask.delivery_time":"⏰ Waktu kirim — HH:MM (mis. 09:00).",
    "ask.gender":"⚧ Pilih/ketik: Laki-laki / Perempuan / Non-biner / Tidak ingin sebutkan.",
    "ok.name":"{v}, mantap! Nama tersimpan ✨","ok.birth_date":"{name}, tanggal tersimpan ✨",
    "ok.birth_time":"{name}, waktu tersimpan ✨","ok.birth_place":"{name}, tempat tersimpan ✨",
    "ok.delivery_time":"{name}, waktu kirim diperbarui: {time} ✨","ok.gender":"{name}, gender tersimpan ✨",
    "err.date":"Gunakan DD.MM.YYYY atau DD/MM/YYYY.","err.time":"Gunakan HH:MM (24j).",
    "err.time_or_unknown":"Gunakan HH:MM atau 'tidak tahu'.","err.short":"Terlalu pendek.","err.tz_format":"Format tidak valid",
    "topics.title":"📂 Topik"
},
"pt":{
    "settings.title":"⚙️ Definições\n\n✨ O teu painel cósmico.",
    "btn.profile":"🪐 Perfil","btn.delivery":"🚀 Entrega","btn.categories":"📂 Tópicos","btn.notifs":"🔔 Notificações",
    "btn.lang":"🌍 Idioma","btn.premium":"👑 Premium","btn.reset":"♻️ Repor","btn.back":"⬅️ Voltar",
    "profile.title":"🪐 Perfil","profile.name":"Nome","profile.birth_date":"Data de nascimento","profile.birth_time":"Hora de nascimento",
    "profile.birth_place":"Local de nascimento","profile.gender":"Género","profile.not_set":"não definido",
    "profile.intro":"💫 O teu mapa natal brilha. O que vamos atualizar?",
    "profile.hint":"→ Atualiza se necessário.",
    "gender.m":"🧔 Masculino","gender.f":"👩 Feminino","gender.nb":"🌈 Não binário","gender.na":"🙈 Prefiro não dizer",
    "overview.settings":"Definições","overview.profile":"Perfil","overview.horoscope_delivery":"Entrega do horóscopo",
    "overview.time":"Hora","overview.timezone":"Fuso horário","overview.topics":"Tópicos","overview.notifications":"Notificações",
    "menu.profile":"🪐 Perfil","menu.delivery":"🚀 Entrega","menu.notifications":"⭐️ Notificações","menu.language":"🌍 Idioma",
    "menu.main":"🏠 Principal",
    "delivery.title":"🌟 Entrega do horóscopo",
    "delivery.intro":"Deixa o Universo bater suavemente num momento conveniente. Escolhe hora e tópicos — as tuas notificações cósmicas personalizadas programadas ✨",
    "delivery.time":"⏱️ Hora de notificação","delivery.freq":"Frequência","delivery.tz":"Fuso horário","delivery.topics":"🪐 Tópicos",
    "delivery.notification_time_btn":"⏱️ Hora de notificação","delivery.topics_btn":"🪐 Tópicos","delivery.timezone_btn":"🌍 Fuso horário",
    "delivery.enter_custom_time":"⏰ Introduzir hora personalizada",
    "freq.daily":"Todos os dias","freq.events":"Por eventos","freq.ondemand":"A pedido","tz.choose":"Escolhe um fuso horário:",
    "topic.love_display":"❤️ Amor","topic.career_display":"💼 Carreira","topic.daily_display":"✨ Diário","topic.events_display":"🌟 Eventos",
    "notifs.title":"🔔 Notificações","notifs.select_types":"Seleciona tipos de notificação:",
    "notifs.daily_horoscope":"Horóscopo diário","notifs.important_events":"Eventos importantes",
    "notifs.lunar_calendar":"Calendário lunar","notifs.mercury_retro":"Mercúrio retrógrado",
    "notifs.quiet_mode":"🌙 Modo silencioso","notifs.daily":"Diárias","notifs.events":"Por eventos",
    "v.on":"Ativo","v.off":"Inativo","lang.title":"Escolhe o idioma:",
    "reset.ask":"Repor todas as definições e o perfil?","reset.done":"Dados repostos. Abre /settings para configurar.",
    "ask.name":"✍️ Escreve, por favor, o teu nome (2–40).","ask.birth_date":"🌙 Indica a data de nascimento.\nFormato: DD.MM.YYYY ou DD/MM/YYYY (ex.: 07.05.1996).",
    "ask.birth_time":"⏰ Indica a hora de nascimento.\nFormato: HH:MM (24h) ou 'não sei'.",
    "ask.birth_place":"📍 Local de nascimento (cidade, país). Qualquer idioma.",
    "ask.delivery_time":"⏰ Hora preferida — HH:MM (ex.: 09:00).",
    "ask.gender":"⚧ Escolhe ou escreve: Masculino / Feminino / Não binário / Prefiro não dizer.",
    "ok.name":"{v}, perfeito! Nome atualizado ✨","ok.birth_date":"{name}, data guardada ✨",
    "ok.birth_time":"{name}, hora guardada ✨","ok.birth_place":"{name}, local guardado ✨",
    "ok.delivery_time":"{name}, hora atualizada: {time} ✨","ok.gender":"{name}, género guardado ✨",
    "err.date":"Usa DD.MM.YYYY ou DD/MM/YYYY.","err.time":"Usa HH:MM (24h).",
    "err.time_or_unknown":"Usa HH:MM ou 'não sei'.","err.short":"Demasiado curto.","err.tz_format":"Formato inválido",
    "topics.title":"📂 Tópicos"
}
}
def t(key:str, lang:str|None, **kw)->str:
    lang=(lang or "en").lower()
    if lang not in T: lang="en"
    s=T[lang].get(key) or T["en"].get(key, key)
    try: s=s.format(**kw) if kw else s
    except Exception: pass
    return s
def cat_title(key:str, lang:str|None)->str:
    d=CATS.get((lang or "en").lower(), CATS["en"])
    return d.get(key, key)


# ---- helpers used by onboarding (kept for backward-compat) ----
_GENDER_MAP = {
    "en": {"m":"Male","f":"Female","nb":"Non-binary","na":"Prefer not to say"},
    "ru": {"m":"Мужской","f":"Женский","nb":"Небинарный","na":"Не указывать"},
    "es": {"m":"Hombre","f":"Mujer","nb":"No binario","na":"Prefiero no decir"},
    "de": {"m":"Männlich","f":"Weiblich","nb":"Nichtbinär","na":"Keine Angabe"},
    "id": {"m":"Laki-laki","f":"Perempuan","nb":"Non-biner","na":"Tidak ingin sebutkan"},
    "pt": {"m":"Masculino","f":"Feminino","nb":"Não binário","na":"Prefiro não dizer"},
}

def label_gender(code:str, lang:str|None)->str:
    lang_map = _GENDER_MAP.get((lang or "en").lower(), _GENDER_MAP["en"])
    return lang_map.get((code or "").lower(), code or "")

# --- ZODIAC MAPS ---
_ZODIAC_MAP = {
    "en":{"aries":"Aries","taurus":"Taurus","gemini":"Gemini","cancer":"Cancer","leo":"Leo","virgo":"Virgo",
          "libra":"Libra","scorpio":"Scorpio","sagittarius":"Sagittarius","capricorn":"Capricorn",
          "aquarius":"Aquarius","pisces":"Pisces"},
    "ru":{"aries":"Овен","taurus":"Телец","gemini":"Близнецы","cancer":"Рак","leo":"Лев","virgo":"Дева",
          "libra":"Весы","scorpio":"Скорпион","sagittarius":"Стрелец","capricorn":"Козерог",
          "aquarius":"Водолей","pisces":"Рыбы"},
    "es":{"aries":"Aries","taurus":"Tauro","gemini":"Géminis","cancer":"Cáncer","leo":"Leo","virgo":"Virgo",
          "libra":"Libra","scorpio":"Escorpio","sagittarius":"Sagitario","capricorn":"Capricornio",
          "aquarius":"Acuario","pisces":"Piscis"},
    "de":{"aries":"Widder","taurus":"Stier","gemini":"Zwillinge","cancer":"Krebs","leo":"Löwe","virgo":"Jungfrau",
          "libra":"Waage","scorpio":"Skorpion","sagittarius":"Schütze","capricorn":"Steinbock",
          "aquarius":"Wassermann","pisces":"Fische"},
    "id":{"aries":"Aries","taurus":"Taurus","gemini":"Gemini","cancer":"Cancer","leo":"Leo","virgo":"Virgo",
          "libra":"Libra","scorpio":"Scorpio","sagittarius":"Sagitarius","capricorn":"Capricorn",
          "aquarius":"Aquarius","pisces":"Pisces"},
    "pt":{"aries":"Áries","taurus":"Touro","gemini":"Gêmeos","cancer":"Câncer","leo":"Leão","virgo":"Virgem",
          "libra":"Libra","scorpio":"Escorpião","sagittarius":"Sagitário","capricorn":"Capricórnio",
          "aquarius":"Aquário","pisces":"Peixes"},
}

def label_zodiac(sign: str, lang: str | None = None) -> str:
    lang = (lang or "en").lower()
    d = _ZODIAC_MAP.get(lang, _ZODIAC_MAP["en"])
    return d.get((sign or "").lower(), sign or "")

# --- PREMIUM TRANSLATIONS ---

# --- INTRO (Step 1) ---
T.setdefault("ru", {}).setdefault("premium.intro_html",
"👑 <b>True Astro Premium</b>\n✨ <i>Когда нужно больше, чем просто гороскоп.</i>\n\n<b>Ты получаешь:</b>\n🌙 Прогнозы, созданные лично по твоей натальной карте — день, неделя, месяц, с учётом планет и транзитов.\n💞 Совместимость, которая показывает, почему вы совпадаете или нет — по звёздам, а не догадкам.\n🪐 Будущее на ладони — ключевые даты, всплески удачи, фазы роста и восстановления.\n⚙️ Настройку под себя — темы, часовой пояс, тихие часы и персональные напоминания.\n⭐ Приоритет, история, ноль рекламы.\n\n💫 <i>Премиум — это твоё астрологическое преимущество</i>")

# --- PLANS (Step 2) ---
T.setdefault("ru", {}).setdefault("premium.plans_html",
"👑 <b>Премиум-подписка</b>\n\n🌙 <b>Месяц</b> — <b>4.99 USD</b> — чтобы попробовать и увидеть эффект в ближайшие 30 дней.\n🪐 <b>Год</b> — <b>39.99 USD (−33 %)</b> — лучший выбор: доступ на весь год, экономия и спокойствие.\n<i>(всего ≈ 3.33 USD в месяц)</i>\n\n💫 В обоих планах: глубокие прогнозы по натальной карте, совместимость, календарь удачи, напоминания, приоритет, без рекламы.")

T.setdefault("ru", {}).setdefault("premium.choice_month_html",
"👑 <b>True Astro Premium — месяц</b>\n\n✨ <b>Вселенная ждёт — осталось выбрать способ:</b>\n\n⭐ <b>Stars</b> — мгновенно через Telegram\n💳 Можно оплатить картой или балансом Telegram.\n\n💠 <b>Crypto Pay</b> — безопасно и быстро\n🪙 Через TON / USDT / BTC / ETH.\n\n💫 После оплаты премиум активируется автоматически — без ожидания.\n\n<i>4.99 USD / 30 дней</i>")

T.setdefault("ru", {}).setdefault("premium.choice_year_html",
"👑 <b>True Astro Premium — год</b>\n\n✨ <b>Вселенная ждёт — осталось выбрать способ:</b>\n\n⭐ <b>Stars</b> — мгновенно через Telegram\n💳 Можно оплатить картой или балансом Telegram.\n\n💠 <b>Crypto Pay</b> — безопасно и быстро\n🪙 Через TON / USDT / BTC / ETH.\n\n💫 После оплаты премиум активируется автоматически — без ожидания.\n\n<i>39.99 USD / 365 дней</i>")

T.setdefault("en", {}).setdefault("premium.intro_html",
"👑 <b>True Astro Premium</b>\n✨ <i>When you need more than just a horoscope.</i>\n\n<b>You get:</b>\n🌙 Forecasts created personally based on your natal chart — daily, weekly, monthly, considering planets and transits.\n💞 Compatibility that shows why you match or don't — by the stars, not guesswork.\n🪐 Future in your hands — key dates, bursts of luck, phases of growth and recovery.\n⚙️ Customization — topics, time zone, quiet hours and personal reminders.\n⭐ Priority, history, zero ads.\n\n💫 <i>Premium is your astrological advantage</i>")

T.setdefault("en", {}).setdefault("premium.plans_html",
"👑 <b>Premium subscription</b>\n\n🌙 <b>Month</b> — <b>4.99 USD</b> — to try and see the effect in the next 30 days.\n🪐 <b>Year</b> — <b>39.99 USD (−33 %)</b> — best choice: access all year, savings and peace of mind.\n<i>(only ≈ 3.33 USD per month)</i>\n\n💫 Both plans include: deep natal chart forecasts, compatibility, lucky days, reminders, priority, no ads.")

T.setdefault("en", {}).setdefault("premium.choice_month_html",
"👑 <b>True Astro Premium — month</b>\n\n✨ <b>The Universe awaits — just choose your way:</b>\n\n⭐ <b>Stars</b> — instant via Telegram\n💳 Pay with card or Telegram balance.\n\n💠 <b>Crypto Pay</b> — safe and fast\n🪙 Via TON / USDT / BTC / ETH.\n\n💫 After payment, premium activates automatically — no waiting.\n\n<i>4.99 USD / 30 days</i>")

T.setdefault("en", {}).setdefault("premium.choice_year_html",
"👑 <b>True Astro Premium — year</b>\n\n✨ <b>The Universe awaits — just choose your way:</b>\n\n⭐ <b>Stars</b> — instant via Telegram\n💳 Pay with card or Telegram balance.\n\n💠 <b>Crypto Pay</b> — safe and fast\n🪙 Via TON / USDT / BTC / ETH.\n\n💫 After payment, premium activates automatically — no waiting.\n\n<i>39.99 USD / 365 days</i>")

T.setdefault("es", {}).setdefault("premium.intro_html",
"👑 <b>True Astro Premium</b>\n✨ <i>Cuando necesitas más que un simple horóscopo.</i>\n\n<b>Obtienes:</b>\n🌙 Pronósticos creados personalmente según tu carta natal — diarios, semanales, mensuales, considerando planetas y tránsitos.\n💞 Compatibilidad que muestra por qué coinciden o no — según las estrellas, no suposiciones.\n🪐 Futuro en tus manos — fechas clave, ráfagas de suerte, fases de crecimiento y recuperación.\n⚙️ Personalización — temas, zona horaria, horas silenciosas y recordatorios personales.\n⭐ Prioridad, historial, cero anuncios.\n\n💫 <i>Premium es tu ventaja astrológica</i>")

T.setdefault("es", {}).setdefault("premium.plans_html",
"👑 <b>Suscripción Premium</b>\n\n🌙 <b>Mes</b> — <b>4.99 USD</b> — para probar y ver el efecto en los próximos 30 días.\n🪐 <b>Año</b> — <b>39.99 USD (−33 %)</b> — mejor opción: acceso todo el año, ahorro y tranquilidad.\n<i>(solo ≈ 3.33 USD al mes)</i>\n\n💫 Ambos planes incluyen: pronósticos profundos de carta natal, compatibilidad, días de suerte, recordatorios, prioridad, sin anuncios.")

T.setdefault("es", {}).setdefault("premium.choice_month_html",
"👑 <b>True Astro Premium — mes</b>\n\n✨ <b>El Universo espera — solo elige tu forma:</b>\n\n⭐ <b>Stars</b> — instantáneo vía Telegram\n💳 Paga con tarjeta o saldo de Telegram.\n\n💠 <b>Crypto Pay</b> — seguro y rápido\n🪙 Vía TON / USDT / BTC / ETH.\n\n💫 Después del pago, premium se activa automáticamente — sin esperas.\n\n<i>4.99 USD / 30 días</i>")

T.setdefault("es", {}).setdefault("premium.choice_year_html",
"👑 <b>True Astro Premium — año</b>\n\n✨ <b>El Universo espera — solo elige tu forma:</b>\n\n⭐ <b>Stars</b> — instantáneo vía Telegram\n💳 Paga con tarjeta o saldo de Telegram.\n\n💠 <b>Crypto Pay</b> — seguro y rápido\n🪙 Vía TON / USDT / BTC / ETH.\n\n💫 Después del pago, premium se activa automáticamente — sin esperas.\n\n<i>39.99 USD / 365 días</i>")

T.setdefault("de", {}).setdefault("premium.intro_html",
"👑 <b>True Astro Premium</b>\n✨ <i>Wenn du mehr als nur ein Horoskop brauchst.</i>\n\n<b>Du bekommst:</b>\n🌙 Prognosen, die persönlich auf deiner Geburtskarte basieren — täglich, wöchentlich, monatlich, unter Berücksichtigung von Planeten und Transiten.\n💞 Kompatibilität, die zeigt, warum ihr übereinstimmt oder nicht — nach den Sternen, nicht nach Vermutungen.\n🪐 Zukunft in deiner Hand — Schlüsseldaten, Glücksschübe, Wachstums- und Erholungsphasen.\n⚙️ Personalisierung — Themen, Zeitzone, ruhige Stunden und persönliche Erinnerungen.\n⭐ Priorität, Historie, null Werbung.\n\n💫 <i>Premium ist dein astrologischer Vorteil</i>")

T.setdefault("de", {}).setdefault("premium.plans_html",
"👑 <b>Premium-Abo</b>\n\n🌙 <b>Monat</b> — <b>4.99 USD</b> — um zu testen und den Effekt in den nächsten 30 Tagen zu sehen.\n🪐 <b>Jahr</b> — <b>39.99 USD (−33 %)</b> — beste Wahl: Zugang das ganze Jahr, Ersparnis und Ruhe.\n<i>(nur ≈ 3.33 USD pro Monat)</i>\n\n💫 Beide Pläne beinhalten: tiefe Geburtskartenprognosen, Kompatibilität, Glückstage, Erinnerungen, Priorität, keine Werbung.")

T.setdefault("de", {}).setdefault("premium.choice_month_html",
"👑 <b>True Astro Premium — Monat</b>\n\n✨ <b>Das Universum wartet — wähle einfach deinen Weg:</b>\n\n⭐ <b>Stars</b> — sofort via Telegram\n💳 Mit Karte oder Telegram-Guthaben bezahlen.\n\n💠 <b>Crypto Pay</b> — sicher und schnell\n🪙 Via TON / USDT / BTC / ETH.\n\n💫 Nach der Zahlung wird Premium automatisch aktiviert — ohne Warten.\n\n<i>4.99 USD / 30 Tage</i>")

T.setdefault("de", {}).setdefault("premium.choice_year_html",
"👑 <b>True Astro Premium — Jahr</b>\n\n✨ <b>Das Universum wartet — wähle einfach deinen Weg:</b>\n\n⭐ <b>Stars</b> — sofort via Telegram\n💳 Mit Karte oder Telegram-Guthaben bezahlen.\n\n💠 <b>Crypto Pay</b> — sicher und schnell\n🪙 Via TON / USDT / BTC / ETH.\n\n💫 Nach der Zahlung wird Premium automatisch aktiviert — ohne Warten.\n\n<i>39.99 USD / 365 Tage</i>")

T.setdefault("pt", {}).setdefault("premium.intro_html",
"👑 <b>True Astro Premium</b>\n✨ <i>Quando você precisa de mais do que apenas um horóscopo.</i>\n\n<b>Você recebe:</b>\n🌙 Previsões criadas pessoalmente com base no seu mapa natal — diário, semanal, mensal, considerando planetas e trânsitos.\n💞 Compatibilidade que mostra por que vocês combinam ou não — pelas estrelas, não por suposições.\n🪐 Futuro nas suas mãos — datas-chave, rajadas de sorte, fases de crescimento e recuperação.\n⚙️ Personalização — tópicos, fuso horário, horas silenciosas e lembretes pessoais.\n⭐ Prioridade, histórico, zero anúncios.\n\n💫 <i>Premium é sua vantagem astrológica</i>")

T.setdefault("pt", {}).setdefault("premium.plans_html",
"👑 <b>Assinatura Premium</b>\n\n🌙 <b>Mês</b> — <b>4.99 USD</b> — para experimentar e ver o efeito nos próximos 30 dias.\n🪐 <b>Ano</b> — <b>39.99 USD (−33 %)</b> — melhor escolha: acesso o ano todo, economia e tranquilidade.\n<i>(apenas ≈ 3.33 USD por mês)</i>\n\n💫 Ambos os planos incluem: previsões profundas do mapa natal, compatibilidade, dias de sorte, lembretes, prioridade, sem anúncios.")

T.setdefault("pt", {}).setdefault("premium.choice_month_html",
"👑 <b>True Astro Premium — mês</b>\n\n✨ <b>O Universo espera — basta escolher seu caminho:</b>\n\n⭐ <b>Stars</b> — instantâneo via Telegram\n💳 Pague com cartão ou saldo do Telegram.\n\n💠 <b>Crypto Pay</b> — seguro e rápido\n🪙 Via TON / USDT / BTC / ETH.\n\n💫 Após o pagamento, premium ativa automaticamente — sem espera.\n\n<i>4.99 USD / 30 dias</i>")

T.setdefault("pt", {}).setdefault("premium.choice_year_html",
"👑 <b>True Astro Premium — ano</b>\n\n✨ <b>O Universo espera — basta escolher seu caminho:</b>\n\n⭐ <b>Stars</b> — instantâneo via Telegram\n💳 Pague com cartão ou saldo do Telegram.\n\n💠 <b>Crypto Pay</b> — seguro e rápido\n🪙 Via TON / USDT / BTC / ETH.\n\n💫 Após o pagamento, premium ativa automaticamente — sem espera.\n\n<i>39.99 USD / 365 dias</i>")

T.setdefault("id", {}).setdefault("premium.intro_html",
"👑 <b>True Astro Premium</b>\n✨ <i>Ketika Anda membutuhkan lebih dari sekadar horoskop.</i>\n\n<b>Anda mendapat:</b>\n🌙 Ramalan yang dibuat secara pribadi berdasarkan peta kelahiran Anda — harian, mingguan, bulanan, dengan mempertimbangkan planet dan transit.\n💞 Kecocokan yang menunjukkan mengapa Anda cocok atau tidak — menurut bintang, bukan tebakan.\n🪐 Masa depan di tangan Anda — tanggal penting, ledakan keberuntungan, fase pertumbuhan dan pemulihan.\n⚙️ Personalisasi — topik, zona waktu, jam tenang, dan pengingat pribadi.\n⭐ Prioritas, riwayat, nol iklan.\n\n💫 <i>Premium adalah keuntungan astrologi Anda</i>")

T.setdefault("id", {}).setdefault("premium.plans_html",
"👑 <b>Langganan Premium</b>\n\n🌙 <b>Bulanan</b> — <b>4.99 USD</b> — untuk mencoba dan melihat hasilnya dalam 30 hari ke depan.\n🪐 <b>Tahunan</b> — <b>39.99 USD (−33 %)</b> — pilihan terbaik: akses sepanjang tahun, hemat dan tenang.\n<i>(hanya ≈ 3.33 USD per bulan)</i>\n\n💫 Kedua paket termasuk: ramalan peta kelahiran mendalam, kecocokan, hari keberuntungan, pengingat, prioritas, tanpa iklan.")

T.setdefault("id", {}).setdefault("premium.choice_month_html",
"👑 <b>True Astro Premium — bulanan</b>\n\n✨ <b>Alam Semesta menunggu — tinggal pilih caramu:</b>\n\n⭐ <b>Stars</b> — instan via Telegram\n💳 Bayar dengan kartu atau saldo Telegram.\n\n💠 <b>Crypto Pay</b> — aman dan cepat\n🪙 Via TON / USDT / BTC / ETH.\n\n💫 Setelah pembayaran, premium aktif otomatis — tanpa menunggu.\n\n<i>4.99 USD / 30 hari</i>")

T.setdefault("id", {}).setdefault("premium.choice_year_html",
"👑 <b>True Astro Premium — tahunan</b>\n\n✨ <b>Alam Semesta menunggu — tinggal pilih caramu:</b>\n\n⭐ <b>Stars</b> — instan via Telegram\n💳 Bayar dengan kartu atau saldo Telegram.\n\n💠 <b>Crypto Pay</b> — aman dan cepat\n🪙 Via TON / USDT / BTC / ETH.\n\n💫 Setelah pembayaran, premium aktif otomatis — tanpa menunggu.\n\n<i>39.99 USD / 365 hari</i>")

# Premium buttons
T.setdefault("ru", {}).setdefault("premium.pay_stars_btn", "⭐️ Оплатить Stars")
T.setdefault("ru", {}).setdefault("premium.pay_crypto_btn", "💳 Оплатить Crypto Pay")
T.setdefault("ru", {}).setdefault("premium.back_btn", "↩️ Назад")
T.setdefault("en", {}).setdefault("premium.pay_stars_btn", "⭐️ Pay with Stars")
T.setdefault("en", {}).setdefault("premium.pay_crypto_btn", "💳 Pay with Crypto")
T.setdefault("en", {}).setdefault("premium.back_btn", "↩️ Back")
T.setdefault("es", {}).setdefault("premium.pay_stars_btn", "⭐️ Pagar con Stars")
T.setdefault("es", {}).setdefault("premium.pay_crypto_btn", "💳 Pagar con Crypto Pay")
T.setdefault("es", {}).setdefault("premium.back_btn", "↩️ Atrás")
T.setdefault("de", {}).setdefault("premium.pay_stars_btn", "⭐️ Mit Stars zahlen")
T.setdefault("de", {}).setdefault("premium.pay_crypto_btn", "💳 Mit Crypto Pay zahlen")
T.setdefault("de", {}).setdefault("premium.back_btn", "↩️ Zurück")
T.setdefault("pt", {}).setdefault("premium.pay_stars_btn", "⭐️ Pagar com Stars")
T.setdefault("pt", {}).setdefault("premium.pay_crypto_btn", "💳 Pagar com Crypto Pay")
T.setdefault("pt", {}).setdefault("premium.back_btn", "↩️ Voltar")
T.setdefault("id", {}).setdefault("premium.pay_stars_btn", "⭐️ Bayar dengan Stars")
T.setdefault("id", {}).setdefault("premium.pay_crypto_btn", "💳 Bayar dengan Crypto Pay")
T.setdefault("id", {}).setdefault("premium.back_btn", "↩️ Kembali")


SUPPORTED_LANGS = {"en","ru","de","es","pt","id"}

def normalize_lang(code: str | None) -> str:
    c = (code or "").split("-")[0].lower()
    return c if c in SUPPORTED_LANGS else "ru"


async def get_user_lang(user_id: int, tg_lang_code: str | None = None) -> str:
    """Единый источник правды про язык:
       1) app.db.get_user().language (САМОЕ СВЕЖЕЕ из БД)
       2) app.store.store (lang/language)
       3) tg_lang_code (из Telegram)
       4) 'en' (дефолт)
    """
    # 1) БД - ПЕРВЫЙ ПРИОРИТЕТ (самое свежее значение)
    try:
        from app.db import get_user
        row = await get_user(user_id)
        if row:
            v = row.get("language") or row.get("lang")
            if v:
                return normalize_lang(v)
    except Exception:
        pass
    
    # 2) store - второй приоритет
    try:
        from app.store import store
        st = await store.get_or_create(user_id)
        v = st.get("lang") or st.get("language")
        if v:
            return normalize_lang(v)
    except Exception:
        pass
    
    # 3) telegram lang code
    if tg_lang_code:
        return normalize_lang(tg_lang_code)
    
    # 4) default - АНГЛИЙСКИЙ
    return "en"

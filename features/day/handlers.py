# -*- coding: utf-8 -*-
"""
Handlers для гороскопа с персонализацией на 6 языках
Персонализация: имя пользователя (с большой буквы), знак зодиака, стихия
Стиль: простой, понятный, конкретные советы как в настоящих гороскопах
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone

from aiogram import F, Router
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

# НОВЫЙ ИМПОРТ: декоратор проверки доступа для freemium системы
from app.access_control import require_access

router = Router()

# UI Labels
UI = {
    "ru": {"OVERVIEW": "🔮 Общий прогноз", "TONE": "🜁 Настроение дня", "RHYTHM": "🌙 По часам", 
           "FACTS": "🛰 Планеты", "MAP": "📅 План дня", "CAREER": "💼 Работа", 
           "LOVE": "❤️ Любовь", "HEALTH": "🌿 Здоровье", "PROJECTS": "📚 Дела", "BACK": "⬅️ Назад"},
    "en": {"OVERVIEW": "🔮 Overview", "TONE": "🜁 Mood", "RHYTHM": "🌙 By Hours",
           "FACTS": "🛰 Planets", "MAP": "📅 Day Plan", "CAREER": "💼 Work",
           "LOVE": "❤️ Love", "HEALTH": "🌿 Health", "PROJECTS": "📚 Tasks", "BACK": "⬅️ Back"},
    "es": {"OVERVIEW": "🔮 Resumen", "TONE": "🜁 Humor", "RHYTHM": "🌙 Por horas",
           "FACTS": "🛰 Planetas", "MAP": "📅 Plan", "CAREER": "💼 Trabajo",
           "LOVE": "❤️ Amor", "HEALTH": "🌿 Salud", "PROJECTS": "📚 Tareas", "BACK": "⬅️ Volver"},
    "de": {"OVERVIEW": "🔮 Überblick", "TONE": "🜁 Stimmung", "RHYTHM": "🌙 Nach Stunden",
           "FACTS": "🛰 Planeten", "MAP": "📅 Tagesplan", "CAREER": "💼 Arbeit",
           "LOVE": "❤️ Liebe", "HEALTH": "🌿 Gesundheit", "PROJECTS": "📚 Aufgaben", "BACK": "⬅️ Zurück"},
    "pt": {"OVERVIEW": "🔮 Visão geral", "TONE": "🜁 Humor", "RHYTHM": "🌙 Por horas",
           "FACTS": "🛰 Planetas", "MAP": "📅 Plano", "CAREER": "💼 Trabalho",
           "LOVE": "❤️ Amor", "HEALTH": "🌿 Saúde", "PROJECTS": "📚 Tarefas", "BACK": "⬅️ Voltar"},
    "id": {"OVERVIEW": "🔮 Ikhtisar", "TONE": "🜁 Suasana", "RHYTHM": "🌙 Per jam",
           "FACTS": "🛰 Planet", "MAP": "📅 Rencana", "CAREER": "💼 Kerja",
           "LOVE": "❤️ Cinta", "HEALTH": "🌿 Kesehatan", "PROJECTS": "📚 Tugas", "BACK": "⬅️ Kembali"},
}

def _safe_lang(code: str) -> str:
    code = (code or "en").split("-")[0].lower()
    return code if code in UI else "en"

# Знаки зодиака и стихии
ZODIAC_ELEMENTS = {
    "Aries": "Fire", "Leo": "Fire", "Sagittarius": "Fire",
    "Taurus": "Earth", "Virgo": "Earth", "Capricorn": "Earth",
    "Gemini": "Air", "Libra": "Air", "Aquarius": "Air",
    "Cancer": "Water", "Scorpio": "Water", "Pisces": "Water",
}

# Переводы стихий
ELEMENT_NAMES = {
    "ru": {"Fire": "Огонь", "Earth": "Земля", "Air": "Воздух", "Water": "Вода"},
    "en": {"Fire": "Fire", "Earth": "Earth", "Air": "Air", "Water": "Water"},
    "es": {"Fire": "Fuego", "Earth": "Tierra", "Air": "Aire", "Water": "Agua"},
    "de": {"Fire": "Feuer", "Earth": "Erde", "Air": "Luft", "Water": "Wasser"},
    "pt": {"Fire": "Fogo", "Earth": "Terra", "Air": "Ar", "Water": "Água"},
    "id": {"Fire": "Api", "Earth": "Tanah", "Air": "Udara", "Water": "Air"},
}

# Переводы знаков зодиака
ZODIAC_NAMES = {
    "ru": {
        "Aries": "Овен", "Taurus": "Телец", "Gemini": "Близнецы",
        "Cancer": "Рак", "Leo": "Лев", "Virgo": "Дева",
        "Libra": "Весы", "Scorpio": "Скорпион", "Sagittarius": "Стрелец",
        "Capricorn": "Козерог", "Aquarius": "Водолей", "Pisces": "Рыбы"
    },
    "en": {
        "Aries": "Aries", "Taurus": "Taurus", "Gemini": "Gemini",
        "Cancer": "Cancer", "Leo": "Leo", "Virgo": "Virgo",
        "Libra": "Libra", "Scorpio": "Scorpio", "Sagittarius": "Sagittarius",
        "Capricorn": "Capricorn", "Aquarius": "Aquarius", "Pisces": "Pisces"
    },
    "es": {
        "Aries": "Aries", "Taurus": "Tauro", "Gemini": "Géminis",
        "Cancer": "Cáncer", "Leo": "Leo", "Virgo": "Virgo",
        "Libra": "Libra", "Scorpio": "Escorpio", "Sagittarius": "Sagitario",
        "Capricorn": "Capricornio", "Aquarius": "Acuario", "Pisces": "Piscis"
    },
    "de": {
        "Aries": "Widder", "Taurus": "Stier", "Gemini": "Zwillinge",
        "Cancer": "Krebs", "Leo": "Löwe", "Virgo": "Jungfrau",
        "Libra": "Waage", "Scorpio": "Skorpion", "Sagittarius": "Schütze",
        "Capricorn": "Steinbock", "Aquarius": "Wassermann", "Pisces": "Fische"
    },
    "pt": {
        "Aries": "Áries", "Taurus": "Touro", "Gemini": "Gêmeos",
        "Cancer": "Câncer", "Leo": "Leão", "Virgo": "Virgem",
        "Libra": "Libra", "Scorpio": "Escorpião", "Sagittarius": "Sagitário",
        "Capricorn": "Capricórnio", "Aquarius": "Aquário", "Pisces": "Peixes"
    },
    "id": {
        "Aries": "Aries", "Taurus": "Taurus", "Gemini": "Gemini",
        "Cancer": "Cancer", "Leo": "Leo", "Virgo": "Virgo",
        "Libra": "Libra", "Scorpio": "Scorpio", "Sagittarius": "Sagittarius",
        "Capricorn": "Capricorn", "Aquarius": "Aquarius", "Pisces": "Pisces"
    }
}

def _get_element(zodiac_sign: str) -> str:
    """Получить стихию по знаку зодиака"""
    return ZODIAC_ELEMENTS.get(zodiac_sign, "Air")

def _format_name(name: str) -> str:
    """Форматировать имя с большой буквы"""
    if not name:
        return ""
    return name.strip().capitalize()

def _get_personalized_greeting(user, lang: str) -> str:
    """Создать персонализированное приветствие"""
    name = _format_name(user.name)
    zodiac = user.zodiac_sign
    element = _get_element(zodiac)
    
    zodiac_local = ZODIAC_NAMES.get(lang, ZODIAC_NAMES["en"]).get(zodiac, zodiac)
    element_local = ELEMENT_NAMES.get(lang, ELEMENT_NAMES["en"]).get(element, element)
    
    greetings = {
        "ru": f"✨ **{name}**, {zodiac_local} стихии {element_local}",
        "en": f"✨ **{name}**, {zodiac_local} of {element_local} element",
        "es": f"✨ **{name}**, {zodiac_local} del elemento {element_local}",
        "de": f"✨ **{name}**, {zodiac_local} des Elements {element_local}",
        "pt": f"✨ **{name}**, {zodiac_local} do elemento {element_local}",
        "id": f"✨ **{name}**, {zodiac_local} elemen {element_local}",
    }
    
    return greetings.get(lang, greetings["en"]) + "\n\n"

def _make_kb(lang: str) -> InlineKeyboardMarkup:
    L = UI[lang]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=L["OVERVIEW"], callback_data="day:overview")],
        [InlineKeyboardButton(text=L["TONE"], callback_data="day:tone"),
         InlineKeyboardButton(text=L["RHYTHM"], callback_data="day:rhythm")],
        [InlineKeyboardButton(text=L["FACTS"], callback_data="day:facts"),
         InlineKeyboardButton(text=L["MAP"], callback_data="day:map")],
        [InlineKeyboardButton(text=L["CAREER"], callback_data="day:career"),
         InlineKeyboardButton(text=L["LOVE"], callback_data="day:love")],
        [InlineKeyboardButton(text=L["HEALTH"], callback_data="day:health"),
         InlineKeyboardButton(text=L["PROJECTS"], callback_data="day:projects")],
        [InlineKeyboardButton(text=L["BACK"], callback_data="main:menu")]
    ])

async def _build_user(user_id: int, name: str):
    try:
        from app.features.horoscope_today import UserOnboarding, _build_user as orig_build
        return await orig_build(user_id, name)
    except:
        from app.features.horoscope_today import UserOnboarding
        return UserOnboarding(user_id=user_id, name=name, language="en", 
                            timezone="Europe/Moscow", zodiac_sign="Aquarius")

# ==================== ТЕКСТЫ НА РУССКОМ ====================

TEXTS_RU = {
    "overview": """🔮 **Общий гороскоп на сегодня**

День обещает быть насыщенным, но вполне управляемым. Главное – не хвататься за всё сразу, а расставить приоритеты с самого утра.

**🌅 Первая половина дня**
До обеда энергии будет достаточно для решения рабочих вопросов. Это хорошее время для встреч, переговоров и важных звонков – вы сможете убедительно донести свою точку зрения. Только не затягивайте разговоры, старайтесь быть конкретнее.

Возможны небольшие технические заминки – то интернет подвиснет, то документы не откроются. Не паникуйте, просто заложите на это дополнительные 15-20 минут. Лучше перестраховаться, чем потом нервничать.

**🌆 Вторая половина дня**
После обеда темп немного спадёт, и это нормально. Не стоит насиловать себя сложными задачами – лучше займитесь рутинными делами, которые давно откладывали. Разобрать почту, навести порядок в документах, обновить списки задач – самое время.

Ближе к вечеру может появиться желание всё бросить и заняться чем-то приятным. Если есть возможность – не отказывайте себе. Короткая прогулка, встреча с другом или просто любимое хобби помогут восстановить силы.

**⚠️ На что обратить внимание**
Сегодня звёзды советуют быть осторожнее с обещаниями. Если не уверены, что сможете выполнить – лучше честно скажите «нет» сразу, чем потом оправдываться. Люди ценят честность больше, чем вежливую ложь.

В отношениях с близкими старайтесь не быть слишком категоричным. То, что кажется вам очевидным, для других может быть совсем не таким. Послушайте, что говорят, прежде чем настаивать на своём.

**🚫 Чего лучше избегать**
• Крупных покупок без предварительного обдумывания
• Спонтанных решений по важным вопросам  
• Споров с начальством или коллегами
• Переедания, особенно на ночь

**Что пойдёт на пользу**
• Завершение начатых дел
• Общение с теми, кто вас понимает
• Физическая активность в меру
• Планирование следующего дня

**✨ Итог дня**
В целом день благоприятный для поступательного движения вперёд. Не ждите чудес и революционных прорывов – но если будете действовать методично и без суеты, к вечеру сможете с удовлетворением отметить, что многое удалось сделать.""",

    "tone": """🜁 **Настроение и энергия дня**

Сегодняшний день можно сравнить с ровной дорогой с небольшими холмами. Не будет резких подъёмов или спусков, но придётся прикладывать усилия, чтобы двигаться вперёд.

**🌅 Утреннее настроение**
Просыпаться будет легко, хотя первые полчаса может быть лёгкая сонливость. Ничего страшного – заварите хороший кофе или чай, и всё встанет на свои места. К 9-10 утра почувствуете прилив бодрости.

Настроение будет рабочее, деловое. Вам захочется браться за дела и что-то делать. Это отличное время для задач, требующих концентрации. Только не перегружайте себя – оставьте немного энергии на вторую половину дня.

**🍽 Обеденное время**
Ближе к обеду может появиться лёгкая усталость. Это совершенно нормально – организм требует передышки. Обязательно сделайте перерыв, поешьте нормально, а не на бегу. Даже 15 минут отдыха помогут восстановиться.

Настроение может стать чуть более критичным. Вы начнёте замечать недостатки в работе – своей и чужой. Старайтесь не срываться на окружающих, лучше запишите замечания и вернётесь к ним позже, когда будете спокойнее.

**🌆 Вечерняя энергия**
Ближе к вечеру усталость нарастёт, но это будет приятная усталость от проделанной работы. Захочется отдохнуть, расслабиться, побыть в комфортной обстановке. Не игнорируйте эти сигналы – дайте себе отдохнуть.

Настроение станет более мягким, открытым для общения. Это хорошее время для разговоров с близкими, просмотра фильма или чтения книги. Только не планируйте на вечер ничего энергозатратного.

**💭 Эмоциональный фон**
В целом день будет стабильным эмоционально. Резких перепадов настроения не предвидится, если вы сами не будете себя накручивать. 💫 Может быть лёгкая раздражительность от мелких помех, но это пройдёт быстро.

Будьте внимательны к своим чувствам. Если заметите, что начинаете злиться или расстраиваться – возьмите паузу. Глубокий вдох, стакан воды, пара минут в тишине помогут вернуть равновесие.

**💡 Советы по настроению**
• Начните день с чего-то приятного – музыка, любимый завтрак, красивая одежда
• Не копите негатив – лучше сразу обсудить то, что не устраивает
• Хвалите себя за маленькие достижения в течение дня
• Вечером отпустите все рабочие мысли – завтра новый день

**⚠️ Энергетические ямы**
Если почувствуете упадок сил – не пытайтесь преодолеть его кофе. Лучше сделайте лёгкую разминку, выйдите на свежий воздух или просто смените занятие. Иногда 10 минут переключения дают больше, чем час упорной борьбы с усталостью.""",

    "rhythm": """🌙 **Ритм дня по часам**

День разделён на несколько периодов с разной энергией. Используйте это знание, чтобы планировать дела эффективнее.

**🌅 06:00 - 09:00 | Утренний старт**
Организм просыпается постепенно. Первый час уйдёт на раскачку – душ, завтрак, сборы. Не планируйте на это время ничего сложного, пусть всё идёт своим чередом.

К 8 утра мозг уже заработает нормально, можно начинать рабочие дела. Это хорошее время для планирования дня – составьте список того, что нужно сделать, и расставьте приоритеты.

**💼 09:00 - 12:00 | Пик продуктивности**
Самое рабочее время дня. Концентрация на максимуме, мышление ясное, энергии много. Беритесь за самые сложные и важные задачи именно сейчас.

Хорошо идут:
• Важные переговоры и встречи
• Аналитическая работа
• Принятие решений
• Творческие задачи
• Обучение новому

Старайтесь не распыляться на мелочи. Три часа сосредоточенной работы дадут больше результата, чем целый день суеты.

**🍽 12:00 - 14:00 | Обеденный спад**
Время замедлиться. Организм переключается на пищеварение, мозг требует отдыха. Не боритесь с этим – примите как данность.

Пообедайте нормально, не на бегу. Если возможно – сделайте короткую прогулку или просто посидите в тишине 10-15 минут. Не хватайтесь за сложные задачи – толку будет мало.

Это время хорошо подходит для:
• Обеда (логично!)
• Лёгкого общения с коллегами
• Просмотра почты и сообщений
• Мелких организационных дел

**⚡ 14:00 - 17:00 | Вторая волна**
После обеда энергия вернётся, хотя и не в полном объёме. Это время для задач средней сложности – не самых важных, но требующих внимания.

Хорошо получается:
• Рутинная работа с документами
• Созвоны и планёрки
• Доработка начатого утром
• Текущие проекты

Если чувствуете сильную усталость – не игнорируйте. Лучше сделать паузу сейчас, чем потом весь вечер мучиться с головной болью.

**👥 17:00 - 20:00 | Социальное время**
Рабочий день близится к концу, а это значит – пора переключиться. Мозг уже не так хорош в аналитике, зато отлично работает в общении.

Это время для:
• Завершения рабочих дел
• Общения с друзьями и близкими
• Лёгкого спорта или прогулки
• Домашних дел
• Хобби и развлечений

Старайтесь не брать работу на дом. Мозгу нужен отдых, иначе завтра будете соображать хуже.

**🌙 20:00 - 23:00 | Вечернее затишье**
Организм готовится ко сну. Энергия на нуле, концентрация никакая. Это время для спокойного отдыха, а не для подвигов.

Что можно:
• Смотреть фильмы или сериалы
• Читать книги
• Общаться с близкими
• Планировать завтрашний день
• Готовиться ко сну

Чего нельзя:
• Работать над важными проектами
• Принимать серьёзные решения
• Ссориться с близкими (всё покажется хуже, чем есть)
• Объедаться перед сном

**😴 23:00 - 06:00 | Ночь**
Спите. Серьёзно, просто спите. Никакие ночные авралы не стоят того, чтобы жертвовать сном. Утром будете чувствовать себя отвратительно, и весь следующий день пойдёт наперекосяк.

Если не можете уснуть – не лежите в кровати с телефоном. Лучше встаньте, выпейте воды, почитайте скучную книгу. Организм сам захочет спать через 15-20 минут.""",

    "facts": """🛰 **Положение планет и что это значит**

Сегодня планеты выстроились в такую конфигурацию, которая влияет на наше поведение и самочувствие. Разберёмся, что к чему.

☀️ **Солнце**
Находится в активной фазе. Это значит, что у вас будет достаточно жизненной энергии для решения задач. Не чувствуете упадка сил с утра – это работа Солнца. Используйте эту энергию, пока она есть.

**Практически это означает:**
• Хорошая работоспособность
• Желание быть на виду
• Уверенность в себе
• Лёгкость в принятии решений

Но будьте осторожны с самоуверенностью. Солнце иногда даёт ощущение, что вы можете всё, и это ведёт к переоценке своих сил.

🌙 **Луна**
Сегодня Луна влияет на эмоциональный фон. Чувства будут обострены, реакции – более яркими. Вы можете заметить, что реагируете эмоциональнее, чем обычно.

Что с этим делать:
• Не принимайте важных решений на эмоциях
• Дайте себе время остыть, если что-то вывело из себя
• Прислушивайтесь к интуиции – сегодня она работает хорошо
• Будьте мягче с окружающими – они тоже под влиянием

🗣 **Меркурий**
Отвечает за общение и мышление. Сегодня в хорошем положении, так что с коммуникацией проблем не будет. Слова будут находиться легко, мысли – формулироваться чётко.

Используйте это для:
• Важных разговоров
• Презентаций и выступлений
• Написания текстов
• Обучения чему-то новому

Только не перебарщивайте с разговорами. Меркурий иногда даёт словоохотливость, и можно наболтать лишнего.

💞 **Венера**
Планета отношений и красоты. Сегодня в гармоничном положении, что благоприятно для личной жизни и творчества. Если давно хотели признаться в чувствах или помириться после ссоры – сегодня хороший день.

Также Венера влияет на:
• Желание выглядеть хорошо
• Тягу к красивым вещам
• Творческие порывы
• Денежные вопросы (в положительном ключе)

🔥 **Марс**
Планета действия и энергии. Сегодня даёт напористость и желание действовать. Вы будете чувствовать, что можете горы свернуть. Это хорошо для работы, но плохо для конфликтов.

Как использовать энергию Марса:
• Браться за сложные задачи
• Заниматься спортом
• Защищать свои интересы
• Воплощать планы в жизнь

**Чего избегать:**
• Агрессии и конфликтов
• Импульсивных решений
• Рискованных действий

🎁 **Юпитер**
Планета роста и расширения. В хорошем положении приносит удачу и оптимизм. Сегодня на вашей стороне, так что не бойтесь пробовать новое.

Юпитер помогает в:
• Обучении и развитии
• Деловых переговорах
• Путешествиях (даже коротких)
• Знакомствах с новыми людьми

⏳ **Сатурн**
Планета дисциплины и структуры. Напоминает, что без труда не вытащишь и рыбку из пруда. Если будете лениться – Сатурн обязательно это заметит и подкинет проблем.

Что требует Сатурн:
• Ответственного подхода
• Выполнения обязательств
• Терпения и настойчивости
• Уважения к правилам

**🌌 Общий астрологический фон**
Планеты сегодня настроены в целом дружелюбно. Нет серьёзных напряжённых аспектов, которые бы создавали проблемы. Это значит, что день пройдёт ровно, если вы сами не будете создавать себе сложности.

Ретроградных планет нет – движение вперёд не затруднено. Можно спокойно начинать новые дела, заключать договоры, строить планы.

**💡 Практический вывод**
Используйте энергию планет себе во благо. Активность – в дело, эмоции – под контроль, коммуникацию – для решения вопросов. И помните: планеты дают тенденции, а не приговоры. Многое зависит от ваших собственных действий.""",

    "map": """📅 **Подробный план дня**

Давайте разложим день по полочкам и посмотрим, в какое время что лучше делать.

**🌅 УТРО: 06:00 - 12:00**

**⏰ 06:00 - 07:00 | Подъём и настройка**
Не спешите вскакивать с кровати. Дайте организму проснуться постепенно. Пять минут полежите, потянитесь, только потом вставайте.

**Что делать:**
• Выпить стакан воды (организм обезвожен после сна)
• Принять душ (лучше контрастный, но не обязательно)
• Позавтракать нормально, не на бегу
• Просмотреть план дня

**🍳 07:00 - 09:00 | Сборы и завтрак**
Спокойное утро без суеты. Оденьтесь во что-то удобное и подходящее случаю. Если работаете дома – всё равно оденьтесь, не сидите в пижаме.

По дороге на работу:
- Можно слушать музыку или подкасты
- Можно просто думать о своём
- Но не читайте новости – только испортите настроение

**💼 09:00 - 12:00 | Главные дела**
Золотое время. Мозг свеж, энергия на пике, отвлекающих факторов минимум. Беритесь за то, что давно откладывали.

Приоритеты:
1. Самая важная задача дня (та, которую нельзя не сделать)
2. Срочные вопросы, которые ждут вашего решения
3. Сложная работа, требующая концентрации

Не делайте:
Не читайте почту каждые пять минут
Не отвлекайтесь на соцсети
Не соглашайтесь на незапланированные встречи
Не берите много мелких задач

**☀️ ДЕНЬ: 12:00 - 18:00**

**🍽 12:00 - 13:00 | Обед**
Обязательная пауза. Даже если кажется, что некогда – найдите полчаса.

Идеальный обед:
- Нормальная еда, не фастфуд
Не за компьютером, а в столовой/кафе
- С приятными людьми или в одиночестве
- Без обсуждения работы

После еды:
- Пройдитесь 10-15 минут
- Проветрите помещение
- Выпейте воды или чая

**⚡ 13:00 - 15:00 | Вторая рабочая сессия**
Энергии меньше, чем утром, но ещё достаточно для работы. Время для задач средней важности.

Чем заняться:
- Доделать то, что начали утром
📅 Провести запланированные встречи
- Обработать почту и сообщения
✅ Сделать звонки, которые откладывали

Если устали – не насилуйте себя. Лучше переключитесь на что-то механическое: разобрать документы, навести порядок на столе, обновить списки задач.

**🎯 15:00 - 18:00 | Завершающий рывок**
Последние рабочие часы. Используйте их, чтобы закончить дела и подготовиться к завтрашнему дню.

План действий:
✅ Завершить все начатые задачи (хотя бы до промежуточного результата)
- Ответить на важные сообщения
- Составить список дел на завтра
- Привести рабочее место в порядок

К 18:00 постарайтесь закончить с работой. Задачи, которые не сделали, перенесите на завтра. Не пытайтесь объять необъятное.

**🌙 ВЕЧЕР: 18:00 - 23:00**

**🚗 18:00 - 19:00 | Дорога домой**
Время оставить работу позади. По дороге домой дайте мозгу отдохнуть.

Что помогает переключиться:
- Музыка, которая нравится
- Звонок близкому человеку
- Прогулка пешком (хотя бы часть пути)
- Просто тишина и свои мысли

**🏠 19:00 - 21:00 | Личное время**
Ваши часы. Делайте то, что нравится, а не то, что «надо».

**Варианты:**
- Встреча с друзьями
- Спорт или прогулка
- Хобби
- Домашние дела (если они в радость)
- Время с семьёй
- Ничегонеделание (это тоже важно)

Только не работайте. Мозгу нужен отдых, иначе завтра будете как выжатый лимон.

**🌙 21:00 - 23:00 | Подготовка ко сну**
Организм готовится к отдыху. Помогите ему.

**Что делать:**
- Лёгкий ужин (за 2-3 часа до сна)
- Душ или ванна
- Приглушить свет
- Отложить телефон
- Почитать книгу
- Подготовить вещи на завтра

Чего не делать:
- Смотреть новости (испортите сон)
- Сидеть в соцсетях (затянет)
- Пить кофе или энергетики
- Заниматься активным спортом
- Решать проблемы (они подождут)

**😴 НОЧЬ: 23:00 - 06:00**

Сон. Полноценный, качественный сон. Не меньше 7 часов, лучше 8. Всё остальное может подождать.""",

    "career": """💼 **Работа и карьера**

Сегодня на работе всё будет зависеть от того, насколько грамотно вы распределите силы и не наделаете глупостей.

**Общая ситуация**
День рабочий, продуктивный, но без особых прорывов. Не ждите, что вас внезапно повысят или дадут бонус. Зато можно спокойно делать свои дела и закрывать накопившиеся задачи.

Начальство сегодня будет в нормальном расположении духа. Не придирчивое, но и не щедрое на похвалы. Просто делайте работу хорошо, и проблем не будет.

**Что делать**

**🌄 С утра**
Займитесь самыми важными задачами. У вас сейчас максимум энергии и концентрации – используйте это. Закройте то, что давно висит, или продвиньтесь в сложном проекте.

Если есть встреча или презентация – лучше назначить на утро. Вы будете убедительны и собраны. 🌆 После обеда эффект будет слабее.

**⏳ В течение дня**
Не распыляйтесь. Лучше сделать три важных дела хорошо, чем десять мелких кое-как. Отключите уведомления, закройте соцсети, сосредоточьтесь.

Если коллеги отвлекают – вежливо, но твёрдо скажите, что заняты. Можно пообещать вернуться к разговору позже, но сейчас – работа.

**🌙 К вечеру**
Подведите итоги дня. Что сделано, что осталось, что перенести на завтра. Не пытайтесь доделать всё сегодня – это путь к выгоранию.

Приведите рабочее место в порядок. Завтра будет легче начать, если сегодня закончите правильно.

**⚠️ Чего избегать**

**Конфликтов**
Сегодня не лучший день для выяснения отношений. Если кто-то вывел из себя – сделайте глубокий вдох и отложите разговор. На эмоциях наговорите лишнего.

Особенно осторожно с начальством. Даже если правы – подумайте, стоит ли спорить именно сейчас.

**Обещаний**
Не соглашайтесь на задачи, в которых не уверены. Сегодня легко переоценить свои силы и наобещать лишнего. Потом придётся оправдываться или работать сверхурочно.

Если просят о чём-то срочном – не говорите сразу «да». Попросите время подумать, оцените свои возможности, и только потом отвечайте.

**Новых проектов**
Не лучшее время для старта чего-то масштабного. Энергии хватит на текущие дела, но на новое начинание может не остаться сил.

Если предлагают новый проект – не отказывайтесь, но и не хватайтесь сразу. Попросите время изучить вопрос, обсудить детали, подумать.

**Возможности дня**

**Переговоры**
Если нужно о чём-то договориться – сегодня хороший день. Вы сможете чётко формулировать мысли и убедительно аргументировать. Только не давите – действуйте мягко.

**Обучение**
Хорошо идёт освоение нового. Если давно хотели разобраться в какой-то программе или методике – самое время. Мозг работает хорошо, информация усваивается легко.

**Завершение**
Отличный день для того, чтобы закрыть накопившиеся долги. Доделать отчёты, завершить проекты, разобрать завалы. Будет чувство удовлетворения от проделанной работы.

**Советы для разных ситуаций**

**Если работаете в офисе:**
- Приходите вовремя, не опаздывайте
- Одевайтесь соответственно дресс-коду
- Делайте короткие перерывы каждый час
Не ешьте за рабочим столом

**💻 Если на удалёнке:**
- Оденьтесь, как будто идёте на работу (это настраивает)
- Организуйте нормальное рабочее место
Не отвлекайтесь на домашние дела
- Чётко определите конец рабочего дня

**🔍 Если ищете работу:**
- Хороший день для рассылки резюме
- Отклики лучше отправлять утром
- На собеседование идите с позитивным настроем
Не соглашайтесь на первое попавшееся предложение

**🤔 Если думаете об увольнении:**
Не принимайте решения сегодня
- Взвесьте все за и против
- Поговорите с близкими
- Подумайте ещё неделю

**✅ Итог по работе**
Стабильный рабочий день без особых сюрпризов. Если будете действовать методично и не распыляться – успеете многое. Главное – не переоценивать свои силы и не обещать лишнего.""",

    "love": """❤️ **Любовь и отношения**

День спокойный, без драм. Время для укрепления отношений и решения накопившихся вопросов.

**💖 Для тех, кто в отношениях**

**🌅 Утро и день:** Вы оба будете заняты. Это нормально. Напишите доброе сообщение, позвоните в обед.

**🌙 Вечер:** Приготовьте ужин вместе, посмотрите фильм или просто поговорите о дне. Главное – реально быть в контакте, а не в телефонах.

**💬 Разговоры:** Если есть недопонимания – обсудите спокойно. Говорите о чувствах («Я чувствую...»), избегайте обвинений («Ты опять...»). Не поднимайте старые обиды.

**⚠️ Чего избегать:** Не сравнивайте партнёра с другими. Не ультиматумайте («Или так, или я ухожу»).

**🔍 Для тех, кто в поиске**

**✨ Знакомства:** День благоприятный для новых встреч, но без бурной романтики. Отношения строятся постепенно. Ищите в привычных местах, через друзей, на мероприятиях.

**😊 Как вести себя:** Будьте собой. Проявляйте интерес, но не навязывайтесь. Не ждите мгновенной химии – крепкие отношения часто начинаются с дружбы.

**🚫 Чего не делать:**
• Не соглашайтесь на отношения из одиночества
• Не игнорируйте красные флаги
• Не торопитесь с серьёзными шагами (съехаться, жениться)

**💔 Для тех, кто недавно расстался**

Сегодня спокойно. Займитесь делами, встретьтесь с друзьями, сделайте что-то для себя. Не пишите бывшему, не листайте соцсети.

**💡 Главное:** Любовь – это работа, компромиссы, терпение. Цените то, что есть. Отношения – про двоих, ищите баланс.""",

    "health": """🌿 **Здоровье и самочувствие**

Физическое состояние стабильное, но требует внимания. Энергии достаточно для обычных дел, но не для подвигов.

**💪 Общее состояние:** Если планируете тренировку – начните с малого. Хронические проблемы могут напомнить о себе – не игнорируйте.

**😴 Сон:** Лягте до полуночи, спите 7-8 часов. Проветривайте спальню, уберите телефон за час до сна. Если не засыпаете – встаньте на 15 минут.

**🍽 Питание:** Завтракайте обязательно. Ешьте 3-4 раза, небольшими порциями, медленно.

**🥗 Что съесть:** Овощи, фрукты (2-3 в день), каши, нежирное мясо, рыбу, яйца, кисломолочное.
**🚫 Чего избежать:** Жирное, жареное, сладкое, фастфуд, газировку, алкоголь, острое.

**💧 Вода:** Пейте 1,5-2 литра маленькими порциями.

**🏃 Активность**

**✅ Подойдёт:** Прогулка, йога, стретчинг, лёгкая зарядка, плавание.
**⛔ Не стоит:** Тяжёлые тренировки, длинные пробежки, экстрим, новые виды спорта.

Если нет времени – разминайтесь каждый час.

**🧘 Стресс:** Мелкие раздражители могут накапливаться. Делайте перерывы, дышите глубоко, не держите эмоции. Не срывайтесь на близких, не заедайте стресс.

**💊 Хронические заболевания:** Принимайте лекарства по расписанию, следите за симптомами. 💫 Может быть тяжесть после еды – не переедайте.

**🌸 Женское здоровье:** Критические дни – больше отдыхайте, грейте живот, при болях – обезболивающее.

**💪 Мужское здоровье:** Не перегружайтесь, следите за давлением.

**⚠️ Внимание:** Голова может болеть от усталости – отдыхайте. Спина – следите за осанкой. Ноги к вечеру устают – полежите с поднятыми ногами.

**🌟 Важно:** Не игнорируйте боль, не занимайтесь самолечением, не пропускайте лекарства. Если что-то беспокоит – запишитесь к врачу.""",

    "projects": """📚 **Проекты, дела и творчество**

День хороший для продвижения текущих проектов. Не для старта, а для доведения до ума начатого.

**💼 Текущие проекты**

Энергии достаточно, голова работает. **📊 Анализ:** Оцените ситуацию – что сделано, что блокирует, какие ресурсы нужны, реальны ли сроки.

**📋 Приоритизация:** Выберите 2-3 важных задачи. Выбирайте по срочности, важности, сложности.

**⚡ Выполнение:** Работайте блоками 50 минут + 10 перерыв. Отключите уведомления, уберите телефон.

**🔧 Проблемы:** Если застряли – разбейте задачу, спросите совета, погуглите, отложите или делегируйте.

**💡 Новые идеи**

Могут приходить интересные мысли. Запишите подробно, оцените осуществимость, обсудите, отложите на неделю. Если через неделю идея хороша – начинайте.

**🎨 Творчество**

День средний. **✍️ Пишете:** Работайте по методу «первый черновик» – пишите не останавливаясь, редактировать потом.

**🎨 Рисуете:** Начните со скетчей, не прорисовывайте детали сразу.

**🛠 Делаете руками:** Подготовьте материалы заранее, обеспечьте удобное место.

**🏠 Домашние проекты**

**🔨 Ремонт:** Мелкий – да. Крупный – не стоит.
**🧹 Уборка:** Выберите одну зону.
**👨‍🍳 Готовка:** Можно посложнее, но без перфекционизма.

**📚 Обучение:** Начните с малого – час на обзор темы, первый урок курса, первая глава. 20 минут практики лучше 2 часов теории.

**⚠️ Ошибки:** Перфекционизм (лучше закончить), прокрастинация (начните с простого), многозадачность (делайте одно), отсутствие плана (10 минут планирования = час работы).

**✅ ✨ Итог:** Планируйте, приоритизируйте, фокусируйтесь. Лучше одно дело хорошо, чем десять кое-как."""
}

TEXTS_EN = {
    "overview": """🔮 **Overall forecast for today**

Today is busy but controllable as long as you anchor yourself with a short priority list instead of juggling everything at once.

**🌅 Morning momentum**
Energy peaks before noon. Schedule negotiations, decisions and presentations early while your thoughts are sharp and your voice sounds confident. Expect small technical hiccups—slow Wi-Fi, files that refuse to open—so pad each meeting with fifteen spare minutes.

**🌆 Afternoon pacing**
Right after lunch the tempo dips. Rather than force yourself through complex tasks, switch to maintenance work: tidy your inbox, update trackers, clear documentation. This is also the perfect window to tie up loose ends you have ignored for weeks.

**🌙 Evening wind down**
By late afternoon you will crave comfort. A short walk, a chat with a friend or thirty minutes of a hobby will refill your battery. Give yourself permission to unplug.

**⚠️ Watch out for**
- Promising more than you can deliver
- Snapping at relatives or teammates because “it was obvious”
- Impulsive purchases or drastic decisions
- Eating heavy food late at night

**✅ What helps**
- Closing anything already in progress
- Talking to people who share your wavelength
- Light movement instead of heroic training sessions
- Planning tomorrow before you log off

**✨ Bottom line**
No fireworks, but steady progress. If you move methodically and refuse to rush, you will end the day with the calm satisfaction of someone who kept the ship on course.""",

    "tone": """🜁 **Mood and energy of the day**

The emotional climate is steady but requires conscious pacing.

**🌄 Early hours**
Getting up feels light, though you may need thirty quiet minutes with coffee or tea to fully arrive. Once you start moving, determination kicks in and you will want to tackle real work.

**🍽 Midday dip**
Around lunchtime the body demands a pause. Don’t fight it—eat properly, stretch, talk about something pleasant. Your inner critic gets louder at this time, so write observations down instead of critiquing colleagues in the moment.

**🌆 Evening softness**
By dusk a pleasant tiredness appears. Choose low-key rituals: a series, casual chat, crafting dinner. Avoid booking demanding events—you deserve to soften the edges.

**🧘 Emotional hygiene**
- Start the day with a micro-ritual that makes you smile
- Vent quickly but kindly when something bothers you
- Celebrate tiny wins; they keep motivation steady
- Park work thoughts in a notebook before bed

If an energy crash hits, forget the extra espresso. Stand up, breathe, look out the window and move your body for five minutes. The mind will follow.""",

    "rhythm": """🌙 **Rhythm of the day**

Use the natural waves of the day to plan smart.

**🌅 06:00–09:00 | Wake-up flow**
Let the body stretch into the day. Eat breakfast without your phone and sketch a to-do list by priority.

**⚡ 09:00–12:00 | Prime productivity**
Deep focus, analytical thinking and bold decisions belong here. Keep meetings short, batch creative work, ignore pings.

**🥗 12:00–14:00 | Lunch slowdown**
Digestion takes over. Eat real food, walk, clear easy emails and capture ideas for later.

**📎 14:00–17:00 | Second wave**
Good for maintenance: documentation, follow-up calls, finishing what you began in the morning. Insert micro-breaks to stay sharp.

**🤝 17:00–20:00 | Social window**
Wrap up, talk to people you care about, move your body gently. Avoid taking work home.

**🌌 20:00–23:00 | Soft landing**
Dim the lights, prep for tomorrow, watch or read something soothing.

**💤 23:00–06:00 | Sleep**
Quality rest beats any late-night sprint. If you cannot sleep, get up, sip water and read a dull page until sleep returns.""",

    "facts": """🛰 **Planets and what they whisper**

**☀️ Sun**
Vitality is high, so leadership chores feel natural. Just watch the ego; confidence can slip into stubbornness.

**🌑 Moon**
Feelings sit closer to the surface. Allow them, but wait before making declarations. Intuition is sharp if you listen.

**🗣 Mercury**
Communication flows smoothly. Use it for presentations, writing, studying or finally explaining an idea to the team.

**💞 Venus**
Relationships and aesthetics get a tender boost. Upgrade your look, curate your space or schedule a gentle date night.

**🔥 Mars**
Mars lends courage. Channel the drive into workouts or brave tasks, but defuse conflict as soon as sparks appear.

**🎁 Jupiter**
The planet of growth supports experiments, networking and travel plans. Say yes to one new opportunity today.

**⏳ Saturn**
Saturn still demands discipline: keep promises, work through the checklist, respect limits.

**✨ Practical takeaway**
Planets open doors, but you still turn the handles. Combine initiative with patience and the sky feels friendly.""",

    "map": """📅 **Detailed day map**

Break the day into intentional blocks.

**🌄 06:00–07:00 | Ease into motion**
Hydrate, stretch, open curtains, review the plan.

**🚆 07:00–09:00 | Commute & prep**
Dress with intention, listen to something that lifts you, avoid doomscrolling.

**🏹 09:00–12:00 | Core mission**
Attack the most important task, then two supporting ones. Silence notifications and protect this window.

**🍲 12:00–13:00 | Real lunch**
Step away from the desk, eat slowly, breathe fresh air.

**🛠 13:00–15:00 | Maintenance loop**
Process mail, do follow-ups, hold planned calls, tidy digital spaces.

**✅ 15:00–18:00 | Closing loop**
Finish what’s open, document progress, prep tomorrow’s checklist, leave the workspace neat.

**🚶 18:00–19:00 | Transition**
Move, call someone nice, or walk home without a podcast for once.

**💛 19:00–21:00 | Personal prime time**
Friends, hobbies, family rituals, batch cooking—anything that feeds you.

**🌙 21:00–23:00 | Pre-sleep ritual**
Dim lights, light stretching, skincare, reading, gratitude list.

**💤 23:00 onward | Sleep**
Seven to eight hours make tomorrow easier.""",

    "career": """💼 **Work & career**

**📊 Big picture**
A steady, productive day if you pace yourself. No sudden promotions, but plenty of room to close loops and prove reliability.

**🌅 Morning strategy**
Use the sharpest hours for complex reports, client talks or anything requiring authority. Block your calendar and be the one who comes prepared.

**🕓 During the day**
Limit multitasking. Finish three essential items well instead of ten half-done chores. Politely tell chatty coworkers you’ll rejoin later.

**🌇 Evening wrap**
Audit what you accomplished, log handoffs, clean your desk and set a title for tomorrow’s agenda. Ending cleanly saves energy.

**⛔ Avoid**
- Emotional debates with management
- Agreeing to tasks you cannot finish this week
- Launching massive new initiatives without groundwork

**🚀 Opportunities**
- Negotiations benefit from today’s calm tone
- Learning a tool, framework or template sticks better than usual
- Clearing backlog files earns instant goodwill

**👥 Scenarios**
Office workers: arrive on time, take micro-breaks, skip lunch at the keyboard.
Remote teams: dress for work, define an end-of-day alarm, keep boundaries with household chores.
Job seekers: great day to send applications and rehearse interviews.
Thinking about resigning? Give yourself another week; today is for clarity, not drastic steps.

**✅ Verdict**
Consistency beats heroics. Deliver what you promised and your reputation quietly grows.""",

    "love": """❤️ **Love & relationships**

**💍 If you are in a relationship**
Morning and afternoon will be busy for both of you, so stay connected with short, kind messages. In the evening plan a calm shared ritual—cook, watch, walk, talk. Show interest rather than overwhelm them with constant attention.

Use the quiet night hours to discuss misunderstandings in an “I feel” format, not accusations. Listen first, respond second.

**🌟 If you are single**
Today favors genuine conversations over dramatic sparks. Meet people through work, hobbies or mutual friends. Ask questions, listen, share a glimpse of yourself. Chemistry may start as friendly curiosity—and that’s okay.

**🩹 If you’re healing from a breakup**
Emotional waves stay moderate. Fill the schedule with meaningful tasks, supportive people and self-care. Avoid texting your ex or stalking feeds; give yourself space to rebuild.

**⚠️ Red flags to avoid**
- Comparing your partner to others
- Ultimatums spoken in anger
- Saying yes to dates just to fill silence
- Ignoring your own boundaries

**💖 Gentle reminders**
Love grows in daily gestures: checking in, cheering on, being honest. If a relationship brings chronic pain, examine it with clear eyes—love should add light, not drain it.""",

    "health": """🌿 **Health & wellbeing**

**🧬 Overall state**
Energy is adequate for normal duties but limited for extreme challenges. Respect your limits and pay attention to recurring aches.

**😴 Sleep**
Recent nights may have been choppy. Aim for an earlier lights-out, fresh air, warm shower and offline time to reset.

**🍽 Nutrition**
Eat on schedule and mind portion sizes. Favor warm, simple meals; keep caffeine before 16:00 and skip late-night snacks.

**🏃 Movement**
Choose moderate walks, stretching, yoga or swimming. If you sit all day, stand up every hour and roll your shoulders.

**🧠 Stress signals**
Tight shoulders, headaches, irritability or chest pressure mean you need a pause. Breathe deeply, drink water, change scenery for five minutes.

**🔍 Pay attention to**
- Head heaviness from eye strain: follow the 20-20-20 rule
- Lower back or neck tension: adjust your chair
- Heavier legs at night: elevate them for a moment
- Digestion: reduce fried food and eat slowly

**🚫 Please avoid**
Skipping prescribed meds, self-medicating with random pills, extreme diets or sudden high-intensity workouts.

**✅ Helpful rituals**
Consistent schedule, sunlight, hydrating, taking vitamins if your doctor prescribed them, short breaks during work, finishing the day with a calming routine.

Your body is your project with no replacement. Treat it like a collaborator.""",

    "projects": """📚 **Projects, tasks & creativity**

**🧭 Current work**
Great conditions for pushing ongoing initiatives forward. Before you dive in, map what is done, what is blocked and which resources you need.

**🎯 Priorities**
Pick the top two or three tasks using urgency, impact and dependencies as filters. Focused blocks of 50 minutes plus short breaks beat scattered multitasking.

**🧱 When you hit a wall**
Split the problem into micro-steps, ask a colleague, research how others solved it or park it for an hour. Sometimes the best progress is stepping back.

**💡 New ideas**
Capture spontaneous flashes in detail, evaluate feasibility, estimate effort, discuss with a trusted person and revisit in a few days before committing.

**🎨 Creative work**
Draft first, polish later. Whether you write, code or design, let a rough version exist before editing. Sketch widely, experiment and resist perfectionism.

**🏠 Home and personal projects**
Handle one zone at a time: fix a shelf, reorganize a drawer, cook a batch meal. Finish something tangible and celebrate.

**📘 Learning & growth**
Start tiny: watch one lesson, read one chapter, practice for twenty minutes. Immediate application cements the skill.

**⚠️ Pitfalls**
Perfectionism, procrastination, juggling five goals at once and working without a plan. Ten minutes of planning often saves an hour.

**✅ Takeaway**
Progress favors the consistent. Finish what you start, document what you learn and enjoy seeing momentum return."""
}

TEXTS_ES = {
    "overview": """🔮 **Pronóstico general de hoy**

El día viene cargado pero se mantiene bajo control si arrancas con una lista breve de prioridades en lugar de querer hacerlo todo.

**🌅 Impulso matutino**
La energía alcanza su punto máximo antes del mediodía. Agenda negociaciones, presentaciones y decisiones importantes temprano mientras tu mente está nítida. Habrá pequeños contratiempos técnicos, así que añade quince minutos extra a cada reunión.

**🌆 Ritmo vespertino**
Después de comer el cuerpo reduce la marcha. Cambia tareas complejas por mantenimiento: limpiar la bandeja, actualizar tableros, archivar documentos. También es una franja perfecta para cerrar pendientes que llevan semanas esperando.

**🌙 Cierre tranquilo**
Al final de la tarde necesitarás confort. Pasea, llama a alguien querido o regálate media hora de hobby. Permítete desconectar.

**⚠️ Evita**
- Prometer más de lo que puedes cumplir
- Hablar con tono tajante a familia o equipo
- Compras impulsivas o decisiones drásticas
- Cenas pesadas justo antes de dormir

**✅ Ayuda**
- Terminar lo que ya está empezado
- Conversar con personas en tu misma sintonía
- Movimiento suave en vez de entrenamientos épicos
- Planificar mañana antes de apagar

**✨ Conclusión**
No habrá fuegos artificiales, pero sí avance estable. Si trabajas con método y sin prisas, cerrarás el día con la calma de quien mantuvo el rumbo.""",

    "tone": """🜁 **Ánimo y energía del día**

El clima emocional es estable, pero requiere ritmo consciente.

**🌄 Primeras horas**
Despertar será ligero si te regalas treinta minutos tranquilos con café o té. Una vez en marcha querrás entrar de lleno en el trabajo real.

**🍽 Pausa del mediodía**
Cerca de la comida el cuerpo pide descanso. Come con calma, estírate y habla de algo agradable. El crítico interior se activa; anota observaciones en lugar de corregir a otros al instante.

**🌆 Tarde suave**
Al anochecer aparece un cansancio agradable. Elige rituales sencillos: serie, charla relajada, preparar la cena. Evita compromisos exigentes.

**🧘 Higiene emocional**
- Inicia el día con un gesto que te alegre
- Ventila lo que molesta sin atacar
- Celebra los micrologros
- Deja los pensamientos de trabajo en una libreta antes de dormir

Si llega un bajón, olvida el espresso extra. Ponte de pie, respira, mira por la ventana y muévete cinco minutos; la mente te seguirá.""",

    "rhythm": """🌙 **Ritmo del día**

Usa las olas naturales del día para organizarte.

**🌅 06:00–09:00 | Despegue**
Despierta sin prisa, desayuna sin móvil y haz una lista corta por prioridades.

**⚡ 09:00–12:00 | Máxima productividad**
Concentración profunda y decisiones firmes. Reuniones breves, creatividad en bloque, notificaciones en silencio.

**🥗 12:00–14:00 | Bajada del almuerzo**
Come en serio, camina, responde correos simples y captura ideas.

**📎 14:00–17:00 | Segunda ola**
Buen momento para mantenimiento: documentación, llamadas, cerrar lo iniciado. Haz micro descansos.

**🤝 17:00–20:00 | Ventana social**
Termina el día laboral, habla con tus personas, muévete suave.

**🌌 20:00–23:00 | Aterrizaje**
Baja las luces, prepara mañana, consume contenido ligero.

**💤 23:00–06:00 | Sueño**
Dormir bien vale más que cualquier sprint nocturno. Si no concilias, levántate, bebe agua y lee algo aburrido hasta que vuelva el sueño.""",

    "facts": """🛰 **Planetas y lo que susurran**

**☀️ Sol**
Aporta vitalidad y liderazgo natural. Vigila que la seguridad no se convierta en terquedad.

**🌑 Luna**
Las emociones están a flor de piel. Permítelas, pero espera antes de tomar decisiones. La intuición está afinada.

**🗣 Mercurio**
La comunicación fluye. Úsalo para presentaciones, textos o estudiar algo nuevo.

**💞 Venus**
Relaciones y estética reciben un impulso amable. Renueva tu estilo, decora un rincón o agenda una cita tranquila.

**🔥 Marte**
Entrega coraje. Dirige la fuerza hacia el gimnasio o tareas valientes, pero corta discusiones antes de que estallen.

**🎁 Júpiter**
Favorece los experimentos, el networking y cualquier plan de expansión. Di que sí a una oportunidad nueva.

**⏳ Saturno**
Exige disciplina: cumplir promesas, respetar procesos, mantener límites.

**✨ Conclusión práctica**
Los planetas abren puertas, pero tú decides cruzarlas. Combina iniciativa con paciencia y el cielo coopera.""",

    "map": """📅 **Mapa detallado del día**

Divide el día en bloques intencionales.

**🌄 06:00–07:00 | Arranque suave**
Agua, estiramientos, revisar el plan.

**🚆 07:00–09:00 | Traslado y preparación**
Vístete con intención, escucha algo que motive, evita noticias densas.

**🏹 09:00–12:00 | Núcleo**
Ataca la tarea más importante y dos apoyos. Notificaciones apagadas.

**🍲 12:00–13:00 | Almuerzo real**
Aléjate del escritorio, come lento, respira aire fresco.

**🛠 13:00–15:00 | Mantenimiento**
Procesa correo, haz seguimientos, llamadas planificadas, orden digital.

**✅ 15:00–18:00 | Cierre**
Concluye pendientes, documenta avances, prepara la lista de mañana, deja el espacio ordenado.

**🚶 18:00–19:00 | Transición**
Camina, llama a alguien querido, deja que la mente cambie de canal.

**💛 19:00–21:00 | Tiempo personal**
Amigos, familia, hobbies, batch cooking: lo que te nutra.

**🌙 21:00–23:00 | Pre-sueño**
Luz tenue, estiramientos, lectura, agradecimientos.

**💤 23:00 en adelante | Dormir**
Siete u ocho horas hacen que mañana sea más ligero.""",

    "career": """💼 **Trabajo y carrera**

**📊 Panorama**
Día estable y productivo si dosificas la energía. No habrá golpes de suerte, pero sí terreno para cerrar temas y demostrar fiabilidad.

**🌅 Mañana estratégica**
Usa las horas más claras para informes complejos, reuniones clave o presentaciones. Bloquea tu agenda y llega con datos.

**🕓 Durante el día**
Menos multitarea, más profundidad. Termina tres cosas esenciales en vez de diez a medias. Explica con amabilidad que ahora necesitas enfocarte.

**🌇 Final**
Revisa lo logrado, registra pendientes, deja el escritorio limpio y escribe un título para la agenda de mañana.

**⛔ Evita**
- Debatir a la defensiva con jefes
- Decir que sí a tareas imposibles
- Lanzar proyectos gigantes sin preparación

**🚀 Oportunidades**
- Negociaciones con tono calmo
- Aprender una herramienta o plantilla
- Vaciar el backlog y ganar puntos al instante

**👥 Escenarios**
Oficina: puntualidad, micro pausas, nada de comer sobre el teclado.
Remoto: vístete para trabajar, pon alarma de cierre, delimita la casa.
En búsqueda: buen día para enviar CV y practicar entrevistas.
Pensando renunciar: evalúa otra semana; hoy toca claridad, no decisiones drásticas.

**✅ Veredicto**
La consistencia pesa más que el heroísmo. Entrega lo prometido y tu reputación crece en silencio.""",

    "love": """❤️ **Amor y relaciones**

**💍 Si tienes pareja**
Mañana y tarde estarán ocupados para ambos, así que mantén el vínculo con mensajes breves y amables. Por la noche, organicen un ritual tranquilo: cocinar, caminar, ver algo. Interés genuino sin invadir.

Usa la calma nocturna para hablar de malentendidos con frases de “yo siento” y oídos abiertos.

**🌟 Si estás soltero**
El día favorece conversaciones sinceras más que chispas dramáticas. Conoce gente a través del trabajo, hobbies o amigos. Pregunta, escucha y comparte. La química puede iniciar como curiosidad amistosa.

**🩹 Si estás sanando**
Las olas emocionales se mantienen moderadas. Llena la agenda con tareas significativas, compañía segura y autocuidado. Nada de escribir al ex ni revisar sus redes.

**⚠️ Evita**
- Comparar a tu pareja con otras personas
- Lanzar ultimátums
- Aceptar citas por miedo a estar solo
- Ignorar tus propios límites

**💖 Recuerda**
El amor crece en gestos diarios: preguntar, apoyar, ser honesto. Si una relación duele más de lo que nutre, mírala de frente; el amor debe sumar luz.""",

    "health": """🌿 **Salud y bienestar**

**🧬 Estado general**
Energía suficiente para lo cotidiano, limitada para hazañas. Respeta tus límites y escucha cualquier molestia recurrente.

**😴 Sueño**
Puede haber habido noches entrecortadas. Hoy conviene dormir antes, ventilar la habitación, ducha tibia y apagar pantallas.

**🍽 Alimentación**
Comidas a horario y porciones moderadas. Platos sencillos y tibios, cafeína antes de las 16:00, nada pesado a medianoche.

**🏃 Movimiento**
Camina, estira, haz yoga o nada. Si pasas muchas horas sentado, levántate cada hora y mueve el cuello.

**🧠 Señales de estrés**
Hombros tensos, dolor de cabeza, irritabilidad o presión en el pecho. Pausa, respira hondo, bebe agua y cambia de ambiente cinco minutos.

**🔍 Vigila**
- Vista cansada: regla 20-20-20
- Espalda y cuello: ajusta silla y postura
- Piernas pesadas: eleva pies unos minutos
- Digestión: menos fritos, más masticación

**🚫 Evita**
Saltarte medicación, automedicarte, dietas extremas o entrenamientos salvajes sin preparación.

**✅ Hábitos útiles**
Rutina constante, sol, hidratación, vitaminas si tu médico las indicó, pausas cortas de trabajo y un cierre del día relajante. Tu cuerpo es socio, no máquina desechable.""",

    "projects": """📚 **Proyectos y creatividad**

**🧭 Trabajo en curso**
Buen momento para avanzar en lo iniciado. Antes de actuar, identifica qué está hecho, qué bloquea y qué recursos necesitas.

**🎯 Prioridades**
Elige dos o tres tareas según urgencia, impacto y dependencias. Bloques de 50 minutos con descansos superan a la multitarea caótica.

**🧱 Si aparece un bloqueo**
Divide el problema, pide opinión, investiga soluciones o déjalo reposar una hora.

**💡 Ideas nuevas**
Anota todo con detalle, evalúa viabilidad, calcula esfuerzo, comenta con alguien de confianza y revisa en unos días antes de comprometerte.

**🎨 Trabajo creativo**
Primero borrador, luego edición. Escribe, programa o diseña sin perfeccionismo; después pulirás. Experimenta sin miedo.

**🏠 Proyectos personales**
Atiende una zona por vez: reparar algo, ordenar un cajón, cocinar para varios días. Termina algo tangible.

**📘 Aprendizaje**
Empieza en pequeño: una lección, un capítulo, veinte minutos de práctica. Aplica enseguida.

**⚠️ Trampas**
Perfeccionismo, procrastinación, cinco objetivos a la vez y trabajar sin plan. Diez minutos de planificación ahorran una hora.

**✅ Resumen**
La constancia gana. Termina lo que empiezas, documenta aprendizajes y disfruta la sensación de avance."""
}

TEXTS_DE = {
    "overview": """🔮 **Tagesprognose**

Der Tag ist voll, aber beherrschbar, wenn du mit einer kurzen Prioritätenliste startest statt alles gleichzeitig zu stemmen.

**🌅 Morgen-Schub**
Vor Mittag hast du die meiste Energie. Plane wichtige Gespräche und Entscheidungen früh, solange der Kopf klar ist. Rechne mit kleinen Technikpannen und gib jeder Besprechung einen Zeitpuffer.

**🌆 Nachmittagstempo**
Nach dem Essen wird es langsamer. Wechsle auf Pflegeaufgaben: Inbox leeren, Listen aktualisieren, Ablagen sortieren. Jetzt lassen sich gut alte Baustellen schließen.

**🌙 Abendruhe**
Gegen Abend wächst das Bedürfnis nach Komfort. Spaziergang, Freund:innencall oder ein Hobby tanken dich auf. Erlaube dir, offline zu gehen.

**⚠️ Achte auf**
- Zu große Versprechen
- Scharfen Ton gegenüber Familie oder Team
- Spontane Käufe oder drastische Entschlüsse
- Late-Night-Snacks

**✅ Gut tut**
- Angefangene Dinge beenden
- Austausch mit Menschen auf deiner Wellenlänge
- Sanfte Bewegung statt Höchstleistung
- Morgen planen, bevor du den Laptop schließt

**✨ Fazit**
Keine Feuerwerke, aber solides Vorankommen. Wer methodisch bleibt, beendet den Tag mit ruhiger Zufriedenheit.""",

    "tone": """🜁 **Stimmung und Energie**

Das Gefühlswetter ist stabil, verlangt aber bewusstes Tempo.

**🌄 Frühe Stunden**
Aufstehen fällt leicht, wenn du dir 30 ruhige Minuten mit Kaffee oder Tee gönnst. Danach willst du etwas Handfestes anpacken.

**🍽 Mittagsknick**
Rund um Mittag braucht der Körper Pause. Iss richtig, streck dich, rede über Angenehmes. Der innere Kritiker wird lauter – notiere Beobachtungen statt andere zu korrigieren.

**🌆 Weicher Abend**
Zum Abend hin stellt sich angenehme Müdigkeit ein. Wähle niedrige Rituale: Serie, lockeres Gespräch, gemeinsames Kochen. Keine Hochleistungspläne.

**🧘 Emotionale Hygiene**
- Starte mit etwas, das dich freut
- Sprich Ärger schnell, aber freundlich an
- Feiere Mini-Erfolge
- Schreibe Gedanken auf, bevor du schlafen gehst

Bei einem Energieloch hilft Bewegung, nicht Espresso: aufstehen, atmen, aus dem Fenster schauen, fünf Minuten kreisen.""",

    "rhythm": """🌙 **Tagesrhythmus**

Nutze die natürlichen Wellen des Tages.

**🌅 06:00–09:00 | Aufstehen**
Gemächlich wach werden, Frühstück ohne Handy, kurze Prioritätenliste schreiben.

**⚡ 09:00–12:00 | Leistungsgipfel**
Tiefe Konzentration und klare Entscheidungen. Meetings kurz halten, Kreativarbeit bündeln, Benachrichtigungen aus.

**🥗 12:00–14:00 | Mittagstief**
Richtig essen, spazieren, leichte Mails beantworten, Ideen festhalten.

**📎 14:00–17:00 | Zweite Welle**
Gut für Pflegearbeiten, Dokumentation, Follow-ups, das Fertigstellen begonnener Aufgaben. Mikro-Pausen einbauen.

**🤝 17:00–20:00 | Sozialfenster**
Arbeit abrunden, Menschen treffen, sanft bewegen. Keine Arbeit mit nach Hause nehmen.

**🌌 20:00–23:00 | Landung**
Lichter dimmen, morgen vorbereiten, etwas Beruhigendes lesen oder schauen.

**💤 23:00–06:00 | Schlaf**
Guter Schlaf schlägt jeden Nachtschicht-Plan. Bei Einschlafproblemen kurz aufstehen, Wasser trinken, etwas Langweiliges lesen.""",

    "facts": """🛰 **Planetenflüstern**

**☀️ Sonne**
Schenkt Vitalität und Führung. Achte darauf, dass Selbstbewusstsein nicht in Sturheit kippt.

**🌑 Mond**
Gefühle liegen offen. Zulassen, aber wichtige Aussagen vertagen. Intuition ist hellhörig.

**🗣 Merkur**
Kommunikation läuft. Ideal für Präsentationen, Schreiben, Lernen oder um endlich eine Idee verständlich zu erklären.

**💞 Venus**
Beziehungen und Ästhetik bekommen einen zarten Schub. Stil auffrischen, Raum verschönern oder eine ruhige Verabredung planen.

**🔥 Mars**
Liefer Mut. Nutze die Kraft für Sport oder mutige Aufgaben, aber entschärfe Konflikte früh.

**🎁 Jupiter**
Unterstützt Experimente, Netzwerken und Reisepläne. Sag zu mindestens einer neuen Chance ja.

**⏳ Saturn**
Erinnert an Disziplin: Zusagen halten, Checklisten abarbeiten, Grenzen respektieren.

**✨ Praxis**
Planeten öffnen Türen, du gehst hindurch. Initiative plus Geduld – so wirkt der Himmel freundlich.""",

    "map": """📅 **Detailplan des Tages**

Teile den Tag bewusst ein.

**🌄 06:00–07:00 | Sanfter Start**
Trinken, strecken, Plan überfliegen.

**🚆 07:00–09:00 | Weg & Vorbereitung**
Bewusst anziehen, etwas Erhebendes hören, keine Negativ-News.

**🏹 09:00–12:00 | Kernarbeit**
Wichtigste Aufgabe plus zwei Unterstützungen erledigen, Benachrichtigungen aus.

**🍲 12:00–13:00 | Echte Pause**
Vom Schreibtisch weg, langsam essen, frische Luft.

**🛠 13:00–15:00 | Wartung**
Mails, Nachfassungen, geplante Calls, digitales Aufräumen.

**✅ 15:00–18:00 | Abschluss**
Offenes beenden, Fortschritte dokumentieren, morgige Liste erstellen, Arbeitsplatz ordnen.

**🚶 18:00–19:00 | Übergang**
Bewegen, jemanden Nettes anrufen, Kopf umschalten.

**💛 19:00–21:00 | Private Primetime**
Freunde, Familie, Hobby, Meal Prep – Hauptsache nährend.

**🌙 21:00–23:00 | Abendritual**
Licht runter, leichte Dehnung, Pflege, Lesen, Dankbarkeit.

**💤 23:00+ | Schlaf**
Sieben bis acht Stunden machen den nächsten Tag leichter.""",

    "career": """💼 **Job & Karriere**

**📊 Gesamtbild**
Solider Arbeitstag, wenn du dosierst. Keine spontanen Beförderungen, aber viel Raum, Zuverlässigkeit zu zeigen.

**🌅 Morgenstrategie**
Nutze die klaren Stunden für Berichte, Kundentermine oder Präsentationen. Kalender blocken, vorbereitet erscheinen.

**🕓 Tagesverlauf**
Weniger Multitasking, mehr Fokus. Drei Kernaufgaben sauber abschließen. Chatty Kolleg:innen freundlich vertrösten.

**🌇 Feierabend**
Ergebnisse prüfen, Übergaben notieren, Schreibtisch aufräumen, ersten Stichpunkt für morgen setzen.

**⛔ Meiden**
- Emotionale Debatten mit Führungskräften
- Zusagen, die du nicht halten kannst
- Großprojekte ohne Fundament starten

**🚀 Chancen**
- Verhandlungen mit ruhigem Ton
- Neues Tool oder Template lernen
- Backlog aufräumen und Pluspunkte sammeln

**👥 Szenarien**
Büro: pünktlich, Mikropausen, nicht am Arbeitsplatz essen.
Remote: Arbeitskleidung, klarer Feierabendalarm, Grenzen zu Haushaltsaufgaben.
Jobsuche: ideal für Bewerbungen und Interviewtraining.
Kündigungsgedanken? Noch eine Woche reflektieren; heute geht es um Klarheit.

**✅ Fazit**
Konstanz schlägt Heldentaten. Liefere, was du zusagst, und dein Ruf wächst leise.""",

    "love": """❤️ **Liebe & Beziehungen**

**💍 In einer Beziehung**
Vormittags seid ihr beide beschäftigt. Bleibt mit kurzen, liebevollen Nachrichten in Verbindung. Am Abend ein ruhiges Ritual: gemeinsam kochen, spazieren, sprechen. Interesse zeigen ohne zu überfahren.

Nutze die ruhige Nacht, um Missverständnisse mit Ich-Botschaften anzusprechen und zuzuhören.

**🌟 Single**
Heute zählen echte Gespräche mehr als Drama. Lerne Menschen über Arbeit, Hobbys oder Freundeskreise kennen. Fragen stellen, zuhören, ein Stück von dir teilen. Chemie darf als freundliche Neugier beginnen.

**🩹 Frisch getrennt**
Emotionen bleiben moderat. Fülle den Tag mit sinnvollen Aufgaben, vertrauten Menschen und Selbstfürsorge. Keine Nachrichten an Expartner, kein Social-Media-Stalking.

**⚠️ Vermeide**
- Vergleiche mit anderen
- Ultimaten aus Frust
- Dates aus Angst vor Alleinsein
- Eigene Grenzen zu ignorieren

**💖 Erinnerung**
Liebe wächst in täglichen Gesten. Wenn eine Beziehung mehr Schmerz als Licht bringt, schau ehrlich hin – Liebe soll stärken.""",

    "health": """🌿 **Gesundheit & Wohlbefinden**

**🧬 Allgemein**
Kräfte reichen für den Alltag, nicht für Extremtouren. Achte auf wiederkehrende Beschwerden.

**😴 Schlaf**
Vielleicht war der Schlaf unruhig. Heute früher ins Bett, lüften, warm duschen, Bildschirme rechtzeitig aus.

**🍽 Ernährung**
Regelmäßige Mahlzeiten, moderate Portionen, warme einfache Gerichte, Koffein nur bis 16 Uhr, keine schweren Snacks nachts.

**🏃 Bewegung**
Spaziergänge, Stretching, Yoga oder Schwimmen. Wer viel sitzt, steht jede Stunde auf.

**🧠 Stresssignale**
Schultern, Kopf, Gereiztheit oder Druck auf der Brust bedeuten Pause: tief atmen, Wasser trinken, fünf Minuten Perspektive wechseln.

**🔍 Achte auf**
- Augenbelastung: 20-20-20-Regel
- Rücken/Nacken: Haltung checken
- Beine: abends kurz hochlagern
- Verdauung: langsam essen, Fett reduzieren

**🚫 Tabu**
Medikamente auslassen, wild Selbstmedikation, Crash-Diäten, überraschende Hardcore-Workouts.

**✅ Gut tut**
Feste Routine, Licht, Hydration, vom Arzt empfohlene Vitamine, kurze Pausen, beruhigendes Abendritual. Dein Körper ist Partner, kein Werkzeug.""",

    "projects": """📚 **Projekte & Kreativität**

**🧭 Laufende Arbeit**
Beste Bedingungen, um Angefangenes voranzubringen. Kläre zuerst Status, Blockaden und Ressourcen.

**🎯 Prioritäten**
Wähle zwei bis drei Aufgaben nach Dringlichkeit, Wirkung und Abhängigkeiten. 50-Minuten-Blöcke plus Pause schlagen Chaos.

**🧱 Blockaden**
Problem zerlegen, Kolleg:innen fragen, Lösungen recherchieren oder kurz ruhen lassen.

**💡 Ideen**
Alles detailliert notieren, Machbarkeit prüfen, Aufwand schätzen, mit einer vertrauten Person besprechen und in ein paar Tagen erneut bewerten.

**🎨 Kreatives**
Erst Entwurf, dann Feinschliff. Schreiben, Coden, Designen ohne Perfektion – experimentiere.

**🏠 Home-Projekte**
Eine Zone nach der anderen: Regal reparieren, Schublade sortieren, für mehrere Tage kochen. Sichtbare Ergebnisse zählen.

**📘 Lernen**
Klein starten: eine Lektion, ein Kapitel, 20 Minuten Praxis. Sofort anwenden.

**⚠️ Fallen**
Perfektionismus, Prokrastination, fünf Ziele auf einmal, Arbeiten ohne Plan. Zehn Minuten Planung sparen eine Stunde.

**✅ Quintessenz**
Konstanz bringt Schwung. Beende, dokumentiere, freue dich über Momentum."""
}

TEXTS_PT = {
    "overview": """🔮 **Panorama geral do dia**

O dia é cheio, mas administrável se você começa com uma lista curtinha de prioridades e não tenta abraçar tudo ao mesmo tempo.

**🌅 Impulso da manhã**
A energia atinge o topo antes do almoço. Marque decisões, apresentações e negociações cedo, enquanto a mente está afiada. Espere pequenos atrasos técnicos e acrescente quinze minutos de folga em cada compromisso.

**🌆 Ritmo da tarde**
Logo após o almoço o corpo desacelera. Troque tarefas complexas por manutenção: limpar a caixa de entrada, atualizar planilhas, arquivar papéis. Também é o momento ideal para fechar pendências antigas.

**🌙 Desfecho calmo**
No fim da tarde surge vontade de conforto. Caminhe, fale com alguém querido ou separe meia hora para um hobby. Autorize-se a desconectar.

**⚠️ Fique de olho em**
- Prometer além do possível
- Responder de forma ríspida
- Compras impulsivas ou decisões radicais
- Comer pesado perto da hora de dormir

**✅ Faz bem**
- Encerrar o que já foi iniciado
- Conversar com quem vibra na mesma frequência
- Movimento leve em vez de treinos insanos
- Planejar o dia seguinte antes de fechar o notebook

**✨ Conclusão**
Sem fogos, mas com avanço consistente. Quem age com método termina o dia com a serenidade de quem manteve o rumo.""",

    "tone": """🜁 **Humor e energia**

O clima emocional é estável, porém exige ritmo consciente.

**🌄 Primeiras horas**
Acordar é fácil se você reserva meia hora tranquila com café ou chá. Depois disso bate vontade de produzir algo concreto.

**🍽 Pausa do meio-dia**
Perto do almoço o corpo pede descanso. Coma com calma, alongue, fale de assuntos leves. O crítico interno aparece; prefira anotar observações a corrigir alguém na hora.

**🌆 Noite suave**
Ao anoitecer surge um cansaço gostoso. Escolha rituais simples: série, papo leve, preparar o jantar. Evite compromissos exigentes.

**🧘 Higiene emocional**
- Comece o dia com algo que te alegre
- Desabafe rápido e com gentileza
- Celebre microvitórias
- Deixe pensamentos de trabalho num caderno antes de dormir

Se pintar um apagão de energia, esqueça o espresso extra. Levante, respire fundo, olhe pela janela e movimente o corpo por cinco minutos; a mente acompanha.""",

    "rhythm": """🌙 **Ritmo do dia**

Use as ondas naturais do dia a seu favor.

**🌅 06:00–09:00 | Decolagem**
Acorde sem pressa, tome café longe do celular e escreva prioridades.

**⚡ 09:00–12:00 | Pico**
Concentração profunda e decisões firmes. Reuniões curtas, criatividade em blocos, notificações silenciadas.

**🥗 12:00–14:00 | Queda do almoço**
Coma de verdade, caminhe, responda e-mails simples e registre ideias.

**📎 14:00–17:00 | Segunda onda**
Serve para manutenção: documentação, follow-ups, finalizar o que começou. Faça micro-pausas.

**🤝 17:00–20:00 | Janela social**
Encerrar o expediente, falar com quem importa, mexer o corpo de leve.

**🌌 20:00–23:00 | Pouso**
Luzes baixas, preparar o amanhã, conteúdo suave.

**💤 23:00–06:00 | Sono**
Dormir bem vale mais que qualquer plantão. Se o sono não vem, levante, beba água e leia algo entediante.""",

    "facts": """🛰 **Planetas e o que sussurram**

**☀️ Sol**
Traz vitalidade e vontade de liderar. Cuide para que confiança não vire teimosia.

**🌑 Lua**
Emoções à flor da pele. Permita sentir, mas adie decisões importantes. A intuição está fina.

**🗣 Mercúrio**
Comunicação fluida. Excelente para apresentações, textos, estudos ou explicar uma ideia ao time.

**💞 Vênus**
Relacionamentos e estética recebem carinho extra. Renove o visual, ajeite o ambiente ou marque um encontro tranquilo.

**🔥 Marte**
Entrega coragem. Direcione para treino ou tarefas ousadas, mas desarme conflitos cedo.

**🎁 Júpiter**
Apoia experimentos, networking e planos de expansão. Diga sim a uma nova oportunidade.

**⏳ Saturno**
Pede disciplina: cumprir promessas, seguir processos, respeitar limites.

**✨ Resumo prático**
Os planetas abrem portas, mas você decide atravessar. Misture iniciativa e paciência para que o céu coopere.""",

    "map": """📅 **Mapa detalhado do dia**

Divida o dia em blocos conscientes.

**🌄 06:00–07:00 | Despertar suave**
Água, alongamento, revisar o plano.

**🚆 07:00–09:00 | Deslocamento e preparo**
Vista-se com intenção, ouça algo inspirador, evite notícias pesadas.

**🏹 09:00–12:00 | Núcleo**
Ataque a tarefa principal e duas de apoio. Notificações desligadas.

**🍲 12:00–13:00 | Almoço de verdade**
Longe da mesa de trabalho, com calma e ar fresco.

**🛠 13:00–15:00 | Manutenção**
E-mails, retornos, ligações marcadas, arrumação digital.

**✅ 15:00–18:00 | Fechamento**
Finalizar o que ficou aberto, registrar progresso, preparar a lista de amanhã, arrumar o espaço.

**🚶 18:00–19:00 | Transição**
Mover o corpo, ligar para alguém querido, caminhar.

**💛 19:00–21:00 | Tempo pessoal**
Amigos, família, hobbies, marmitas—o que te alimenta.

**🌙 21:00–23:00 | Pré-sono**
Luz baixa, alongamento leve, leitura, lista de gratidão.

**💤 23:00+ | Dormir**
Sete ou oito horas tornam o amanhã mais leve.""",

    "career": """💼 **Trabalho e carreira**

**📊 Visão geral**
Dia estável e produtivo se você dosar forças. Sem viradas dramáticas, mas ótimo para cumprir promessas.

**🌅 Estratégia matinal**
Use as horas mais claras para relatórios complexos, calls decisivos ou apresentações. Bloqueie a agenda e chegue preparado.

**🕓 Durante o dia**
Pouca multitarefa, muita profundidade. Termine três itens essenciais em vez de dez pela metade. Avise, com gentileza, que agora precisa focar.

**🌇 Encerramento**
Revise entregas, registre pendências, organize a mesa e escreva o primeiro tópico da agenda de amanhã.

**⛔ Evite**
- Discussões emocionais com liderança
- Aceitar tarefas impossíveis
- Lançar projetos gigantes sem base

**🚀 Oportunidades**
- Negociações em tom sereno
- Aprender uma ferramenta ou modelo novo
- Limpar o backlog e ganhar crédito imediato

**👥 Cenários**
Escritório: pontualidade, micro pausas, nada de almoçar sobre o teclado.
Remoto: roupa de trabalho, alarme de fim do expediente, limites com tarefas domésticas.
Buscando emprego: ótimo dia para enviar CV e treinar respostas.
Pensando em sair? Reflita mais uma semana; hoje é para clareza.

**✅ Veredito**
Constância vale mais que heroísmo. Entregue o prometido e a reputação cresce silenciosa.""",

    "love": """❤️ **Amor e relações**

**💍 Se você tem parceria**
Manhã e tarde serão ocupadas para ambos. Mantenham-se conectados com mensagens curtas e gentis. À noite, escolham um ritual tranquilo: cozinhar juntos, caminhar, conversar. Demonstre interesse sem sufocar.

Use a calmaria para tratar mal-entendidos com frases do tipo “eu sinto” e muito ouvido.

**🌟 Se está solteiro**
O dia favorece conversas sinceras em vez de fogos instantâneos. Conheça gente por trabalho, hobbies ou amigos. Pergunte, escute, compartilhe um pouco de você. Química pode nascer como amizade.

**🩹 Se está cicatrizando**
As ondas emocionais ficam moderadas. Preencha a agenda com tarefas significativas, apoio seguro e autocuidado. Nada de escrever para o ex ou vasculhar redes.

**⚠️ Evite**
- Comparar seu par com outras pessoas
- Ultimatos no calor do momento
- Aceitar encontros por medo da solidão
- Ignorar seus limites

**💖 Lembrete**
Amor cresce em gestos diários. Se uma relação machuca mais do que nutre, observe com clareza: amor deve trazer luz.""",

    "health": """🌿 **Saúde e bem-estar**

**🧬 Estado geral**
Energia suficiente para o dia comum, limitada para façanhas. Respeite limites e escute incômodos repetidos.

**😴 Sono**
As últimas noites podem ter sido picadas. Hoje tente deitar mais cedo, ventilar o quarto, tomar banho morno e desligar telas.

**🍽 Alimentação**
Horários regulares e porções moderadas. Comidas simples e quentes, cafeína só até 16h, zero lanches pesados antes de dormir.

**🏃 Movimento**
Prefira caminhadas, alongamentos, yoga ou natação. Se passa horas sentado, levante a cada hora.

**🧠 Sinais de estresse**
Ombros duros, dor de cabeça, irritação ou aperto no peito indicam pausa: respire fundo, beba água, mude de ambiente cinco minutos.

**🔍 Atenção para**
- Cansaço nos olhos: regra 20-20-20
- Coluna/pescoço: ajuste cadeira e postura
- Pernas pesadas: eleve-as brevemente
- Digestão: menos fritura, mastigação lenta

**🚫 Evite**
Pular medicação, automedicar-se, dietas extremas ou treinos intensos sem preparo.

**✅ Bons hábitos**
Rotina constante, luz natural, hidratação, vitaminas prescritas, pausas curtas e um ritual noturno relaxante. Seu corpo é aliado, não máquina descartável.""",

    "projects": """📚 **Projetos e criatividade**

**🧭 Em andamento**
Ótima chance de avançar o que já começou. Antes de agir, mapeie status, bloqueios e recursos.

**🎯 Prioridades**
Escolha duas ou três tarefas com base em urgência, impacto e dependências. Blocos de 50 minutos com pausas vencem a multitarefa.

**🧱 Travou?**
Divida o problema, peça opinião, pesquise soluções ou deixe respirar por uma hora.

**💡 Novas ideias**
Anote em detalhe, avalie viabilidade, estime esforço, converse com alguém de confiança e revisite em alguns dias antes de se comprometer.

**🎨 Trabalho criativo**
Primeiro o rascunho, depois o polimento. Escreva, programe ou desenhe sem perfeccionismo; experimente.

**🏠 Projetos pessoais**
Uma zona por vez: consertar, organizar, cozinhar para a semana. Termine algo tangível.

**📘 Aprendizado**
Comece pequeno: uma aula, um capítulo, vinte minutos de prática. Aplique já.

**⚠️ Armadilhas**
Perfeccionismo, procrastinação, cinco metas simultâneas e falta de plano. Dez minutos de planejamento economizam uma hora.

**✅ Essência**
Constância traz impulso. Conclua o que inicia, registre aprendizados e celebre o movimento."""
}

TEXTS_ID = {
    "overview": """🔮 **Ramalan umum hari ini**

Hari ini padat tetapi tetap bisa dikendalikan kalau kamu memulai dengan daftar prioritas pendek, bukan mencoba mengurus semuanya sekaligus.

**🌅 Dorongan pagi**
Energi memuncak sebelum makan siang. Jadwalkan negosiasi, presentasi, dan keputusan penting di pagi hari ketika pikiran tajam. Siapkan cadangan waktu lima belas menit untuk gangguan teknis kecil.

**🌆 Irama siang-malam**
Sesudah makan siang, tubuh melambat. Alihkan fokus ke pekerjaan perawatan: membersihkan email, memperbarui tracker, menata arsip. Ini juga saat terbaik menutup tugas yang kamu tunda berminggu-minggu.

**🌙 Penutup lembut**
Menjelang sore kamu ingin kenyamanan. Jalan singkat, ngobrol dengan teman atau tiga puluh menit hobi akan mengisi ulang tenaga. Izinkan diri benar-benar offline.

**⚠️ Waspadai**
- Janji berlebihan
- Nada tajam ke keluarga atau tim
- Belanja impulsif dan keputusan ekstrem
- Makan berat sebelum tidur

**✅ Membantu**
- Menyelesaikan pekerjaan yang sudah berjalan
- Mengobrol dengan orang yang satu frekuensi
- Aktivitas ringan dibanding latihan keras
- Menulis rencana besok sebelum mematikan laptop

**✨ Intinya**
Tidak ada kembang api, tapi ada kemajuan stabil. Bergeraklah metodis tanpa terburu-buru dan kamu menutup hari dengan rasa puas.""",

    "tone": """🜁 **Suasana hati dan energi**

Iklim emosional cukup stabil, hanya perlu ritme yang sadar.

**🌄 Pagi**
Bangun relatif ringan kalau kamu memberi diri sendiri tiga puluh menit tenang dengan kopi atau teh. Setelah itu muncul dorongan untuk langsung bekerja.

**🍽 Tengah hari**
Sekitar jam makan, tubuh meminta jeda. Santap dengan santai, lakukan peregangan, bicarakan hal menyenangkan. Si kritikus batin muncul—lebih baik catat masukan daripada menegur orang lain saat itu juga.

**🌆 Sore**
Menjelang malam ada lelah yang menyenangkan. Pilih ritual ringan: serial, obrolan santai, memasak bersama. Jangan jadwalkan kegiatan berat.

**🧘 Kebersihan emosi**
- Mulai hari dengan hal yang bikin senyum
- Sampaikan unek-unek cepat tapi sopan
- Rayakan kemenangan kecil
- Catat pikiran kerja sebelum tidur

Kalau energi drop, tinggalkan niat menambah espresso. Berdiri, tarik napas panjang, lihat keluar jendela dan gerakkan tubuh lima menit—pikiran akan menyusul.""",

    "rhythm": """🌙 **Ritme hari**

Manfaatkan gelombang alami hari.

**🌅 06.00–09.00 | Lepas landas**
Bangun perlahan, sarapan tanpa ponsel, tulis prioritas.

**⚡ 09.00–12.00 | Puncak produktif**
Fokus mendalam dan keputusan tegas. Rapat singkat, kerja kreatif dalam blok, notifikasi mati.

**🥗 12.00–14.00 | Turun makan siang**
Makan sungguh-sungguh, berjalan, balas email ringan, catat ide.

**📎 14.00–17.00 | Gelombang kedua**
Pas untuk perawatan dokumen, follow-up, merampungkan tugas pagi. Sisipkan mikroistirahat.

**🤝 17.00–20.00 | Jendela sosial**
Selesaikan kerja, hubungi orang tersayang, gerakkan badan pelan.

**🌌 20.00–23.00 | Pendaratan**
Redupkan lampu, siapkan besok, konsumsi konten menenangkan.

**💤 23.00–06.00 | Tidur**
Tidur berkualitas lebih berharga daripada lembur. Jika susah tidur, bangun sebentar, minum air, baca sesuatu yang membosankan.""",

    "facts": """🛰 **Planet dan pesannya**

**☀️ Matahari**
Memberi vitalitas dan rasa percaya diri. Jangan biarkan percaya diri berubah menjadi kepala batu.

**🌑 Bulan**
Emosi lebih dekat ke permukaan. Terima dulu, tunda keputusan besar. Intuisi tajam bila kamu mendengar.

**🗣 Merkurius**
Komunikasi lancar. Gunakan untuk presentasi, menulis, belajar atau menjelaskan ide ke tim.

**💞 Venus**
Hubungan dan estetika mendapat sentuhan lembut. Perbarui gaya, rapikan ruang, atau rencanakan kencan santai.

**🔥 Mars**
Menyalakan keberanian. Salurkan ke olahraga atau tugas menantang, tapi redam konflik sejak percikan pertama.

**🎁 Jupiter**
Mendukung eksperimen, networking, dan rencana ekspansi. Katakan ya pada satu peluang baru hari ini.

**⏳ Saturnus**
Menuntut disiplin: tepati janji, ikuti proses, hormati batas.

**✨ Ringkasannya**
Planet membuka pintu; kamu yang memutuskannya. Gabungkan inisiatif dan kesabaran agar langit terasa bersahabat.""",

    "map": """📅 **Peta hari detail**

Bagi hari dalam blok penuh niat.

**🌄 06.00–07.00 | Start lembut**
Minum air, peregangan, cek rencana.

**🚆 07.00–09.00 | Perjalanan & persiapan**
Berpakaian sengaja, dengar sesuatu yang menyemangati, hindari berita negatif.

**🏹 09.00–12.00 | Misi inti**
Kerjakan tugas paling penting plus dua pendukung. Matikan notifikasi.

**🍲 12.00–13.00 | Makan siang asli**
Jauh dari meja, makan perlahan, hirup udara segar.

**🛠 13.00–15.00 | Loop perawatan**
Email, tindak lanjut, panggilan terjadwal, rapikan file digital.

**✅ 15.00–18.00 | Penutupan**
Selesaikan yang terbuka, catat progres, siapkan daftar besok, rapikan ruang kerja.

**🚶 18.00–19.00 | Transisi**
Bergerak, telepon seseorang yang kamu suka, atau pulang sambil jalan kaki.

**💛 19.00–21.00 | Waktu pribadi**
Teman, keluarga, hobi, masak stok—apa pun yang mengisi hati.

**🌙 21.00–23.00 | Ritual sebelum tidur**
Lampu redup, regangan ringan, membaca, menulis rasa syukur.

**💤 23.00+ | Tidur**
Tujuh hingga delapan jam tidur membuat besok jauh lebih mudah.""",

    "career": """💼 **Karier dan kerja**

**📊 Gambaran umum**
Hari yang stabil dan produktif bila kamu mengatur tempo. Tidak ada lompatan mendadak, tapi banyak ruang untuk menunjukkan konsistensi.

**🌅 Strategi pagi**
Manfaatkan jam paling jernih untuk laporan rumit, pertemuan kunci, atau presentasi. Blok kalender dan datang dengan data.

**🕓 Sepanjang hari**
Minim multitasking, maksimum fokus. Lebih baik tiga tugas selesai tuntas daripada sepuluh setengah jadi. Sampaikan dengan sopan ketika perlu konsentrasi.

**🌇 Penutup**
Evaluasi capaian, catat pendingan, rapikan meja, tulis judul agenda besok.

**⛔ Hindari**
- Debat emosional dengan atasan
- Menyanggupi tugas yang mustahil
- Meluncurkan proyek raksasa tanpa fondasi

**🚀 Peluang**
- Negosiasi bernada tenang
- Menguasai alat atau template baru
- Membersihkan backlog dan langsung dipuji

**👥 Skenario**
Kantor: tepat waktu, micro break, jangan makan di meja.
Remote: berpakaian kerja, pasang alarm akhir hari, batasi urusan rumah.
Cari kerja: hari bagus untuk kirim CV dan latihan wawancara.
Pikir resign? Tunggu seminggu lagi; hari ini fokus ke kejernihan.

**✅ Kesimpulan**
Konsistensi lebih kuat daripada aksi heroik. Tepati janji dan reputasi naik pelan-pelan.""",

    "love": """❤️ **Cinta dan hubungan**

**💍 Kalau sedang berpasangan**
Pagi dan siang sama-sama sibuk, jadi tetap terhubung lewat pesan singkat yang hangat. Malam hari pilih ritual tenang: masak, jalan, nonton sambil ngobrol. Tunjukkan perhatian tanpa menekan.

Gunakan hening malam untuk membahas kesalahpahaman dengan kalimat “aku merasa” dan banyak mendengar.

**🌟 Kalau single**
Hari ini mendukung percakapan tulus, bukan drama instan. Temui orang lewat kerja, hobi, atau teman. Bertanya, mendengarkan, berbagi sedikit diri. Chemistrynya bisa bermula dari rasa penasaran bersahabat.

**🩹 Jika baru putus**
Gelombang emosi relatif datar. Isi jadwal dengan aktivitas bermakna, dukungan orang dekat, dan perawatan diri. Jangan chat mantan atau stalking.

**⚠️ Hindari**
- Membandingkan pasangan dengan orang lain
- Ultimatum saat marah
- Menerima kencan hanya karena sepi
- Mengabaikan batas diri

**💖 Pengingat**
Cinta tumbuh lewat gestur sehari-hari. Bila hubungan malah menguras, lihat dengan jernih—cinta seharusnya menambah cahaya.""",

    "health": """🌿 **Kesehatan dan kebugaran**

**🧬 Kondisi umum**
Energi cukup untuk rutinitas, kurang untuk hal ekstrem. Dengarkan keluhan berulang.

**😴 Tidur**
Belakangan mungkin terputus-putus. Malam ini tidur lebih awal, buka jendela, mandi hangat, jauhkan gawai.

**🍽 Makan**
Tepat waktu dan porsi wajar. Pilih makanan hangat sederhana, kafein sebelum jam empat sore, hindari camilan berat larut malam.

**🏃 Gerak**
Jalan kaki, peregangan, yoga, atau berenang. Jika duduk lama, bangun tiap jam.

**🧠 Sinyal stres**
Bahunya kaku, kepala berat, mudah kesal, dada terasa sempit—itu tanda butuh jeda. Tarik napas dalam, minum air, ubah pemandangan selama lima menit.

**🔍 Perhatikan**
- Mata lelah: praktik 20-20-20
- Punggung/leher: atur kursi dan postur
- Kaki berat: angkat sebentar
- Pencernaan: kurangi gorengan, kunyah perlahan

**🚫 Jangan**
Melewatkan obat, asal minum pil, diet ekstrem, atau latihan brutal mendadak.

**✅ Ritual baik**
Rutinitas tetap, cahaya matahari, hidrasi, vitamin sesuai resep, jeda singkat saat kerja, ritual malam menenangkan. Tubuhmu adalah rekan kerja, bukan mesin pakai buang.""",

    "projects": """📚 **Proyek dan kreativitas**

**🧭 Proyek berjalan**
Waktu ideal untuk mendorong pekerjaan yang sudah dimulai. Petakan dulu status, hambatan, dan sumber daya.

**🎯 Prioritas**
Pilih dua atau tiga tugas berdasar urgensi, dampak, dan ketergantungan. Blok 50 menit plus jeda kecil jauh lebih efektif daripada multitasking.

**🧱 Saat mentok**
Pecah masalah jadi langkah kecil, tanya rekan, cari referensi, atau istirahat sejenak.

**💡 Ide baru**
Tuliskan detailnya, nilai kelayakan, perkirakan usaha, diskusikan dengan orang tepercaya, lalu cek lagi beberapa hari kemudian sebelum komit.

**🎨 Kerja kreatif**
Buat draf dulu baru polesan. Tulis, ngoding, atau desain tanpa perfeksionisme; bereksperimenlah.

**🏠 Proyek rumah**
Tangani satu zona: memperbaiki rak, merapikan laci, memasak stok. Rasakan hasil yang terlihat.

**📘 Belajar**
Mulai kecil: satu pelajaran, satu bab, latihan dua puluh menit. Langsung praktik supaya melekat.

**⚠️ Jebakan**
Perfeksionisme, menunda-nunda, terlalu banyak target, bekerja tanpa rencana. Sepuluh menit merencanakan bisa hemat satu jam.

**✅ Kesimpulan**
Konsistensi melahirkan momentum. Selesaikan yang kamu mulai, dokumentasikan pelajaran, nikmati gerak maju."""
}

LANGUAGE_TEXTS = {
    "ru": TEXTS_RU,
    "en": TEXTS_EN,
    "es": TEXTS_ES,
    "de": TEXTS_DE,
    "pt": TEXTS_PT,
    "id": TEXTS_ID,
}

async def _render_horoscope(user, section: str = "overview") -> str:
    lang = _safe_lang(user.language)
    texts = LANGUAGE_TEXTS.get(lang, LANGUAGE_TEXTS["en"])
    
    # Добавляем персонализированное приветствие
    greeting = _get_personalized_greeting(user, lang)
    
    if section in texts:
        return greeting + texts[section]
    
    try:
        from app.features.horoscope_today import render_today_horoscope
        return greeting + await render_today_horoscope(user)
    except:
        return greeting + "🔮 Гороскоп временно недоступен"

# Все обработчики остаются такими же
@router.callback_query(F.data == "main:today")
@require_access("today")  # ← НОВЫЙ ДЕКОРАТОР: проверяет trial/premium доступ
async def show_today_horoscope(cb: CallbackQuery):
    try:
        u = await _build_user(cb.from_user.id, cb.from_user.first_name)
        text = await _render_horoscope(u, "overview")
        kb = _make_kb(_safe_lang(u.language))
        await cb.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"[DAY] Error: {e}")
    await cb.answer()

@router.callback_query(F.data == "day:overview")
async def show_overview(cb: CallbackQuery):
    await show_today_horoscope(cb)

@router.callback_query(F.data == "day:tone")
async def show_tone(cb: CallbackQuery):
    try:
        u = await _build_user(cb.from_user.id, cb.from_user.first_name)
        text = await _render_horoscope(u, "tone")
        kb = _make_kb(_safe_lang(u.language))
        await cb.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"[DAY] Error: {e}")
    await cb.answer()

@router.callback_query(F.data == "day:rhythm")
async def show_rhythm(cb: CallbackQuery):
    try:
        u = await _build_user(cb.from_user.id, cb.from_user.first_name)
        text = await _render_horoscope(u, "rhythm")
        kb = _make_kb(_safe_lang(u.language))
        await cb.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"[DAY] Error: {e}")
    await cb.answer()

@router.callback_query(F.data == "day:facts")
async def show_facts(cb: CallbackQuery):
    try:
        u = await _build_user(cb.from_user.id, cb.from_user.first_name)
        text = await _render_horoscope(u, "facts")
        kb = _make_kb(_safe_lang(u.language))
        await cb.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"[DAY] Error: {e}")
    await cb.answer()

@router.callback_query(F.data == "day:map")
async def show_map(cb: CallbackQuery):
    try:
        u = await _build_user(cb.from_user.id, cb.from_user.first_name)
        text = await _render_horoscope(u, "map")
        kb = _make_kb(_safe_lang(u.language))
        await cb.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"[DAY] Error: {e}")
    await cb.answer()

@router.callback_query(F.data == "day:career")
async def show_career(cb: CallbackQuery):
    try:
        u = await _build_user(cb.from_user.id, cb.from_user.first_name)
        text = await _render_horoscope(u, "career")
        kb = _make_kb(_safe_lang(u.language))
        await cb.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"[DAY] Error: {e}")
    await cb.answer()

@router.callback_query(F.data == "day:love")
async def show_love(cb: CallbackQuery):
    try:
        u = await _build_user(cb.from_user.id, cb.from_user.first_name)
        text = await _render_horoscope(u, "love")
        kb = _make_kb(_safe_lang(u.language))
        await cb.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"[DAY] Error: {e}")
    await cb.answer()

@router.callback_query(F.data == "day:health")
async def show_health(cb: CallbackQuery):
    try:
        u = await _build_user(cb.from_user.id, cb.from_user.first_name)
        text = await _render_horoscope(u, "health")
        kb = _make_kb(_safe_lang(u.language))
        await cb.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"[DAY] Error: {e}")
    await cb.answer()

@router.callback_query(F.data == "day:projects")
async def show_projects(cb: CallbackQuery):
    try:
        u = await _build_user(cb.from_user.id, cb.from_user.first_name)
        text = await _render_horoscope(u, "projects")
        kb = _make_kb(_safe_lang(u.language))
        await cb.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"[DAY] Error: {e}")
    await cb.answer()

MAIN_MENU_TEXTS = {
    "ru": "🔮 Вы в главном астрологическом меню!\n\n🪐 Пожалуйста, выберите интересующий раздел.\n\n💫💫💫",
    "en": "🔮 You're in the main astrology menu!\n\n🪐 Please choose the section of interest.\n\n💫💫💫",
    "es": "🔮 ¡Estás en el menú principal de astrología!\n\n🪐 Por favor, elige la sección de interés.\n\n💫💫💫",
    "de": "🔮 Sie sind im astrologischen Hauptmenü!\n\n🪐 Bitte wählen Sie den gewünschten Bereich.\n\n💫💫💫",
    "pt": "🔮 Você está no menu principal de astrologia!\n\n🪐 Por favor, escolha a seção de interesse.\n\n💫💫💫",
    "id": "🔮 Anda berada di menu astrologi utama!\n\n🪐 Silakan pilih bagian yang diminati.\n\n💫💫💫",
}

@router.callback_query(F.data == "main:menu")
async def show_main_menu(cb: CallbackQuery):
    try:
        from app.i18n import get_user_lang
        lang = await get_user_lang(cb.from_user.id, getattr(cb.from_user, 'language_code', None))
    except:
        lang = "en"
    
    text = MAIN_MENU_TEXTS.get(lang, MAIN_MENU_TEXTS["en"])
    
    try:
        from app.keyboards import kb_main_menu
        kb = kb_main_menu(lang)
    except:
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        b = InlineKeyboardBuilder()
        b.row(InlineKeyboardButton(text="🗓 Сегодня", callback_data="main:today"))
        kb = b.as_markup()
    
    try:
        await cb.message.edit_text(text, reply_markup=kb)
    except:
        await cb.message.answer(text, reply_markup=kb)
    await cb.answer()

logging.info("[DAY] Router with practical horoscope texts initialized")

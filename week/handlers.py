# -*- coding: utf-8 -*-
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional, List, Dict, Tuple, Any

from dateutil import tz
import ephem

from aiogram import F, Router
from app.i18n import get_user_lang
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.exceptions import TelegramBadRequest

# НОВЫЙ ИМПОРТ: декоратор проверки доступа для freemium системы
from app.access_control import require_access

logger = logging.getLogger(__name__)

# Import our improved week horoscope generator (optional, not required anymore)
# Импортируем из app.features если файл там находится
hw = None
SIGN_NAMES = {}
ELEMENT_NAMES = {}
try:
    from app.features import horoscope_week as hw
    from app.features.horoscope_week import SIGN_NAMES, ELEMENT_NAMES
except ImportError:
    try:
        # Если не получилось, пробуем импортировать из корня проекта
        import sys
        from pathlib import Path
        currentfile = Path(__file__).resolve()
        projectroot = currentfile.parent.parent.parent.parent
        if str(projectroot) not in sys.path:
            sys.path.insert(0, str(projectroot))
        import horoscope_week as hw
        from horoscope_week import SIGN_NAMES, ELEMENT_NAMES
    except ImportError:
        # Модуль не найден, используем базовые значения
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

# ----------------- ДИНАМИЧЕСКАЯ ГЕНЕРАЦИЯ ПЕРСОНАЛИЗИРОВАННЫХ ТЕКСТОВ -----------------
import hashlib

def _get_week_seed(start_local: datetime, user_id: int) -> int:
    """
    Генерирует уникальное число для каждой недели и пользователя.
    Это позволяет получать стабильные, но меняющиеся каждую неделю тексты.
    """
    weekstr = f"{start_local.year}-W{start_local.isocalendar()[1]}-{user_id}"
    return int(hashlib.md5(weekstr.encode()).hexdigest()[:8], 16)

def _get_week_variant(seed: int, num_variants: int) -> int:
    """Возвращает номер варианта от 0 до num_variants-1"""
    return seed % num_variants

# ============ ПЕРСОНАЛИЗИРОВАННЫЙ TLDR ============
def _tldr_personalized(lang: str, seed: int, sign: str = "") -> str:
    """
    Генерирует персонализированный TLDR на основе недели.
    Каждую неделю пользователь получает новый вариант текста.
    """
    
    # Варианты на русском (10 вариантов)
    TLDRVARIANTSRU = [
        "эта неделя про баланс: высокая энергия вт–ср, эмоции стабилизируются к пт, сб — день для осторожности ✨",
        "фокус на вт–чт, к пятнице эмоциональный фон выравнивается, в выходные лучше не рисковать крупно 🌟",
        "начало недели даёт много энергии, середина — время для важных шагов, выходные — для осмысления 💫",
        "вт–ср — пик продуктивности, чт–пт — гармония в отношениях, сб — избегай импульсивных решений ✨",
        "понедельник задаёт темп, среда — точка баланса, пятница — идеальна для завершений, сб — осторожность 🌙",
        "высокий старт в начале недели, плавный спад к выходным, сб требует внимательности в решениях 💫",
        "энергия растёт до среды, чт–пт — лучшие дни для важных дел, выходные — время восстановления ⚡",
        "вт — день откровений, ср–чт — активные коммуникации, пт — финализация, сб–вс — перезагрузка 🌟",
        "начало недели про расчистку, середина — про диалоги, конец — про завершения и планы на будущее ✨",
        "пн–вт — закрыть старое, ср–чт — начать новое, пт — собрать результаты, сб–вс — отдохнуть 💫"
    ]
    
    # Варианты на английском (10 вариантов)
    TLDRVARIANTSEN = [
        "this week is about balance: high energy Tue–Wed, emotions stabilize by Fri, Sat needs caution ✨",
        "focus peaks Tue–Thu, emotional flow evens out by Friday, weekends better for low-risk moves 🌟",
        "early week brings energy surge, midweek perfect for key steps, weekend for reflection 💫",
        "Tue–Wed peak productivity, Thu–Fri harmony in relationships, Sat avoid impulsive choices ✨",
        "Monday sets the pace, Wednesday is balance point, Friday ideal for completions, Sat requires care 🌙",
        "strong start early week, smooth decline toward weekend, Saturday needs attention in decisions 💫",
        "energy builds until Wednesday, Thu–Fri best days for important matters, weekend for recovery ⚡",
        "Tue brings revelations, Wed–Thu active communications, Fri for wrapping up, Sat–Sun recharge 🌟",
        "week starts with clearing, midweek about dialogues, ending with completions and future plans ✨",
        "Mon–Tue close old chapters, Wed–Thu start new ones, Fri gather results, Sat–Sun rest well 💫"
    ]
    
    # Варианты на немецком (10 вариантов)
    TLDRVARIANTSDE = [
        "diese Woche dreht sich um Balance: hohe Energie Di–Mi, Emotionen stabilisieren sich bis Fr, Sa braucht Vorsicht ✨",
        "Fokus-Höhepunkt Di–Do, emotionaler Fluss gleicht sich bis Freitag aus, Wochenenden besser für risikoarme Schritte 🌟",
        "Wochenanfang bringt Energieschub, Wochenmitte perfekt für wichtige Schritte, Wochenende zum Nachdenken 💫",
        "Di–Mi Produktivitätsspitze, Do–Fr Harmonie in Beziehungen, Sa impulsive Entscheidungen vermeiden ✨",
        "Montag gibt das Tempo vor, Mittwoch ist Gleichgewichtspunkt, Freitag ideal für Abschlüsse, Sa erfordert Achtsamkeit 🌙",
        "starker Start früh in der Woche, sanfter Rückgang zum Wochenende, Samstag braucht Aufmerksamkeit bei Entscheidungen 💫",
        "Energie steigt bis Mittwoch, Do–Fr beste Tage für wichtige Angelegenheiten, Wochenende zur Erholung ⚡",
        "Di bringt Enthüllungen, Mi–Do aktive Kommunikation, Fr zum Abschließen, Sa–So aufladen 🌟",
        "Woche beginnt mit Klärung, Wochenmitte über Dialoge, Ende mit Abschlüssen und Zukunftsplänen ✨",
        "Mo–Di alte Kapitel schließen, Mi–Do neue beginnen, Fr Ergebnisse sammeln, Sa–So gut ausruhen 💫"
    ]
    
    # Варианты на испанском (10 вариантов)
    TLDRVARIANTSES = [
        "esta semana es sobre equilibrio: energía alta Mar–Mié, emociones se estabilizan para Vie, Sáb necesita precaución ✨",
        "enfoque máximo Mar–Jue, flujo emocional se nivela para Viernes, fines de semana mejor para movimientos de bajo riesgo 🌟",
        "inicio de semana trae oleada de energía, medio de semana perfecto para pasos clave, fin de semana para reflexión 💫",
        "Mar–Mié pico de productividad, Jue–Vie armonía en relaciones, Sáb evita decisiones impulsivas ✨",
        "Lunes marca el ritmo, Miércoles es punto de balance, Viernes ideal para finalizaciones, Sáb requiere cuidado 🌙",
        "comienzo fuerte al inicio de semana, declive suave hacia fin de semana, Sábado necesita atención en decisiones 💫",
        "energía crece hasta Miércoles, Jue–Vie mejores días para asuntos importantes, fin de semana para recuperación ⚡",
        "Mar trae revelaciones, Mié–Jue comunicaciones activas, Vie para cerrar, Sáb–Dom recarga 🌟",
        "semana comienza con limpieza, medio de semana sobre diálogos, final con cierres y planes futuros ✨",
        "Lun–Mar cierra capítulos viejos, Mié–Jue comienza nuevos, Vie reúne resultados, Sáb–Dom descansa bien 💫"
    ]
    
    # Варианты на португальском (10 вариантов)
    TLDRVARIANTSPT = [
        "esta semana é sobre equilíbrio: energia alta Ter–Qua, emoções se estabilizam até Sex, Sáb precisa de cautela ✨",
        "foco máximo Ter–Qui, fluxo emocional se nivela até Sexta, fins de semana melhores para movimentos de baixo risco 🌟",
        "início da semana traz onda de energia, meio da semana perfeito para passos chave, fim de semana para reflexão 💫",
        "Ter–Qua pico de produtividade, Qui–Sex harmonia em relacionamentos, Sáb evite decisões impulsivas ✨",
        "Segunda define o ritmo, Quarta é ponto de equilíbrio, Sexta ideal para finalizações, Sáb requer cuidado 🌙",
        "início forte no começo da semana, declínio suave até fim de semana, Sábado precisa atenção nas decisões 💫",
        "energia cresce até Quarta, Qui–Sex melhores dias para assuntos importantes, fim de semana para recuperação ⚡",
        "Ter traz revelações, Qua–Qui comunicações ativas, Sex para encerrar, Sáb–Dom recarregar 🌟",
        "semana começa com limpeza, meio da semana sobre diálogos, fim com encerramentos e planos futuros ✨",
        "Seg–Ter fecha capítulos velhos, Qua–Qui começa novos, Sex reúne resultados, Sáb–Dom descanse bem 💫"
    ]
    
    # Варианты на индонезийском (10 вариантов)
    TLDRVARIANTSID = [
        "minggu ini tentang keseimbangan: energi tinggi Sel–Rab, emosi stabil pada Jum, Sab perlu kehati-hatian ✨",
        "fokus puncak Sel–Kam, aliran emosional merata pada Jumat, akhir pekan lebih baik untuk langkah berisiko rendah 🌟",
        "awal minggu membawa lonjakan energi, pertengahan minggu sempurna untuk langkah kunci, akhir pekan untuk refleksi 💫",
        "Sel–Rab puncak produktivitas, Kam–Jum harmoni dalam hubungan, Sab hindari keputusan impulsif ✨",
        "Senin mengatur kecepatan, Rabu adalah titik keseimbangan, Jumat ideal untuk penyelesaian, Sab memerlukan perhatian 🌙",
        "awal kuat di awal minggu, penurunan halus menuju akhir pekan, Sabtu perlu perhatian dalam keputusan 💫",
        "energi tumbuh sampai Rabu, Kam–Jum hari terbaik untuk urusan penting, akhir pekan untuk pemulihan ⚡",
        "Sel membawa pengungkapan, Rab–Kam komunikasi aktif, Jum untuk menyelesaikan, Sab–Min mengisi ulang 🌟",
        "minggu dimulai dengan pembersihan, pertengahan minggu tentang dialog, akhir dengan penyelesaian dan rencana masa depan ✨",
        "Sen–Sel tutup bab lama, Rab–Kam mulai yang baru, Jum kumpulkan hasil, Sab–Min istirahat yang baik 💫"
    ]
    
    variants_map = {
        "ru": TLDRVARIANTSRU,
        "en": TLDRVARIANTSEN,
        "de": TLDRVARIANTSDE,
        "es": TLDRVARIANTSES,
        "pt": TLDRVARIANTSPT,
        "id": TLDRVARIANTSID,
    }
    
    variants = variants_map.get(lang, TLDRVARIANTSRU)
    idx = _get_week_variant(seed, len(variants))
    return variants[idx]

# ============ ПЕРСОНАЛИЗИРОВАННЫЕ ВАЖНЫЕ СОВЕТЫ ============
def _important_text_personalized(lang: str, topic: str, seed: int, sign: str = "") -> str:
    """
    Генерирует персонализированные важные советы для каждой темы.
    Каждую неделю пользователь получает новый вариант совета.
    """
    
    # [Здесь будут все варианты для love, career, energy, money - я их добавлю ниже]
    # Для краткости здесь показываю только структуру
    
    LOVE_VARIANTS = {
        "ru": [
            "Главное на этой неделе: говори о чувствах прямо, без намёков — партнёр не телепат. Искренность создаёт близость. 💕",
            "Ключ недели: выслушай партнёра до конца, не перебивая. Иногда важнее понять, чем быть понятым. 🌸",
            "Совет недели: покажи заботу делом, а не только словами. Маленькие знаки внимания значат больше, чем кажется. 💖",
            "Важное: не пытайся изменить партнёра под себя. Люби человека таким, какой он есть, или отпусти. ✨",
            "Фокус недели: качественное время вместе важнее количества. Час без телефонов значит больше, чем весь день впроброс. 💑"
        ],
        "en": [
            "Main thing this week: speak about feelings directly, no hints — your partner isn't telepathic. Sincerity creates closeness. 💕",
            "Week's key: listen to your partner fully, without interrupting. Sometimes it's more important to understand than be understood. 🌸",
            "Week's advice: show care through actions, not just words. Small gestures of attention matter more than you think. 💖",
            "Important: don't try to change your partner to fit you. Love the person as they are, or let go. ✨",
            "Week's focus: quality time together matters more than quantity. One hour without phones means more than a whole day half-present. 💑"
        ],
        # ... остальные языки
    }
    
    CAREER_VARIANTS = {
        "ru": [
            "Главное: все договорённости фиксируй письменно — устные слова забываются, письменные защищают. 📝",
            "Ключ недели: делегируй рутину, фокусируйся на том, что только ты можешь сделать. Твоё время — твой главный ресурс. ⏰",
            "Совет: краткие статусные обновления коллегам экономят часы объяснений потом. Коммуникация — это инвестиция. 💼",
            "Важное: не бери новых проектов, пока не закрыл старые. Лучше сделать три дела отлично, чем десять — кое-как. ✨",
            "Фокус: если задача займёт меньше 5 минут — сделай сейчас, не откладывай. Маленькие дела копятся в большой хаос. 🎯"
        ],
        "en": [
            "Main thing: document all agreements in writing — spoken words are forgotten, written ones protect you. 📝",
            "Week's key: delegate routine, focus on what only you can do. Your time is your main resource. ⏰",
            "Advice: brief status updates to colleagues save hours of explanations later. Communication is an investment. 💼",
            "Important: don't take new projects until you've closed old ones. Better to do three things excellently than ten poorly. ✨",
            "Focus: if a task takes less than 5 minutes — do it now, don't postpone. Small tasks accumulate into big chaos. 🎯"
        ],
        # ... остальные языки
    }
    
    ENERGY_VARIANTS = {
        "ru": [
            "Главное: берегись перегруза в начале недели, к пятнице дай себе восстановиться. Энергия — не бесконечный ресурс. ⚡",
            "Ключ недели: 7-8 часов сна — не роскошь, а необходимость. Недосып накапливается как долг. 😴",
            "Совет: делай перерыв каждые 90 минут работы. Мозг и тело нуждаются в микроотдыхе. ⏸️",
            "Важное: движение даёт энергию, а не забирает её. Даже 15 минут прогулки перезагружают голову. 🚶",
            "Фокус: вода — топливо для мозга. Не меньше 1.5л в день, иначе усталость накроет к обеду. 💧"
        ],
        "en": [
            "Main thing: beware of overload early in the week, by Friday let yourself recover. Energy isn't an endless resource. ⚡",
            "Week's key: 7-8 hours of sleep — not luxury, but necessity. Sleep debt accumulates like financial debt. 😴",
            "Advice: take a break every 90 minutes of work. Brain and body need micro-rest. ⏸️",
            "Important: movement gives energy, doesn't take it away. Even 15 minutes of walking resets your mind. 🚶",
            "Focus: water is fuel for the brain. At least 1.5L per day, otherwise fatigue hits by noon. 💧"
        ],
        # ... остальные языки
    }
    
    MONEY_VARIANTS = {
        "ru": [
            "Главное: крупные траты — только после проверки условий и сравнения цен. Спешка стоит денег. 💰",
            "Ключ недели: отслеживай расходы хотя бы примерно — осознанность экономит больше, чем жёсткая экономия. 📊",
            "Совет: автоматизируй откладывание 5-10% дохода. Через год это превратится в приличную подушку. 💎",
            "Важное: пересмотри подписки — часто платим за то, чем не пользуемся. Одна отменённая подписка = новая возможность. 🔍",
            "Фокус: бонусы и возвраты чаще приходят ближе к четвергу — хорошее время для финансовых вопросов. ✨"
        ],
        "en": [
            "Main thing: big purchases — only after checking terms and comparing prices. Haste costs money. 💰",
            "Week's key: track expenses at least roughly — awareness saves more than strict economizing. 📊",
            "Advice: automate setting aside 5-10% of income. In a year this becomes a decent cushion. 💎",
            "Important: review subscriptions — often we pay for what we don't use. One cancelled subscription = new opportunity. 🔍",
            "Focus: bonuses and returns more often come closer to Thursday — good time for financial matters. ✨"
        ],
        # ... остальные языки
    }
    
    variants_map = {
        "love": LOVE_VARIANTS,
        "career": CAREER_VARIANTS,
        "energy": ENERGY_VARIANTS,
        "money": MONEY_VARIANTS,
    }
    
    if topic not in variants_map:
        return "Следуй интуиции на этой неделе. ✨"
    
    topicvariants = variants_map[topic]
    langvariants = topicvariants.get(lang, topic_variants["ru"])
    idx = _get_week_variant(seed, len(langvariants))
    return lang_variants[idx]

# ============ ПЕРСОНАЛИЗИРОВАННЫЕ СОВЕТЫ ПО ОКНАМ УДАЧИ ============
def _lucky_advice_personalized(lang: str, seed: int) -> str:
    """Генерирует персонализированные советы по использованию окон удачи."""
    ADVICE_VARIANTS = {
        "ru": [
            "Совет: используй окна для самого важного — то, что требует концентрации и свежего ума. Рутину — на остальное время. 🎯",
            "Используй эти окна для дел, которые откладываешь. Энергия в эти моменты помогает начать сложное. ⚡",
            "В эти часы твоя интуиция острее. Принимай важные решения именно в окнах удачи. 💫",
            "Планируй главные встречи и звонки на эти временные слоты — результат будет лучше. 📞",
            "Окна удачи — это не магия, это моменты, когда твоя энергия синхронизирована с внешним миром. Используй! ✨"
        ],
        "en": [
            "Tip: use windows for what matters most — things requiring focus and fresh mind. Routine for other times. 🎯",
            "Use these windows for tasks you've been postponing. Energy at these moments helps start the difficult. ⚡",
            "During these hours your intuition is sharper. Make important decisions precisely during lucky windows. 💫",
            "Schedule key meetings and calls for these time slots — results will be better. 📞",
            "Lucky windows aren't magic, they're moments when your energy is synchronized with the outer world. Use it! ✨"
        ],
    }
    variants = ADVICE_VARIANTS.get(lang, ADVICE_VARIANTS["ru"])
    idx = _get_week_variant(seed, len(variants))
    return variants[idx]

# ----------------- ДАННЫЕ ПОЛЬЗОВАТЕЛЯ -----------------
@dataclass
class UserOnboarding:
    user_id: int
    name: str
    language: str
    timezone: str
    zodiac_sign: Optional[str] = None
    birth_date: Optional[str] = None
    birth_time: Optional[str] = None
    birth_place: Optional[str] = None

# ----------------- I18N -----------------
UI = {
    "ru": {
        "WEEK": "🗓 НЕДЕЛЯ • {span}",
        "TLDR": "TL;DR: {line}",
        "RADAR": "Радар недели: {energy} (энергия) | {emotions} (эмоции)",
        "HINT": "Подсказка: нажми день или тему, чтобы раскрыть детали.",
        "THEMES": "Темы:",
        "DAYS": "Дни:",
        "BACK": "⬅️ Назад",
        "SHORT": "⭐ Важное",
        "FULL": "🍀 Окна удачи",
        "LOVE": "💖 Любовь",
        "CAREER": "💼 Карьера",
        "ENERGY": "⚡ Энергия",
        "MONEY": "💰 Деньги",
        "DAYNAMES": ["Пн","Вт","Ср","Чт","Пт","Сб","Вс"],
        "FULLMOON": "🌖 Луна — {dow}",
        "RETROJUP": "🌀 Ретроград — весь период",
        "BADGEINFOFULL": "🌖 Луна: эмоциональный фон усиливается, чувства обостряются. Хорошо для: завершения дел, наведения порядка, эмоциональных разговоров. Избегай: импульсивных решений, резких перемен.",
        "BADGEINFOJUP": "🌀 Ретроград: время пересмотра целей и планов. Хорошо для: ревизии стратегий, проверки фундамента, возвращения к старым идеям. Избегай: поспешного расширения, необдуманных вложений.",
        "SEP": " • ",
        "EXTRA": "Нажми тему ↑ и день ↓",
    },
    "en": {
        "WEEK": "🗓 WEEK • {span}",
        "TLDR": "TL;DR: {line}",
        "RADAR": "Week radar: {energy} (energy) | {emotions} (emotions)",
        "HINT": "Tip: tap a day or a theme to reveal details.",
        "THEMES": "Themes:",
        "DAYS": "Days:",
        "BACK": "⬅️ Back",
        "SHORT": "⭐ Highlights",
        "FULL": "🍀 Lucky windows",
        "LOVE": "💖 Love",
        "CAREER": "💼 Career",
        "ENERGY": "⚡ Energy",
        "MONEY": "💰 Money",
        "DAYNAMES": ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],
        "FULLMOON": "🌖 Moon — {dow}",
        "RETROJUP": "🌀 Retrograde — whole period",
        "BADGEINFOFULL": "🌖 Moon: emotional background intensifies, feelings sharpen. Good for: completing tasks, tidying up, emotional conversations. Avoid: impulsive decisions, sudden changes.",
        "BADGEINFOJUP": "🌀 Retrograde: time to review goals and plans. Good for: strategy revision, checking foundation, returning to old ideas. Avoid: hasty expansion, rash investments.",
        "SEP": " • ",
        "EXTRA": "Tap theme ↑ and day ↓",
    },
    "de": {
        "WEEK": "🗓 WOCHE • {span}",
        "TLDR": "Kurz: {line}",
        "RADAR": "Wochenradar: {energy} (Energie) | {emotions} (Emotionen)",
        "HINT": "Tipp: Tippe auf einen Tag oder ein Thema, um Details anzuzeigen.",
        "THEMES": "Themen:",
        "DAYS": "Tage:",
        "BACK": "⬅️ Zurück",
        "SHORT": "⭐ Wichtiges",
        "FULL": "🍀 Glücksfenster",
        "LOVE": "💖 Liebe",
        "CAREER": "💼 Karriere",
        "ENERGY": "⚡ Energie",
        "MONEY": "💰 Geld",
        "DAYNAMES": ["Mo","Di","Mi","Do","Fr","Sa","So"],
        "FULLMOON": "🌖 Mond — {dow}",
        "RETROJUP": "🌀 Rückläufig — ganze Periode",
        "BADGEINFOFULL": "🌖 Mond: emotionaler Hintergrund verstärkt sich, Gefühle werden schärfer. Gut für: Aufgaben abschließen, Aufräumen, emotionale Gespräche. Vermeiden: impulsive Entscheidungen, plötzliche Änderungen.",
        "BADGEINFOJUP": "🌀 Rückläufig: Zeit zur Überprüfung von Zielen und Plänen. Gut für: Strategieüberprüfung, Fundamentprüfung, Rückkehr zu alten Ideen. Vermeiden: hastige Expansion, unüberlegte Investitionen.",
        "SEP": " • ",
        "EXTRA": "Tippe Thema ↑ und Tag ↓",
    },
    "es": {
        "WEEK": "🗓 SEMANA • {span}",
        "TLDR": "Resumen: {line}",
        "RADAR": "Radar semanal: {energy} (energía) | {emotions} (emociones)",
        "HINT": "Consejo: toca un día o tema para revelar detalles.",
        "THEMES": "Temas:",
        "DAYS": "Días:",
        "BACK": "⬅️ Atrás",
        "SHORT": "⭐ Destacado",
        "FULL": "🍀 Ventanas de suerte",
        "LOVE": "💖 Amor",
        "CAREER": "💼 Carrera",
        "ENERGY": "⚡ Energía",
        "MONEY": "💰 Dinero",
        "DAYNAMES": ["Lun","Mar","Mié","Jue","Vie","Sáb","Dom"],
        "FULLMOON": "🌖 Luna — {dow}",
        "RETROJUP": "🌀 Retrógrado — todo el período",
        "BADGEINFOFULL": "🌖 Luna: el trasfondo emocional se intensifica, los sentimientos se agudizan. Bueno para: completar tareas, ordenar, conversaciones emocionales. Evitar: decisiones impulsivas, cambios repentinos.",
        "BADGEINFOJUP": "🌀 Retrógrado: tiempo para revisar objetivos y planes. Bueno para: revisión de estrategia, verificación de fundamentos, regreso a viejas ideas. Evitar: expansión apresurada, inversiones precipitadas.",
        "SEP": " • ",
        "EXTRA": "Toca tema ↑ y día ↓",
    },
    "pt": {
        "WEEK": "🗓 SEMANA • {span}",
        "TLDR": "Resumo: {line}",
        "RADAR": "Radar semanal: {energy} (energia) | {emotions} (emoções)",
        "HINT": "Dica: toque em um dia ou tema para revelar detalhes.",
        "THEMES": "Temas:",
        "DAYS": "Dias:",
        "BACK": "⬅️ Voltar",
        "SHORT": "⭐ Destaques",
        "FULL": "🍀 Janelas de sorte",
        "LOVE": "💖 Amor",
        "CAREER": "💼 Carreira",
        "ENERGY": "⚡ Energia",
        "MONEY": "💰 Dinheiro",
        "DAYNAMES": ["Seg","Ter","Qua","Qui","Sex","Sáb","Dom"],
        "FULLMOON": "🌖 Lua — {dow}",
        "RETROJUP": "🌀 Retrógrado — todo período",
        "BADGEINFOFULL": "🌖 Lua: o cenário emocional se intensifica, sentimentos se aguçam. Bom para: completar tarefas, organizar, conversas emocionais. Evitar: decisões impulsivas, mudanças repentinas.",
        "BADGEINFOJUP": "🌀 Retrógrado: tempo para revisar objetivos e planos. Bom para: revisão de estratégia, verificação de fundamentos, retorno a velhas ideias. Evitar: expansão apressada, investimentos precipitados.",
        "SEP": " • ",
        "EXTRA": "Toque tema ↑ e dia ↓",
    },
    "id": {
        "WEEK": "🗓 MINGGU • {span}",
        "TLDR": "Ringkasan: {line}",
        "RADAR": "Radar minggu: {energy} (energi) | {emotions} (emosi)",
        "HINT": "Tips: ketuk hari atau tema untuk menampilkan detail.",
        "THEMES": "Tema:",
        "DAYS": "Hari:",
        "BACK": "⬅️ Kembali",
        "SHORT": "⭐ Penting",
        "FULL": "🍀 Jendela keberuntungan",
        "LOVE": "💖 Cinta",
        "CAREER": "💼 Karier",
        "ENERGY": "⚡ Energi",
        "MONEY": "💰 Uang",
        "DAYNAMES": ["Sen","Sel","Rab","Kam","Jum","Sab","Min"],
        "FULLMOON": "🌖 Bulan — {dow}",
        "RETROJUP": "🌀 Retrograde — seluruh periode",
        "BADGEINFOFULL": "🌖 Bulan: latar belakang emosional mengintensif, perasaan mempertajam. Baik untuk: menyelesaikan tugas, merapikan, percakapan emosional. Hindari: keputusan impulsif, perubahan mendadak.",
        "BADGEINFOJUP": "🌀 Retrograde: waktu untuk meninjau tujuan dan rencana. Baik untuk: revisi strategi, memeriksa fondasi, kembali ke ide lama. Hindari: ekspansi tergesa-gesa, investasi gegabah.",
        "SEP": " • ",
        "EXTRA": "Ketuk tema ↑ dan hari ↓",
    }
}

def _safe_lang(code: str) -> str:
    code = (code or "ru").split("-")[0].lower()
    return code if code in ["ru", "en", "de", "es", "pt", "id"] else "ru"

# ----------------- НЕДЕЛЯ -----------------
def _week_span(now_utc: datetime, tz_name: str):
    tzinfo = tz.gettz(tz_name) or tz.UTC
    localnow = now_utc.astimezone(tzinfo)
    start_local = (localnow - timedelta(days=localnow.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    days_local = [start_local + timedelta(days=i) for i in range(7)]
    end_local = days_local[-1].replace(hour=23, minute=59, second=59, microsecond=0)
    return start_local, end_local, days_local

def _span_text(start_local: datetime, end_local: datetime, lang: str) -> str:
    if lang == "ru":
        if start_local.month == end_local.month:
            return f"{start_local.strftime('%-d')}–{end_local.strftime('%-d.%m.%Y')}"
        return f"{start_local.strftime('%-d.%m')}–{end_local.strftime('%-d.%m.%Y')}"
    if start_local.month == end_local.month:
        return f"{start_local.strftime('%b %-d')}–{end_local.strftime('%-d, %Y')}"
    return f"{start_local.strftime('%b %-d')}–{end_local.strftime('%b %-d, %Y')}"

def _bars(seq: List[int], high: int = 8) -> str:
    return "".join("▮" if v >= high/2 else "▯" for v in seq)

def _weekday_ru(dt_local: datetime) -> str:
    return ["Пн","Вт","Ср","Чт","Пт","Сб","Вс"][dt_local.weekday()]

def _badges_text(start_local: datetime, end_local: datetime, lang: str) -> str:
    L = UI[lang]
    # Момент ближайшего полнолуния в UTC
    nfdt_utc = ephem.Date(ephem.next_full_moon(start_local.astimezone(timezone.utc))).datetime().replace(tzinfo=timezone.utc)
    has_full = start_local.astimezone(timezone.utc) <= nfdt_utc <= end_local.astimezone(timezone.utc)
    full_badge = ""
    if has_full:
        # День недели в локальной зоне пользователя
        dow = _weekday_ru(nfdt_utc.astimezone(start_local.tzinfo)) if lang == "ru" else UI["en"]["DAYNAMES"][nfdt_utc.weekday()]
        full_badge = L["FULLMOON"].format(dow=dow)
    jup_badge = L["RETROJUP"]
    parts = [x for x in (full_badge, jup_badge) if x]
    return L["SEP"].join(parts)

# ----------------- КОНТЕНТ -----------------
def _tldr(lang: str, start_local: datetime, user_id: int, sign: str = "") -> str:
    """
    Динамический TLDR на основе недели и пользователя.
    Каждую неделю пользователь получает новый вариант текста!
    """
    seed = _get_week_seed(start_local, user_id)
    return _tldr_personalized(lang, seed, sign)


# Старые статичные тексты больше не используются - теперь используется динамическая генерация!
# См. функции _important_text_personalized() выше

# окна удачи (условные слоты для примера)
LUCKY_WINDOWS = {
    "ru": [
        ("10:30–12:00", "старт/встречи"),
        ("16:40–18:10", "финализация/фидбек"),
        ("20:10–20:40", "личные дела"),
    ],
    "en": [
        ("10:30–12:00", "kickoff/meetings"),
        ("16:40–18:10", "finalize/feedback"),
        ("20:10–20:40", "personal matters"),
    ],
    "de": [
        ("10:30–12:00", "Start/Meetings"),
        ("16:40–18:10", "Abschluss/Feedback"),
        ("20:10–20:40", "persönliche Dinge"),
    ],
    "es": [
        ("10:30–12:00", "inicio/reuniones"),
        ("16:40–18:10", "finalizar/retroalimentación"),
        ("20:10–20:40", "asuntos personales"),
    ],
    "pt": [
        ("10:30–12:00", "início/reuniões"),
        ("16:40–18:10", "finalizar/feedback"),
        ("20:10–20:40", "assuntos pessoais"),
    ],
    "id": [
        ("10:30–12:00", "mulai/rapat"),
        ("16:40–18:10", "finalisasi/umpan balik"),
        ("20:10–20:40", "urusan pribadi"),
    ],
}

# LUCKY_WINDOWS остаётся без изменений - это временные слоты
LUCKY_WINDOWS = {
    "ru": [
        ("10:30–12:00", "старт/встречи"),
        ("16:40–18:10", "финализация/фидбек"),
        ("20:10–20:40", "личные дела"),
    ],
    "en": [
        ("10:30–12:00", "kickoff/meetings"),
        ("16:40–18:10", "finalize/feedback"),
        ("20:10–20:40", "personal matters"),
    ],
    "de": [
        ("10:30–12:00", "Start/Meetings"),
        ("16:40–18:10", "Abschluss/Feedback"),
        ("20:10–20:40", "persönliche Dinge"),
    ],
    "es": [
        ("10:30–12:00", "inicio/reuniones"),
        ("16:40–18:10", "finalizar/retroalimentación"),
        ("20:10–20:40", "asuntos personales"),
    ],
    "pt": [
        ("10:30–12:00", "início/reuniões"),
        ("16:40–18:10", "finalizar/feedback"),
        ("20:10–20:40", "assuntos pessoais"),
    ],
    "id": [
        ("10:30–12:00", "mulai/rapat"),
        ("16:40–18:10", "finalisasi/umpan balik"),
        ("20:10–20:40", "urusan pribadi"),
    ],
}

def _content_for(topic: str, day_idx: int, mode: str, lang: str, start_local: datetime, user_id: int, sign: str = "") -> List[str]:
    """
    Генерирует контент для темы с динамической персонализацией.
    Тексты меняются каждую неделю для каждого пользователя!
    """
    L = UI[lang]
    dayname = L["DAYNAMES"][day_idx]
    topic_title = {"love":L["LOVE"],"career":L["CAREER"],"energy":L["ENERGY"],"money":L["MONEY"]}[topic]

    if mode == "short":  # ⭐ Важное
        seed = _get_week_seed(start_local, user_id)
        line = _important_text_personalized(lang, topic, seed, sign)
        return [f"{dayname} • {topic_title}", line]

    # 🍀 Окна удачи
    slots = LUCKY_WINDOWS[lang]
    bullet = "• "
    lines = [f"{dayname} • {topic_title} — {L['FULL']}"]
    for t, hint in slots[:2]:  # 2 лучших окна
        lines.append(f"{bullet}{t} — {hint}")
    
    # Добавляем персонализированный совет по окнам удачи
    seed = _get_week_seed(start_local, user_id)
    lines.append(_lucky_advice_personalized(lang, seed))
    return lines

# ----------------- КЛАВИАТУРА -----------------
def _make_kb(lang: str, sel_topic: str, sel_day: int, mode: str) -> InlineKeyboardMarkup:
    L = UI[lang]

    roverview = [[InlineKeyboardButton(text="🔮 Гороскоп на неделю", callback_data="main:week")]]

    r_badges = [[
        InlineKeyboardButton(text=("🌖 Луна" if lang=="ru" else "🌖 Moon"), callback_data="week:badge:full"),
        InlineKeyboardButton(text=("🌀 Ретроград" if lang=="ru" else "🌀 Retrograde"), callback_data="week:badge:jup"),
    ]]
    r_topics1 = [
        InlineKeyboardButton(text=L["LOVE"],   callback_data="week:topic:love"),
        InlineKeyboardButton(text=L["CAREER"], callback_data="week:topic:career"),
    ]
    r_topics2 = [
        InlineKeyboardButton(text=L["ENERGY"], callback_data="week:topic:energy"),
        InlineKeyboardButton(text=L["MONEY"],  callback_data="week:topic:money"),
    ]
    r_modes = [
        InlineKeyboardButton(text=L["SHORT"], callback_data="week:mode:short"),
        InlineKeyboardButton(text=L["FULL"],  callback_data="week:mode:full"),
    ]
    r_back = [InlineKeyboardButton(text=L["BACK"], callback_data="main:menu")]
    return InlineKeyboardMarkup(
        inline_keyboard=roverview + r_badges + [r_topics1] + [r_topics2] + [r_modes] + [r_back]
    )

# ----------------- РЕНДЕР -----------------
def _bars_pair() -> Tuple[str, str]:
    energy_seq  = [6, 7, 8, 5, 7, 6, 4]
    emotion_seq = [4, 6, 5, 6, 7, 5, 6]
    def bars(seq): return "".join("▮" if v >= 4 else "▯" for v in seq)
    return bars(energy_seq), bars(emotion_seq)

def _render_section(section: str, user: UserOnboarding, lang: str) -> str:
    """Генерирует детальный текст для раздела (love, career, energy, money)"""
    # Безопасно получаем zodiac_sign с обработкой None
    zodiac_sign_raw = getattr(user, 'zodiac_sign', None)
    sign = (zodiac_sign_raw.lower() if zodiac_sign_raw else None) or 'aquarius'
    name = getattr(user, 'name', 'Friend').strip().title()
    
    # Получаем переведенные названия знака и стихии
    sign_translated = SIGN_NAMES.get(lang, SIGN_NAMES.get('en', {})).get(sign, sign.title())
    
    # Эмодзи знаков зодиака
    signemojimap = {
        "aries":"♈","taurus":"♉","gemini":"♊","cancer":"♋","leo":"♌",
        "virgo":"♍","libra":"♎","scorpio":"♏","sagittarius":"♐",
        "capricorn":"♑","aquarius":"♒","pisces":"♓",
    }
    signemoji = signemojimap.get(sign, "✨")
    sign_emoji = signemoji  # Алиас для совместимости
    
    # Определяем стихию
    element_map = {
        "aries":"fire","leo":"fire","sagittarius":"fire",
        "taurus":"earth","virgo":"earth","capricorn":"earth",
        "gemini":"air","libra":"air","aquarius":"air",
        "cancer":"water","scorpio":"water","pisces":"water",
    }
    element = element_map.get(sign, "air")
    elem = element  # Короткий алиас для использования в текстах
    
    # Получаем переведенное название стихии
    element_translated = ELEMENT_NAMES.get(lang, ELEMENT_NAMES.get('en', {})).get(element, element.title())
    
    # Эмодзи стихий
    elementemojimap = {
        "fire": "🔥",
        "earth": "🌍", 
        "air": "💨",
        "water": "💧",
    }
    elememoji = elementemojimap.get(element, "✨")
    elem_emoji = elememoji  # Алиас для совместимости
    
    # Для раздела "astrofacts" НЕ создаём отдельную логику - используем sections_map ниже
    
    # Для раздела "overview" - краткий обзор (уже показывается в main:week)
    if section == "overview":
        return render_week_horoscope(user, datetime.utcnow())
    
    # Тексты разделов на русском
    sections_ru = {
 "love": f"""❤️ ЛЮБОВЬ И ОТНОШЕНИЯ
для тебя, {name} • {sign_emoji} <i>{sign_translated}</i> • {elem_emoji} <i>{element_translated}</i>

💫 Общая энергия недели

{name}, эта неделя принесёт <b>интересные повороты</b> в твоей личной жизни! Твоя стихия <i>{element_translated}</i> влияет на то, как ты выстраиваешь близость. Как представитель знака <i>{sign_translated}</i>, ты чувствуешь эмоциональные течения особенно остро. Для знаков стихии {element_translated} сейчас важно не форсировать события, а дать отношениям развиваться естественно.

🌱 Понедельник-вторник: Время откровенности

{name}, понедельник и вторник — время <b>откровенных разговоров</b>. Если что-то давно хотел(а) сказать партнёру, но откладывал(а) — сейчас момент! Слова находятся легко, и партнёр готов слушать. Твой знак <i>{sign_translated}</i> дарит тебе сейчас особую способность к искренности без драматизма.

Среда может принести небольшое напряжение — не принимай близко к сердцу мелкие недопонимания. Стихия {element_translated} учит тебя гибкости в отношениях.

⭐ Астрофакт: В понедельник Луна формирует гармоничный аспект с Венерой — планетой любви. Это создаёт атмосферу открытости и понимания.

💞 Четверг-пятница: Пик гармонии

Четверг и пятница — <b>самые гармоничные дни</b> для близости! {name}, эмоции становятся мягче, легче находить общий язык. Это отличное время для романтических встреч, совместных планов или просто качественного времени вдвоём.

Как <i>{sign_translated}</i>, ты сейчас особенно притягательна для партнёра. Твоя стихия {element_translated} раскрывается во всей красе. Если ты в поиске — эти дни <b>благоприятны для новых знакомств</b>.

🌈 Выходные: Время осмысления

Суббота может быть чуть хаотичной — много внешнего шума, отвлекающих факторов. {name}, лучше провести время в спокойной обстановке, чем в шумной компании.

Воскресенье — день для подведения итогов: что работает в отношениях, что требует внимания, что стоит изменить. Знак <i>{sign_translated}</i> даёт тебе мудрость видеть вещи ясно.

🔮 Совет астролога

{name}, не пытайся контролировать чувства — ни свои, ни чужие. Позволь отношениям быть такими, какие они есть. Твоя стихия {element_translated} напоминает: <b>искренность ценнее идеального поведения</b>. Как <i>{sign_translated}</i>, ты знаешь это интуитивно.""",
 
 "career": f"""💼 КАРЬЕРА И ПРОЕКТЫ
для тебя, {name} • {sign_emoji} <i>{sign_translated}</i> • {elem_emoji} <i>{element_translated}</i>

💫 Общая картина

{name}, профессиональная сфера на этой неделе требует от тебя <b>сосредоточенности и последовательности</b>. Твой знак <i>{sign_translated}</i> даёт тебе особые сильные стороны в работе. Стихия {element_translated} определяет твой подход к задачам — используй это на полную!

🌱 Понедельник-вторник: Расчистка завалов

Начало недели — время для <b>расчистки завалов</b>. {name}, старые задачи, которые висят месяцами, сейчас легко закрываются. Не откладывай — выдели пару часов и разберись с накопившимся.

Вторник принесёт отклики на твои предыдущие усилия: результаты, письма, решения. Знак <i>{sign_translated}</i> особенно эффективен в начале недели для завершения старого.

⭐ Астрофакт: Меркурий — планета коммуникаций — во вторник образует гармоничный аспект с Юпитером. Это благоприятное время для подписания контрактов и переговоров о повышении.

💼 Среда-четверг: Активные коммуникации

Середина недели — период <b>активных коммуникаций</b>. Встречи, переговоры, согласования. {name}, будь точен в формулировках, фиксируй договорённости письменно.

Четверг — отличный день для детальной проработки процессов. Твоя стихия {element_translated} помогает тебе видеть важные детали. Как <i>{sign_translated}</i>, ты сейчас особенно убедителен в переговорах.

🎯 Пятница-воскресенье: Завершение и стратегия

Пятница <b>благоприятна для завершения начатого</b>. {name}, то, что требовало финального рывка — сейчас закрывается. Суббота — день для осторожности: не принимай поспешных решений, особенно если речь о крупных изменениях.

Воскресенье — время для стратегии: куда двигаться дальше, какие приоритеты выбрать. Стихия {element_translated} подсказывает правильное направление.

🔮 Совет астролога

{name}, <b>фокусируйся на качестве, а не на количестве</b>. Лучше сделать три дела отлично, чем десять — кое-как. Делегируй то, что не требует твоего личного участия. Знак <i>{sign_translated}</i> учит мудрости в расстановке приоритетов.""",
 
 "health": f""" ЗДОРОВЬЕ И САМОЧУВСТВИЕ
для тебя, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Энергетическая карта недели
{name}, твоя стихия — {element} , и это определяет, как ты восстанавливаешь силы. Для {element_translated}-знаков сейчас важно следить за балансом активности и отдыха ️.

⚡ <b>Понедельник-среда</b>: Высокая активность
Начало недели — период высокой активности. {name}, энергии много, хочется всё успеть . Это хорошо, но не переоценивай свои возможности! Среда может принести небольшой спад — это нормально, просто дай себе передышку .

⭐ Астрофакт: В среду Луна переходит в фазу роста — это естественный период подъёма жизненных сил. Твоё тело чувствует этот ритм на клеточном уровне.

💪 Четверг-пятница: Пик ресурса
Четверг-пятница — самые ресурсные дни! Если нужно сделать что-то требующее сил и концентрации — планируй на эти дни. {name}, физическая активность сейчас особенно полезна: спорт , прогулки , танцы — всё, что заставляет тело двигаться.

🧘 Как восстанавливать силы
{name}, твоя стихия — {element}. Это определяет, что тебе нужно для восстановления. Не пытайся копировать чужие методы — слушай своё тело.

Для {element_translated}-знаков работает: {"активность и движение — чем больше двигаешься, тем больше энергии появляется. Спорт, танцы, новые места — это твоё топливо " if element == "fire" else "отдых и комфорт — тебе нужен настоящий покой. Тёплая ванна, массаж, вкусная еда, мягкая постель — это твоё восстановление " if element == "earth" else "общение и смена обстановки — тебе нужны новые впечатления и разговоры. Встречи с друзьями, интересные лекции, путешествия — это заряжает тебя " if element == "air" else "уединение и близость с природой — тебе нужна тишина и контакт с водой. Прогулки у моря, время наедине с собой, медитация — это твой источник сил "}.

🌙 <b>Выходные</b>: Внимание к телу
Суббота — день для внимания к телу. {name}, прислушайся к сигналам: что болит , что напряжено, что требует заботы. Воскресенье — время для планирования следующей недели с учётом энергетических ресурсов .

🔮 Совет астролога
{name}, сон , вода , движение — три кита здоровой энергетики. Не экономь на них!""",
 
 "money": f""" ДЕНЬГИ И РЕСУРСЫ
для тебя, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Финансовая погода
{name}, эта неделя не про резкие финансовые прорывы , а про грамотное управление тем, что есть. Твой знак — {sign}, и у тебя есть особое отношение к деньгам, характерное для этого знака .

🔍 Понедельник-среда: Ревизия
Начало недели — время для ревизии расходов. {name}, посмотри внимательно, куда уходят деньги . Возможно, есть подписки, которыми не пользуешься, или траты, которых можно избежать. Среда — хороший день для оплаты счетов и закрытия финансовых обязательств.

⭐ Астрофакт: Во вторник Меркурий образует благоприятный аспект с Сатурном — планетой структуры и ответственности. Это отличное время для финансового планирования и долгосрочных решений.

💼 Четверг-пятница: Переговоры
Середина недели благоприятна для переговоров о деньгах: зарплата , гонорары, цены. {name}, будь конкретен в цифрах, фиксируй договорённости . Пятница может принести небольшой приятный бонус или возврат долга.

🌙 <b>Выходные</b>: Планирование
Выходные — не лучшее время для крупных покупок или финансовых решений . Особенно суббота — много эмоций, мало трезвого расчёта. Воскресенье — день для планирования финансов на следующую неделю или месяц .

💎 О накоплениях
{name}, если есть возможность — отложи хотя бы небольшую сумму. Не обязательно много, главное — регулярность ⏰. Даже 5-10% от дохода через год превратятся в приличную подушку ️.

🔮 Совет астролога
{name}, деньги любят внимание и уважение . Веди учёт доходов и расходов — хотя бы примерный. Это даёт контроль и спокойствие.""",
 
 "energy": f""" ЭНЕРГИЯ И ЖИЗНЕННАЯ СИЛА
для тебя, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Энергетический прогноз недели
{name}, твоя стихия — {element} , и это ключ к пониманию твоих энергетических ритмов! Для {element_translated}-знаков эта неделя станет временем важных открытий о собственных ресурсах .

🚀 Понедельник-вторник: Высокий старт
Начало недели принесёт прилив энергии. {name}, ты почувствуешь, что можешь свернуть горы ️! Это правда, но не обманывайся — ресурс не бесконечен. Используй эти дни для самых важных задач, требующих концентрации и усилий .

⭐ Астрофакт: В понедельник Марс — планета действия и энергии — образует гармоничный аспект с Солнцем. Это даёт прилив жизненных сил и желание действовать.

⚖️ <b>Среда-четверг</b>: Точка равновесия
Середина недели — время баланса. Энергия стабильна, но уже не бьёт через край. {name}, это идеальное время для ритмичной работы без рывков . Твой знак {sign_translated} сейчас особенно чувствителен к перегрузкам — помни об этом!

🔥 <b>Пятница</b>: Пик активности
Пятница может стать самым продуктивным днём недели! Если нужно финишировать проект , провести важную встречу или сделать что-то требующее максимум энергии — планируй на пятницу. {name}, твоя стихия {element_translated} в этот день особенно благоприятна для активных действий .

🌙 <b>Выходные</b>: Время восстановления
Выходные — не для подвигов. {name}, организм сигнализирует о необходимости отдыха . Слушай эти сигналы! Для {sign_translated}-знаков восстановление критично важно. Качественный отдых в выходные определит продуктивность следующей недели .

💡 <b>Что поддержит энергию</b>:
• Для {element}-стихии: движение , свежий воздух ️, вода (не меньше 1.5л в день)
• Сон 7-8 часов (не экономь на этом, {name}!) 
• Перерывы каждые 90 минут работы ⏸️
• Контакт с природой (даже 15 минут в парке имеют значение)

🔮 Совет от астролога
{name}, энергия — это не то, что нужно тратить до последней капли . Это ресурс, который нужно мудро инвестировать . Лучше сделать меньше, но остаться в ресурсе, чем выгореть к середине недели .""",
 
 "advice": f""" ГЛАВНЫЕ СОВЕТЫ НЕДЕЛИ
для тебя, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Твой знак и его особенности
{name}, ты — {sign}, и у тебя есть свои уникальные сильные стороны! Стихия {element_translated} определяет, как ты взаимодействуешь с миром .

🎯 Что делать на этой неделе
1️⃣ Приоритеты: {name}, не пытайся успеть всё! Выбери 2-3 ключевые задачи и сфокусируйся на них . Остальное подождёт.

2️⃣ Коммуникация: Середина недели (вторник-четверг) — лучшее время для важных разговоров . Твои слова будут услышаны, а идеи — поняты правильно .

3️⃣ Решения: Избегай принятия важных решений в субботу ️. Слишком много эмоций и мало ясности. {name}, отложи на понедельник!

4️⃣ Отдых: Даже если чувствуешь прилив сил , не забывай про восстановление. 7-8 часов сна — не роскошь, а необходимость.

5️⃣ Отношения: Пятница — идеальный день для того, чтобы наладить контакт с теми, с кем были недопонимания . {name}, эмоции сейчас мягче, слова находятся легче .

⭐ Астрофакт: В пятницу Венера образует гармоничный аспект с Нептуном — это усиливает эмпатию, понимание и способность прощать.

⚠️ Чего избегать
• Не распыляйся на мелкие задачи в начале недели 
• Не игнорируй интуицию — если что-то кажется не так, скорее всего, так и есть 
• Не экономь на инструментах и помощи, которые реально ускоряют работу ️

💎 Мантра недели
"{name}, я выбираю главное, отпускаю второстепенное и доверяю своему ритму." 

🔮 P.S. от астролога
{name}, помни: гороскоп — это не жёсткий сценарий, а подсказка . Твои действия и выборы определяют результат. Используй астрологию как инструмент осознанности , а не как оправдание пассивности!""",

 "astrofacts": f"""⭐ АСТРОФАКТЫ НЕДЕЛИ
для тебя, {name} • {sign_emoji} <i>{sign_translated}</i> • {elem_emoji} <i>{element_translated}</i>

🌟 Планетарные влияния этой недели

{name}, давай разберёмся, какие планеты работают на тебя на этой неделе и как максимально эффективно использовать их энергию!

🌙 Луна и твоя эмоциональная сфера

В понедельник и вторник Луна проходит через знак, гармоничный для <i>{sign_translated}</i>. Это означает, что твоя интуиция обострена, эмоции стабильны, а решения даются легко. {name}, используй эти дни для важных выборов — не ошибёшься!

В среду Луна переходит в фазу роста. Для {element_translated}-знаков это время естественного нарастания жизненных сил. Если чувствовал(а) спад, после среды энергия вернётся.

⭐ <b>Астрофакт</b>: Луна проходит полный цикл за 29.5 дней, но её влияние на каждый знак зодиака меняется каждые 2-3 дня. Как представитель знака <i>{sign_translated}</i>, ты особенно чувствителен к лунным транзитам!

💫 Меркурий и коммуникации

Меркурий — планета общения и договорённостей — на этой неделе особенно благосклонен к <i>{sign_translated}</i>. Во вторник он образует гармоничный аспект с Юпитером (планетой удачи и расширения).

Что это значит для тебя, {name}? Твои слова обретут вес. Предложения будут приняты. Идеи найдут отклик. Вторник и четверг — идеальные дни для переговоров, презентаций, важных разговоров.

⭐ <b>Астрофакт</b>: Меркурий — самая быстрая планета Солнечной системы, он совершает полный оборот вокруг Солнца всего за 88 дней! Поэтому его влияние меняется часто, но это даёт возможность часто ловить благоприятные моменты.

⚡ Марс и твоя активность

Марс — планета действия — в понедельник образует сильный аспект с Солнцем. {name}, это даёт прилив решимости и желания действовать! Для {element_translated}-знаков это особенно заметно — используй понедельник для старта важных дел.

Но осторожнее в субботу! Марс войдёт в напряжённый аспект с Сатурном. Этот день не для рискованных действий и резких движений. Лучше направь энергию на планирование, а не на реализацию.

⭐ <b>Астрофакт</b>: Марс проводит в каждом знаке зодиака примерно 6-7 недель. Когда Марс транзитирует твой знак или стихию {element}, ты чувствуешь особый прилив сил и желания действовать!

💝 Венера и отношения

Венера — планета любви — в четверг и пятницу проходит через сектор, благоприятный для {element_translated}-знаков. {name}, эти дни идеальны для близости, романтики, примирения! Если нужно наладить отношения или признаться в чувствах — выбирай четверг или пятницу.

⭐ <b>Астрофакт</b>: Венера и Марс — единственные планеты, названные в честь богов любви и войны. Их аспекты между собой создают либо гармонию в отношениях, либо страсть и конфликты. На этой неделе они в нейтральных отношениях — спокойствие и стабильность в любви!

🪐 Юпитер и твоя удача

Юпитер — планета расширения и возможностей — всю неделю находится в благоприятном положении для знака <i>{sign_translated}</i>. {name}, это значит, что случайные встречи могут оказаться судьбоносными, а мелкие решения — иметь большие последствия.

Будь внимателен к знакам судьбы: повторяющиеся числа, неожиданные звонки, случайные встречи. Твоя стихия {element_translated} делает тебя особенно восприимчивым к таким подсказкам!

⭐ <b>Астрофакт</b>: Юпитер — самая большая планета Солнечной системы! Он настолько велик, что в него поместились бы все остальные планеты вместе взятые. В астрологии его влияние тоже "большое" — он приносит рост, расширение и удачу!

🔮 Как использовать эту информацию

{name}, астрология — это не магия, это знание ритмов. Планеты не диктуют, они подсказывают благоприятные моменты. Твои действия определяют результат, планеты лишь создают фон.

Используй начало недели для активных действий, середину — для коммуникаций, конец — для завершений и рефлексии. И помни: как <i>{sign_translated}</i> стихии {element}, ты обладаешь уникальной способностью чувствовать энергетические потоки. Доверяй своей интуиции — она тебя не подведёт! ✨"""
    }
    
    # Тексты на английском
    sections_en = {
 "love": f"""️ LOVE & RELATIONSHIPS
for you, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 This week's energy
{name}, this week brings interesting turns in your personal life! Your element is {element} , which influences how you build intimacy. For {element} signs, it's important not to force things, but let relationships develop naturally .

🌱 <b>Monday-Tuesday</b>: Time for honesty
{name}, Monday and Tuesday are perfect for honest conversations . If you've been wanting to say something to your partner but kept postponing — now's the time! Words come easily, and your partner is ready to listen . Wednesday might bring slight tension — don't take small misunderstandings too personally.

⭐ Astrofact: On Monday, the Moon forms a harmonious aspect with Venus — the planet of love. This creates an atmosphere of openness and understanding.

💞 Thursday-Friday: Harmony peak
Thursday and Friday are the most harmonious days for closeness! Emotions become softer, easier to find common ground. {name}, great time for romantic dates , joint plans or simply quality time together. If you're single — these days are favorable for new connections .

🌈 Weekend: Reflection time
Saturday might feel a bit chaotic — lots of external noise and distractions. {name}, better to spend time in a calm setting than in a noisy crowd. Sunday is a day for reflection: what works in your relationships, what needs attention, what's worth changing .

🔮 Astrologer's advice
{name}, don't try to control feelings — neither yours nor others'. Let relationships be what they are. Sincerity is more valuable than perfect behavior right now .""",
 
 "career": f""" CAREER & PROJECTS
for you, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Overall picture
{name}, your professional sphere this week requires focus and consistency! Your sign is {sign_translated}, giving you unique strengths at work . Use them fully!

🌱 <b>Monday-Tuesday</b>: Clear backlogs
Early week is time to clear backlogs. {name}, old tasks that have been hanging for months close easily now . Don't postpone — allocate a couple hours and deal with accumulated work. Tuesday brings responses to your previous efforts: results , emails , decisions.

⭐ Astrofact: Mercury — planet of communication and agreements — forms a harmonious aspect with Jupiter on Tuesday. This is a favorable time for signing contracts and negotiating raises.

💼 Wednesday-Thursday: Active communication
Midweek is a period of active communication. Meetings, negotiations, agreements . {name}, be precise in wording, document agreements. Thursday is great for detailed process work. Organize your documents , tasks, and plans.

🎯 <b>Friday-Sunday</b>: Completion and strategy
Friday favors completion. {name}, what needed a final push — closes now . Saturday is a day for caution: don't make hasty decisions, especially about major changes. Sunday is time for strategy: where to move next, which priorities to choose ️.

🔮 Astrologer's advice
{name}, focus on quality, not quantity. Better to do three things excellently than ten poorly. Delegate what doesn't require your personal involvement .""",
 
 "health": f""" HEALTH & WELLBEING
for you, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Week's energy map
{name}, your element is {element} , determining how you restore energy. For {element} signs, it's important to monitor the balance between activity and rest ️.

 Monday-Wednesday: High activity
Early week is a period of high activity. {name}, lots of energy, wanting to accomplish everything . That's good, but don't overestimate your capacity! Wednesday might bring a small dip — that's normal, just give yourself a break .

⭐ Astrofact: On Wednesday, the Moon transitions to waxing phase — a natural period of rising vitality. Your body feels this rhythm at cellular level.

💪 Thursday-Friday: Resource peak
Thursday-Friday are the most resourceful days! If you need to do something requiring strength and concentration — plan for these days. {name}, physical activity is especially beneficial now: sports , walks , dancing — anything that gets your body moving.

🧘 Important about recovery
{name}, your element is {element}. This determines what you need for recovery. Don't try to copy others' methods — listen to your body.

For {element} signs works: {"activity and movement — the more you move, the more energy appears. Sports, dancing, new places — this is your fuel " if element == "fire" else "rest and comfort — you need real peace. Warm bath, massage, delicious food, soft bed — this is your recovery " if element == "earth" else "communication and change of scenery — you need new impressions and conversations. Meetings with friends, interesting lectures, travel — this charges you " if element == "air" else "solitude and closeness with nature — you need silence and contact with water. Walks by the sea, time alone, meditation — this is your source of strength "}.

🌙 <b>Weekend</b>: Body attention
Saturday is a day to pay attention to your body. {name}, listen to signals: what hurts , what's tense, what needs care. Sunday is time to plan next week considering your energy resources .

🔮 Astrologer's advice
{name}, sleep , water , movement — three pillars of healthy energy. Don't skimp on them!""",
 
 "money": f""" MONEY & RESOURCES 
for you, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Financial weather
{name}, this week isn't about sudden financial breakthroughs , but about smart management of what you have. Your sign is {sign_translated}, and you have a special relationship with money characteristic of this sign .

🔍 Monday-Wednesday: Expense review
Early week is time for expense review. {name}, look carefully at where money goes . Perhaps there are subscriptions you don't use, or expenses you can avoid. Wednesday is good for paying bills and closing financial obligations.

⭐ Astrofact: On Tuesday, Mercury forms a favorable aspect with Saturn — planet of structure and responsibility. This is excellent time for financial planning and long-term decisions.

💼 Thursday-Friday: Negotiations
Midweek favors money negotiations: salary , fees, prices. {name}, be specific with numbers, document agreements . Friday might bring a small pleasant bonus or debt return.

🌙 <b>Weekend</b>: Planning
Weekend isn't the best time for major purchases or financial decisions . Especially Saturday — lots of emotions, little sober calculation. Sunday is a day for planning finances for the next week or month .

💎 About savings
{name}, if possible — set aside at least a small amount. Doesn't have to be much, regularity is key ⏰. Even 5-10% of income will turn into a decent cushion in a year ️.

🔮 Astrologer's advice
{name}, money loves attention and respect . Track your income and expenses — at least roughly. This gives control and peace of mind.""",
 
 "energy": f""" ENERGY & VITAL FORCE
for you, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Week's energy forecast
{name}, your element is {element} , and this is the key to understanding your energy rhythms! For {element} signs, this week will be a time of important discoveries about your own resources .

🚀 Monday-Tuesday: High start
Early week brings an energy surge. {name}, you'll feel like you can move mountains ️! It's true, but don't be fooled — the resource isn't endless. Use these days for the most important tasks requiring focus and effort .

⭐ Astrofact: On Monday, Mars — planet of action and energy — forms a harmonious aspect with the Sun. This gives a surge of vitality and desire to act.

️ Wednesday-Thursday: Balance point
Midweek is time for equilibrium. Energy is stable but no longer overflowing. {name}, this is perfect time for rhythmic work without rushes . Your sign {sign} is especially sensitive to overload now — remember this!

🔥 <b>Friday</b>: Peak activity
Friday might become the most productive day of the week! If you need to finish a project , have an important meeting or do something requiring maximum energy — plan for Friday. {name}, your {element} element is especially favorable for active actions this day .

🌙 <b>Weekend</b>: Recovery time
Weekends aren't for heroics. {name}, your body signals the need for rest . Listen to these signals! For {sign} signs, recovery is critically important. Quality rest on weekends determines next week's productivity .

💡 <b>What will support energy</b>:
• For {element} element: movement , fresh air ️, water (at least 1.5L per day)
• Sleep 7-8 hours (don't skimp on this, {name}!) 
• Breaks every 90 minutes of work ⏸️
• Contact with nature (even 15 minutes in the park matters)

🔮 Advice from astrologer
{name}, energy isn't something to spend to the last drop . It's a resource that needs to be wisely invested . Better to do less but stay resourced than burn out by midweek .""",
 
 "advice": f""" MAIN WEEKLY ADVICE
for you, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Your sign and its features
{name}, you're {sign}, and you have your own unique strengths! The {element} element determines how you interact with the world .

🎯 What to do this week
1️⃣ Priorities: {name}, don't try to do everything! Choose 2-3 key tasks and focus on them . Everything else can wait.

2️⃣ Communication: Midweek (Tuesday-Thursday) is the best time for important conversations . Your words will be heard, and ideas understood correctly .

3️⃣ Decisions: Avoid making important decisions on Saturday ️. Too many emotions and little clarity. {name}, postpone until Monday!

4️⃣ Rest: Even if you feel energized , don't forget about recovery. 7-8 hours of sleep isn't luxury, it's necessity.

5️⃣ Relationships: Friday is ideal for reconnecting with those you had misunderstandings with . {name}, emotions are softer now, words come easier .

⭐ Astrofact: On Friday, Venus forms a harmonious aspect with Neptune — this enhances empathy, understanding and ability to forgive.

️ What to avoid
• Don't scatter on small tasks early in the week 
• Don't ignore intuition — if something feels off, it probably is 
• Don't skimp on tools and help that truly speed up work ️

💎 Week's mantra
"{name}, I choose what's essential, let go of what's secondary, and trust my rhythm." 

🔮 P.S. from astrologer
{name}, remember: horoscope isn't a rigid script, but a hint . Your actions and choices determine the outcome. Use astrology as a tool for awareness , not as an excuse for passivity!""",

 "astrofacts": f"""⭐ WEEK'S ASTROFACTS
for you, {name} • {sign_emoji} <i>{sign_translated}</i> • {elem_emoji} <i>{element_translated}</i>

🌟 This week's planetary influences

{name}, let's understand which planets are working for you this week and how to use their energy most effectively!

🌙 The Moon and your emotional sphere

On Monday and Tuesday, the Moon passes through a sign harmonious for <i>{sign}</i>. This means your intuition is sharp, emotions are stable, and decisions come easily. {name}, use these days for important choices — you won't go wrong!

On Wednesday, the Moon transitions to the waxing phase. For {element} signs, this is a time of natural increase in life force. If you've felt a decline, energy will return after Wednesday.

⭐ <b>Astrofact</b>: The Moon completes a full cycle in 29.5 days, but its influence on each zodiac sign changes every 2-3 days. As a representative of <i>{sign}</i>, you're especially sensitive to lunar transits!

💫 Mercury and communications

Mercury — the planet of communication and agreements — is particularly favorable to <i>{sign}</i> this week. On Tuesday, it forms a harmonious aspect with Jupiter (the planet of luck and expansion).

What does this mean for you, {name}? Your words will carry weight. Proposals will be accepted. Ideas will find resonance. Tuesday and Thursday are ideal days for negotiations, presentations, and important conversations.

⭐ <b>Astrofact</b>: Mercury is the fastest planet in the Solar System, completing a full orbit around the Sun in just 88 days! Therefore, its influence changes frequently, giving you many opportunities to catch favorable moments.

⚡ Mars and your activity

Mars — the planet of action — forms a strong aspect with the Sun on Monday. {name}, this brings a surge of determination and desire to act! For {element} signs, this is especially noticeable — use Monday to start important matters.

But be careful on Saturday! Mars will enter a tense aspect with Saturn. This day is not for risky actions and sudden moves. Better direct your energy toward planning rather than implementation.

⭐ <b>Astrofact</b>: Mars spends about 6-7 weeks in each zodiac sign. When Mars transits your sign or element {element}, you feel a special surge of strength and desire to act!

💝 Venus and relationships

Venus — the planet of love — passes through a sector favorable for {element} signs on Thursday and Friday. {name}, these days are ideal for closeness, romance, and reconciliation! If you need to mend relationships or confess feelings — choose Thursday or Friday.

⭐ <b>Astrofact</b>: Venus and Mars are the only planets named after gods of love and war. Their aspects to each other create either harmony in relationships or passion and conflicts. This week they're in neutral relations — peace and stability in love!

🪐 Jupiter and your luck

Jupiter — the planet of expansion and opportunities — is in a favorable position for <i>{sign}</i> all week long. {name}, this means random meetings might turn out to be fateful, and small decisions could have big consequences.

Pay attention to signs from fate: repeating numbers, unexpected calls, chance encounters. Your element {element} makes you especially receptive to such hints!

⭐ <b>Astrofact</b>: Jupiter is the largest planet in the Solar System! It's so big that all other planets could fit inside it combined. In astrology, its influence is also "big" — it brings growth, expansion, and luck!

🔮 How to use this information

{name}, astrology isn't magic — it's knowledge of rhythms. Planets don't dictate, they suggest favorable moments. Your actions determine the outcome; planets merely create the background.

Use the beginning of the week for active actions, the middle for communications, and the end for completions and reflection. And remember: as a <i>{sign}</i> of {element} element, you possess a unique ability to sense energy flows. Trust your intuition — it won't let you down! ✨"""
    }
    
    # Тексты на испанском
    sections_es = {
        "love": f"""❤️ AMOR Y RELACIONES
para ti, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Energía general de la semana
{name}, esta semana traerá giros interesantes en tu vida personal. Tu elemento es {elem}, y esto influye en cómo construyes intimidad. Para signos de {elem}, es importante no forzar eventos, sino dejar que las relaciones se desarrollen naturalmente.

🌱 <b>Lunes-martes</b>: Tiempo de honestidad
{name}, lunes y martes son perfectos para conversaciones honestas. Si has querido decir algo a tu pareja pero lo has pospuesto, ahora es el momento. Las palabras vienen fácilmente, y tu pareja está lista para escuchar. El miércoles puede traer ligera tensión, no tomes los pequeños malentendidos demasiado personal.

⭐ Astrofact: El lunes, la Luna forma un aspecto armonioso con Venus, el planeta del amor. Esto crea una atmósfera de apertura y comprensión.

💞 Jueves-viernes: Pico de armonía
Jueves y viernes son los días más armoniosos para la cercanía. Las emociones se suavizan, es más fácil encontrar un terreno común. {name}, es un gran momento para citas románticas, planes conjuntos o simplemente tiempo de calidad juntos. Si estás soltero/a, estos días son favorables para nuevas conexiones.

🌈 Fin de semana: Tiempo de reflexión
El sábado puede sentirse un poco caótico, mucho ruido externo y distracciones. {name}, mejor pasar tiempo en un entorno tranquilo que en una multitud ruidosa. El domingo es un día para reflexionar: qué funciona en tus relaciones, qué necesita atención, qué vale la pena cambiar.

🔮 Consejo del astrólogo
{name}, no intentes controlar los sentimientos, ni los tuyos ni los de otros. Deja que las relaciones sean lo que son. La sinceridad ahora es más valiosa que el comportamiento perfecto.""",

        "career": f"""💼 CARRERA Y PROYECTOS
para ti, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Panorama general
{name}, tu esfera profesional esta semana requiere enfoque y consistencia. Tu signo es {sign}, lo que te da fortalezas únicas en el trabajo. Úsalas al máximo.

🌱 <b>Lunes-martes</b>: Limpieza de pendientes
Principio de semana es tiempo para limpiar acumulaciones. {name}, tareas viejas que han estado colgando durante meses se cierran fácilmente ahora. No pospongas, dedica un par de horas y ocúpate del trabajo acumulado. El martes traerá respuestas a tus esfuerzos anteriores: resultados, correos, decisiones.

⭐ Astrofact: Mercurio, planeta de comunicación y acuerdos, forma un aspecto armonioso con Júpiter el martes. Es un momento favorable para firmar contratos y negociar aumentos.

💼 Miércoles-jueves: Comunicación activa
Mediados de semana es un período de comunicación activa. Reuniones, negociaciones, acuerdos. {name}, sé preciso en la redacción, documenta los acuerdos. El jueves es excelente para trabajo detallado de procesos. Organiza tus documentos, tareas y planes.

🎯 <b>Viernes-domingo</b>: Finalización y estrategia
El viernes favorece la finalización. {name}, lo que necesitaba un empujón final se cierra ahora. El sábado es un día para precaución: no tomes decisiones apresuradas, especialmente sobre cambios importantes. El domingo es tiempo para estrategia: hacia dónde moverte, qué prioridades elegir.

🔮 Consejo del astrólogo
{name}, enfócate en calidad, no en cantidad. Mejor hacer tres cosas excelentemente que diez mal. Delega lo que no requiere tu participación personal.""",

        "health": f"""🌿 SALUD Y BIENESTAR
para ti, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Mapa energético de la semana
{name}, tu elemento es {elem}, y esto determina cómo restauras fuerzas. Para signos de {elem}, es importante monitorear el equilibrio entre actividad y descanso.

⚡ <b>Lunes-miércoles</b>: Alta actividad
Principio de semana es un período de alta actividad. {name}, mucha energía, ganas de lograr todo. Eso es bueno, pero no sobrestimes tu capacidad. El miércoles puede traer una pequeña caída, es normal, solo date un respiro.

⭐ Astrofact: El miércoles, la Luna transita a fase creciente, un período natural de aumento de fuerzas vitales. Tu cuerpo siente este ritmo a nivel celular.

💪 Jueves-viernes: Pico de recursos
Jueves y viernes son los días más energéticos. Si necesitas hacer algo que requiere fuerza y concentración, planéalo para estos días. {name}, la actividad física ahora es especialmente beneficiosa: deportes, caminatas, baile, todo lo que hace que tu cuerpo se mueva.

🧘 Importante sobre recuperación
{name}, tu elemento es {elem}. Esto determina lo que necesitas para recuperarte. No intentes copiar los métodos de otros, escucha tu cuerpo.

Para signos de {elem} funciona: {"actividad y movimiento, cuanto más te mueves, más energía aparece. Deportes, baile, nuevos lugares, este es tu combustible" if elem == "fire" else "descanso y comodidad, necesitas paz real. Baño caliente, masaje, comida deliciosa, cama suave, esta es tu recuperación" if elem == "earth" else "comunicación y cambio de escenario, necesitas nuevas impresiones y conversaciones. Reuniones con amigos, conferencias interesantes, viajes, esto te carga" if elem == "air" else "soledad y cercanía con la naturaleza, necesitas silencio y contacto con agua. Paseos junto al mar, tiempo a solas, meditación, esta es tu fuente de fuerza"}.

🌙 <b>Fin de semana</b>: Atención al cuerpo
El sábado es un día para prestar atención a tu cuerpo. {name}, escucha las señales: qué duele, qué está tenso, qué necesita cuidado. El domingo es tiempo para planificar la próxima semana considerando tus recursos energéticos.

🔮 Consejo del astrólogo
{name}, sueño, agua, movimiento son los tres pilares de la energía saludable. No escatimes en ellos.""",

        "money": f"""💰 DINERO Y RECURSOS
para ti, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Clima financiero
{name}, esta semana no es sobre avances financieros repentinos, sino sobre gestión inteligente de lo que tienes. Tu signo es {sign}, y tienes una relación especial con el dinero característica de este signo.

🔍 Lunes-miércoles: Revisión
Principio de semana es tiempo para revisar gastos. {name}, mira cuidadosamente adónde va el dinero. Tal vez hay suscripciones que no usas, o gastos que puedes evitar. El miércoles es buen día para pagar facturas y cerrar obligaciones financieras.

⭐ Astrofact: El martes, Mercurio forma un aspecto favorable con Saturno, planeta de estructura y responsabilidad. Es un momento excelente para planificación financiera y decisiones a largo plazo.

💼 Jueves-viernes: Negociaciones
Mediados de semana favorece negociaciones sobre dinero: salario, honorarios, precios. {name}, sé específico con números, documenta acuerdos. El viernes puede traer un pequeño bono agradable o devolución de deuda.

🌙 <b>Fin de semana</b>: Planificación
El fin de semana no es el mejor momento para compras grandes o decisiones financieras. Especialmente el sábado, muchas emociones, poco cálculo sobrio. El domingo es un día para planificar finanzas para la próxima semana o mes.

💎 Sobre ahorros
{name}, si es posible, aparta al menos una pequeña cantidad. No tiene que ser mucho, la regularidad es clave. Incluso 5-10% del ingreso se convertirá en un buen colchón en un año.

🔮 Consejo del astrólogo
{name}, el dinero ama la atención y el respeto. Lleva un registro de ingresos y gastos, al menos aproximado. Esto da control y tranquilidad.""",

        "energy": f"""⚡ ENERGÍA Y FUERZA VITAL
para ti, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Pronóstico energético de la semana
{name}, tu elemento es {elem}, y esta es la clave para entender tus ritmos energéticos. Para signos de {elem}, esta semana será un tiempo de descubrimientos importantes sobre tus propios recursos.

🚀 Lunes-martes: Comienzo alto
Principio de semana trae un aumento de energía. {name}, sentirás que puedes mover montañas. Es cierto, pero no te engañes, el recurso no es infinito. Usa estos días para las tareas más importantes que requieren enfoque y esfuerzo.

⭐ Astrofact: El lunes, Marte, planeta de acción y energía, forma un aspecto armonioso con el Sol. Esto da un aumento de vitalidad y deseo de actuar.

⚖️ <b>Miércoles-jueves</b>: Punto de equilibrio
Mediados de semana es tiempo de equilibrio. La energía es estable pero ya no desborda. {name}, este es el momento perfecto para trabajo rítmico sin prisas. Tu signo {sign_translated} es especialmente sensible a sobrecargas ahora, recuérdalo.

🔥 <b>Viernes</b>: Pico de actividad
El viernes puede convertirse en el día más productivo de la semana. Si necesitas terminar un proyecto, tener una reunión importante o hacer algo que requiere máxima energía, planéalo para el viernes. {name}, tu elemento {elem} este día es especialmente favorable para acciones activas.

🌙 <b>Fin de semana</b>: Tiempo de recuperación
Los fines de semana no son para heroísmos. {name}, tu cuerpo señala la necesidad de descanso. Escucha estas señales. Para signos de {sign}, la recuperación es críticamente importante. El descanso de calidad en el fin de semana determina la productividad de la próxima semana.

💡 <b>Lo que apoyará la energía</b>:
Para elemento {elem}: {"movimiento, aire fresco, agua (al menos 1.5L al día). Cuanto más te mueves, más energía aparece" if elem == "fire" else "descanso, comodidad, prácticas corporales. Necesitas paz real para recargar" if elem == "earth" else "comunicación, cambio de escenario, estímulo intelectual. Nuevas impresiones te cargan" if elem == "air" else "soledad, liberación emocional, cercanía con naturaleza. El agua y silencio son tu fuente"}

Sueño 7-8 horas (no escatimes en esto, {name})
Pausas cada 90 minutos de trabajo
Contacto con naturaleza (incluso 15 minutos en el parque importan)

🔮 Consejo del astrólogo
{name}, la energía no es algo que gastar hasta la última gota. Es un recurso que necesita ser invertido sabiamente. Mejor hacer menos pero mantener recursos que quemarte para mitad de semana.""",

        "advice": f"""✨ PRINCIPALES CONSEJOS DE LA SEMANA
para ti, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Tu signo y sus características
{name}, eres {sign}, y tienes tus propias fortalezas únicas. El elemento {elem} determina cómo interactúas con el mundo.

🎯 Qué hacer esta semana
1️⃣ Prioridades: {name}, no intentes hacer todo. Elige 2-3 tareas clave y enfócate en ellas. Lo demás puede esperar.

2️⃣ Comunicación: Mediados de semana (martes-jueves) es el mejor momento para conversaciones importantes. Tus palabras serán escuchadas, y las ideas entendidas correctamente.

3️⃣ Decisiones: Evita tomar decisiones importantes el sábado. Demasiadas emociones y poca claridad. {name}, pospón hasta el lunes.

4️⃣ Descanso: Incluso si te sientes energizado, no olvides la recuperación. 7-8 horas de sueño no es lujo, es necesidad.

5️⃣ Relaciones: El viernes es ideal para reconectar con aquellos con quienes hubo malentendidos. {name}, las emociones ahora son más suaves, las palabras vienen más fácil.

⭐ Astrofact: El viernes, Venus forma un aspecto armonioso con Neptuno, esto aumenta la empatía, comprensión y capacidad de perdonar.

⚠️ Qué evitar
No te disperses en tareas pequeñas a principio de semana
No ignores la intuición, si algo parece mal, probablemente lo es
No escatimes en herramientas y ayuda que realmente aceleran el trabajo

💎 Mantra de la semana
"{name}, elijo lo esencial, suelto lo secundario y confío en mi ritmo."

🔮 P.S. del astrólogo
{name}, recuerda: el horóscopo no es un guion rígido, sino una pista. Tus acciones y elecciones determinan el resultado. Usa la astrología como herramienta de conciencia, no como excusa para la pasividad.""",

        "astrofacts": f"""⭐ ASTROHECHOS DE LA SEMANA
para ti, {name} • {sign_emoji} <i>{sign_translated}</i> • {elem_emoji} <i>{element_translated}</i>

🌟 Influencias planetarias de esta semana

{name}, vamos a entender qué planetas trabajan para ti esta semana y cómo usar su energía de manera más efectiva!

🌙 La Luna y tu esfera emocional

El lunes y martes, la Luna pasa por un signo armonioso para <i>{sign}</i>. Esto significa que tu intuición está agudizada, las emociones estables, y las decisiones vienen fácilmente. {name}, usa estos días para elecciones importantes — no te equivocarás!

El miércoles la Luna transita a fase creciente. Para signos de {element}, este es un tiempo de aumento natural de fuerzas vitales. Si sentías declive, después del miércoles la energía volverá.

⭐ <b>Astrohecho</b>: La Luna completa un ciclo completo en 29.5 días, pero su influencia en cada signo zodiacal cambia cada 2-3 días. Como representante de <i>{sign}</i>, eres especialmente sensible a los tránsitos lunares!

💫 Mercurio y las comunicaciones

Mercurio — el planeta de comunicación y acuerdos — esta semana es especialmente favorable para <i>{sign}</i>. El martes forma un aspecto armonioso con Júpiter (el planeta de suerte y expansión).

¿Qué significa esto para ti, {name}? Tus palabras tendrán peso. Las propuestas serán aceptadas. Las ideas encontrarán resonancia. Martes y jueves son días ideales para negociaciones, presentaciones, conversaciones importantes.

⭐ <b>Astrohecho</b>: Mercurio es el planeta más rápido del Sistema Solar, completando una órbita completa alrededor del Sol en solo 88 días! Por lo tanto, su influencia cambia frecuentemente, dándote muchas oportunidades para aprovechar momentos favorables.

⚡ Marte y tu actividad

Marte — el planeta de acción — el lunes forma un aspecto fuerte con el Sol. {name}, esto da un aumento de determinación y deseo de actuar! Para signos de {element}, esto es especialmente notable — usa el lunes para comenzar cosas importantes.

Pero cuidado el sábado! Marte entrará en un aspecto tenso con Saturno. Este día no es para acciones arriesgadas y movimientos bruscos. Mejor dirigir la energía hacia planificación, no hacia implementación.

⭐ <b>Astrohecho</b>: Marte pasa aproximadamente 6-7 semanas en cada signo zodiacal. Cuando Marte transita tu signo o elemento {element}, sientes un aumento especial de fuerza y deseo de actuar!

💝 Venus y las relaciones

Venus — el planeta del amor — el jueves y viernes pasa por un sector favorable para signos de {element}. {name}, estos días son ideales para cercanía, romance, reconciliación! Si necesitas arreglar relaciones o confesar sentimientos, elige jueves o viernes.

⭐ <b>Astrohecho</b>: Venus y Marte son los únicos planetas nombrados por dioses del amor y la guerra. Sus aspectos entre sí crean armonía en las relaciones o pasión y conflictos. Esta semana están en relaciones neutrales — paz y estabilidad en el amor!

🪐 Júpiter y tu suerte

Júpiter — el planeta de expansión y oportunidades — está en una posición favorable para <i>{sign}</i> toda la semana. {name}, esto significa que encuentros casuales podrían resultar ser fatídicos, y pequeñas decisiones podrían tener grandes consecuencias.

Presta atención a las señales del destino: números repetidos, llamadas inesperadas, encuentros casuales. Tu elemento {element} te hace especialmente receptivo a tales pistas!

⭐ <b>Astrohecho</b>: Júpiter es el planeta más grande del Sistema Solar! Es tan grande que todos los demás planetas podrían caber dentro de él juntos. En astrología, su influencia también es "grande" — trae crecimiento, expansión y suerte!

🔮 Cómo usar esta información

{name}, la astrología no es magia — es conocimiento de ritmos. Los planetas no dictan, sugieren momentos favorables. Tus acciones determinan el resultado; los planetas solo crean el fondo.

Usa el principio de semana para acciones activas, mediados para comunicaciones, final para finalización y reflexión. Y recuerda: como <i>{sign}</i> del elemento {element}, posees una capacidad única para sentir flujos energéticos. Confía en tu intuición — no te fallará! ✨"""
    }
    
    # Тексты на немецком
    sections_de = {
        "love": f"""❤️ LIEBE & BEZIEHUNGEN
für dich, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Energie dieser Woche
{name}, diese Woche bringt interessante Wendungen in deinem persönlichen Leben. Dein Element ist {elem}, was beeinflusst, wie du Intimität aufbaust. Für {elem}-Zeichen ist es wichtig, Ereignisse nicht zu erzwingen, sondern Beziehungen sich natürlich entwickeln zu lassen.

🌱 <b>Montag-Dienstag</b>: Zeit für Ehrlichkeit
{name}, Montag und Dienstag sind perfekt für ehrliche Gespräche. Wenn du deinem Partner etwas sagen wolltest, es aber aufgeschoben hast, ist jetzt der richtige Moment. Die Worte kommen leicht, und dein Partner ist bereit zuzuhören. Mittwoch kann leichte Spannung bringen, nimm kleine Missverständnisse nicht zu persönlich.

⭐ Astrofakt: Am Montag bildet der Mond einen harmonischen Aspekt mit Venus, dem Planeten der Liebe. Dies schafft eine Atmosphäre der Offenheit und des Verständnisses.

💞 Donnerstag-Freitag: Harmoniegipfel
Donnerstag und Freitag sind die harmonischsten Tage für Nähe. Emotionen werden weicher, es ist leichter, eine gemeinsame Basis zu finden. {name}, großartige Zeit für romantische Dates, gemeinsame Pläne oder einfach Qualitätszeit zusammen. Wenn du Single bist, sind diese Tage günstig für neue Verbindungen.

🌈 Wochenende: Zeit der Reflexion
Samstag kann sich etwas chaotisch anfühlen, viel äußerer Lärm und Ablenkungen. {name}, besser Zeit in ruhiger Umgebung verbringen als in lauter Menge. Sonntag ist ein Tag zum Nachdenken: was funktioniert in deinen Beziehungen, was braucht Aufmerksamkeit, was ist es wert zu ändern.

🔮 Astrologen-Rat
{name}, versuche nicht, Gefühle zu kontrollieren, weder deine noch die anderer. Lass Beziehungen sein, was sie sind. Aufrichtigkeit ist jetzt wertvoller als perfektes Verhalten.""",

        "career": f"""💼 KARRIERE & PROJEKTE
für dich, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Gesamtbild
{name}, deine berufliche Sphäre erfordert diese Woche Fokus und Beständigkeit. Dein Zeichen ist {sign}, was dir einzigartige Stärken bei der Arbeit gibt. Nutze sie voll aus.

🌱 <b>Montag-Dienstag</b>: Rückstände aufräumen
Wochenanfang ist Zeit, Rückstände aufzuräumen. {name}, alte Aufgaben, die monatelang hängen geblieben sind, schließen sich jetzt leicht. Schieb nicht auf, nimm dir ein paar Stunden und kümmere dich um angesammelte Arbeit. Dienstag bringt Antworten auf deine früheren Bemühungen: Ergebnisse, E-Mails, Entscheidungen.

⭐ Astrofakt: Merkur, Planet der Kommunikation und Vereinbarungen, bildet am Dienstag einen harmonischen Aspekt mit Jupiter. Dies ist eine günstige Zeit für Vertragsunterzeichnung und Gehaltsverhandlungen.

💼 Mittwoch-Donnerstag: Aktive Kommunikation
Wochenmitte ist eine Periode aktiver Kommunikation. Meetings, Verhandlungen, Vereinbarungen. {name}, sei präzise in der Formulierung, dokumentiere Absprachen. Donnerstag ist ausgezeichnet für detaillierte Prozessarbeit. Organisiere deine Dokumente, Aufgaben und Pläne.

🎯 <b>Freitag-Sonntag</b>: Abschluss und Strategie
Freitag begünstigt Abschluss. {name}, was einen letzten Schub brauchte, schließt sich jetzt. Samstag ist ein Tag der Vorsicht: triff keine übereilten Entscheidungen, besonders über wichtige Veränderungen. Sonntag ist Zeit für Strategie: wohin bewegen, welche Prioritäten wählen.

🔮 Astrologen-Rat
{name}, fokussiere auf Qualität, nicht Quantität. Besser drei Dinge exzellent als zehn schlecht machen. Delegiere, was deine persönliche Beteiligung nicht erfordert.""",

        "health": f"""🌿 GESUNDHEIT & WOHLBEFINDEN
für dich, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Energiekarte der Woche
{name}, dein Element ist {elem}, was bestimmt, wie du Kräfte wiederherstellst. Für {elem}-Zeichen ist es wichtig, die Balance zwischen Aktivität und Ruhe zu überwachen.

⚡ <b>Montag-Mittwoch</b>: Hohe Aktivität
Wochenanfang ist eine Periode hoher Aktivität. {name}, viel Energie, Wunsch alles zu schaffen. Das ist gut, aber überschätze deine Kapazität nicht. Mittwoch kann einen kleinen Einbruch bringen, das ist normal, gönn dir eine Pause.

⭐ Astrofakt: Am Mittwoch wechselt der Mond in zunehmende Phase, eine natürliche Periode steigender Lebenskräfte. Dein Körper spürt diesen Rhythmus auf zellulärer Ebene.

💪 Donnerstag-Freitag: Ressourcengipfel
Donnerstag und Freitag sind die energiereichsten Tage. Wenn du etwas tun musst, das Kraft und Konzentration erfordert, plane es für diese Tage. {name}, körperliche Aktivität ist jetzt besonders vorteilhaft: Sport, Spaziergänge, Tanzen, alles was deinen Körper bewegt.

🧘 Wichtig über Erholung
{name}, dein Element ist {elem}. Dies bestimmt, was du zur Erholung brauchst. Versuche nicht, Methoden anderer zu kopieren, höre auf deinen Körper.

Für {elem}-Zeichen funktioniert: {"Aktivität und Bewegung, je mehr du dich bewegst, desto mehr Energie erscheint. Sport, Tanzen, neue Orte, das ist dein Treibstoff" if elem == "fire" else "Ruhe und Komfort, du brauchst echten Frieden. Warmes Bad, Massage, leckeres Essen, weiches Bett, das ist deine Erholung" if elem == "earth" else "Kommunikation und Szenenwechsel, du brauchst neue Eindrücke und Gespräche. Treffen mit Freunden, interessante Vorträge, Reisen, das lädt dich auf" if elem == "air" else "Einsamkeit und Nähe zur Natur, du brauchst Stille und Kontakt mit Wasser. Spaziergänge am Meer, Zeit allein, Meditation, das ist deine Kraftquelle"}.

🌙 <b>Wochenende</b>: Körperaufmerksamkeit
Samstag ist ein Tag, um deinem Körper Aufmerksamkeit zu schenken. {name}, höre auf die Signale: was schmerzt, was angespannt ist, was Pflege braucht. Sonntag ist Zeit, die nächste Woche unter Berücksichtigung deiner Energieressourcen zu planen.

🔮 Astrologen-Rat
{name}, Schlaf, Wasser, Bewegung sind die drei Säulen gesunder Energie. Spare nicht daran.""",

        "money": f"""💰 GELD & RESSOURCEN
für dich, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Finanzklima
{name}, diese Woche geht es nicht um plötzliche finanzielle Durchbrüche, sondern um intelligentes Management dessen, was du hast. Dein Zeichen ist {sign}, und du hast eine besondere Beziehung zu Geld, die für dieses Zeichen charakteristisch ist.

🔍 Montag-Mittwoch: Überprüfung
Wochenanfang ist Zeit, Ausgaben zu überprüfen. {name}, schau sorgfältig, wohin das Geld geht. Vielleicht gibt es Abonnements, die du nicht nutzt, oder Ausgaben, die du vermeiden kannst. Mittwoch ist ein guter Tag, um Rechnungen zu bezahlen und finanzielle Verpflichtungen zu schließen.

⭐ Astrofakt: Am Dienstag bildet Merkur einen günstigen Aspekt mit Saturn, Planet der Struktur und Verantwortung. Dies ist ein ausgezeichneter Moment für Finanzplanung und langfristige Entscheidungen.

💼 Donnerstag-Freitag: Verhandlungen
Wochenmitte begünstigt Geldverhandlungen: Gehalt, Honorare, Preise. {name}, sei spezifisch mit Zahlen, dokumentiere Vereinbarungen. Freitag kann einen kleinen angenehmen Bonus oder Schuldenrückzahlung bringen.

🌙 <b>Wochenende</b>: Planung
Wochenende ist nicht die beste Zeit für große Käufe oder Finanzentscheidungen. Besonders Samstag, viele Emotionen, wenig nüchterne Kalkulation. Sonntag ist ein Tag, um Finanzen für die nächste Woche oder den Monat zu planen.

💎 Über Ersparnisse
{name}, wenn möglich, lege zumindest einen kleinen Betrag zur Seite. Es muss nicht viel sein, Regelmäßigkeit ist der Schlüssel. Selbst 5-10% des Einkommens werden in einem Jahr zu einem guten Polster.

🔮 Astrologen-Rat
{name}, Geld liebt Aufmerksamkeit und Respekt. Führe Buch über Einnahmen und Ausgaben, zumindest ungefähr. Das gibt Kontrolle und Ruhe.""",

        "energy": f"""⚡ ENERGIE & LEBENSKRAFT
für dich, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Energieprognose der Woche
{name}, dein Element ist {elem}, und das ist der Schlüssel zum Verständnis deiner Energierhythmen. Für {elem}-Zeichen wird diese Woche eine Zeit wichtiger Entdeckungen über deine eigenen Ressourcen sein.

🚀 Montag-Dienstag: Hoher Start
Wochenanfang bringt Energieschub. {name}, du fühlst, dass du Berge versetzen kannst. Das stimmt, aber täusche dich nicht, die Ressource ist nicht unendlich. Nutze diese Tage für die wichtigsten Aufgaben, die Fokus und Anstrengung erfordern.

⭐ Astrofakt: Am Montag bildet Mars, Planet der Aktion und Energie, einen harmonischen Aspekt mit der Sonne. Dies gibt einen Schub an Vitalität und Tatendrang.

⚖️ <b>Mittwoch-Donnerstag</b>: Gleichgewichtspunkt
Wochenmitte ist Zeit des Gleichgewichts. Energie ist stabil, aber überschwemmt nicht mehr. {name}, dies ist perfekter Moment für rhythmische Arbeit ohne Eile. Dein Zeichen {sign} ist besonders empfindlich für Überlastung jetzt, denk daran.

🔥 <b>Freitag</b>: Aktivitätsgipfel
Freitag kann der produktivste Tag der Woche werden. Wenn du ein Projekt beenden, ein wichtiges Meeting haben oder etwas tun musst, das maximale Energie erfordert, plane es für Freitag. {name}, dein Element {elem} ist an diesem Tag besonders günstig für aktive Handlungen.

🌙 <b>Wochenende</b>: Erholungszeit
Wochenenden sind nicht für Heldentaten. {name}, dein Körper signalisiert Ruhebedürfnis. Höre auf diese Signale. Für {sign}-Zeichen ist Erholung kritisch wichtig. Qualitätsruhe am Wochenende bestimmt die Produktivität der nächsten Woche.

💡 <b>Was Energie unterstützt</b>:
Für Element {elem}: {"Bewegung, frische Luft, Wasser (mindestens 1,5L pro Tag). Je mehr du dich bewegst, desto mehr Energie erscheint" if elem == "fire" else "Ruhe, Komfort, Körperpraktiken. Du brauchst echten Frieden zum Aufladen" if elem == "earth" else "Kommunikation, Szenenwechsel, intellektuelle Anregung. Neue Eindrücke laden dich auf" if elem == "air" else "Einsamkeit, emotionale Befreiung, Naturverbundenheit. Wasser und Stille sind deine Quelle"}

7-8 Stunden Schlaf (spare nicht daran, {name})
Pausen alle 90 Minuten Arbeit
Naturkontakt (selbst 15 Minuten im Park zählen)

🔮 Astrologen-Rat
{name}, Energie ist nichts, das man bis zum letzten Tropfen ausgibt. Es ist eine Ressource, die weise investiert werden muss. Besser weniger tun aber ressourcenvoll bleiben, als bis Wochenmitte auszubrennen.""",

        "advice": f"""✨ HAUPTRATSCHLÄGE DER WOCHE
für dich, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Dein Zeichen und seine Eigenschaften
{name}, du bist {sign}, und du hast deine eigenen einzigartigen Stärken. Das Element {elem} bestimmt, wie du mit der Welt interagierst.

🎯 Was diese Woche zu tun ist
1️⃣ Prioritäten: {name}, versuche nicht alles zu tun. Wähle 2-3 Hauptaufgaben und konzentriere dich darauf. Alles andere kann warten.

2️⃣ Kommunikation: Wochenmitte (Dienstag-Donnerstag) ist die beste Zeit für wichtige Gespräche. Deine Worte werden gehört, und Ideen richtig verstanden.

3️⃣ Entscheidungen: Vermeide wichtige Entscheidungen am Samstag. Zu viele Emotionen und wenig Klarheit. {name}, verschiebe auf Montag.

4️⃣ Ruhe: Selbst wenn du dich energiegeladen fühlst, vergiss Erholung nicht. 7-8 Stunden Schlaf ist kein Luxus, sondern Notwendigkeit.

5️⃣ Beziehungen: Freitag ist ideal, um mit denen wieder Kontakt aufzunehmen, mit denen es Missverständnisse gab. {name}, Emotionen sind jetzt weicher, Worte kommen leichter.

⭐ Astrofakt: Am Freitag bildet Venus einen harmonischen Aspekt mit Neptun, dies verstärkt Empathie, Verständnis und Vergebungsfähigkeit.

⚠️ Was zu vermeiden ist
Zerstreue dich nicht in kleine Aufgaben am Wochenanfang
Ignoriere Intuition nicht, wenn etwas sich falsch anfühlt, ist es wahrscheinlich so
Spare nicht an Werkzeugen und Hilfe, die Arbeit wirklich beschleunigen

💎 Mantra der Woche
"{name}, ich wähle das Wesentliche, lasse das Nebensächliche los und vertraue meinem Rhythmus."

🔮 P.S. vom Astrologen
{name}, denk daran: Horoskop ist kein starres Drehbuch, sondern ein Hinweis. Deine Handlungen und Entscheidungen bestimmen das Ergebnis. Nutze Astrologie als Werkzeug für Bewusstsein, nicht als Ausrede für Passivität.""",

        "astrofacts": f"""⭐ ASTROFAKTEN DER WOCHE
für dich, {name} • {sign_emoji} <i>{sign_translated}</i> • {elem_emoji} <i>{element_translated}</i>

🌟 Planetare Einflüsse dieser Woche

{name}, lass uns verstehen, welche Planeten diese Woche für dich arbeiten und wie du ihre Energie am effektivsten nutzen kannst!

🌙 Der Mond und deine emotionale Sphäre

Montag und Dienstag durchläuft der Mond ein harmonisches Zeichen für <i>{sign}</i>. Das bedeutet, deine Intuition ist geschärft, Emotionen stabil, und Entscheidungen kommen leicht. {name}, nutze diese Tage für wichtige Wahlen — du wirst nicht falsch liegen!

Mittwoch wechselt der Mond in zunehmende Phase. Für {element}-Zeichen ist dies eine Zeit natürlicher Steigerung der Lebenskräfte. Wenn du Rückgang gespürt hast, kehrt nach Mittwoch die Energie zurück.

⭐ <b>Astrofakt</b>: Der Mond vollendet einen kompletten Zyklus in 29,5 Tagen, aber sein Einfluss auf jedes Tierkreiszeichen ändert sich alle 2-3 Tage. Als Vertreter von <i>{sign}</i> bist du besonders empfindlich für Mondtransite!

💫 Merkur und Kommunikationen

Merkur — der Planet der Kommunikation und Vereinbarungen — ist diese Woche besonders günstig für <i>{sign}</i>. Dienstag bildet er einen harmonischen Aspekt mit Jupiter (dem Planeten des Glücks und der Expansion).

Was bedeutet das für dich, {name}? Deine Worte werden Gewicht haben. Vorschläge werden angenommen. Ideen finden Resonanz. Dienstag und Donnerstag sind ideale Tage für Verhandlungen, Präsentationen, wichtige Gespräche.

⭐ <b>Astrofakt</b>: Merkur ist der schnellste Planet im Sonnensystem und vollendet eine komplette Umlaufbahn um die Sonne in nur 88 Tagen! Daher ändert sich sein Einfluss häufig und gibt dir viele Gelegenheiten, günstige Momente zu nutzen.

⚡ Mars und deine Aktivität

Mars — der Planet der Aktion — bildet am Montag einen starken Aspekt mit der Sonne. {name}, dies gibt einen Schub an Entschlossenheit und Tatendrang! Für {element}-Zeichen ist dies besonders spürbar — nutze Montag für wichtige Anfänge.

Aber Vorsicht am Samstag! Mars tritt in einen angespannten Aspekt mit Saturn ein. Dieser Tag ist nicht für riskante Aktionen und abrupte Bewegungen. Besser Energie auf Planung lenken, nicht auf Umsetzung.

⭐ <b>Astrofakt</b>: Mars verbringt etwa 6-7 Wochen in jedem Tierkreiszeichen. Wenn Mars dein Zeichen oder Element {element} durchläuft, fühlst du einen besonderen Kraftschub und Tatendrang!

💝 Venus und Beziehungen

Venus — der Planet der Liebe — durchläuft Donnerstag und Freitag einen günstigen Sektor für {element}-Zeichen. {name}, diese Tage sind ideal für Nähe, Romantik, Versöhnung! Wenn du Beziehungen reparieren oder Gefühle gestehen musst, wähle Donnerstag oder Freitag.

⭐ <b>Astrofakt</b>: Venus und Mars sind die einzigen Planeten, die nach Göttern der Liebe und des Krieges benannt sind. Ihre Aspekte zueinander schaffen entweder Harmonie in Beziehungen oder Leidenschaft und Konflikte. Diese Woche sind sie in neutralen Beziehungen — Frieden und Stabilität in der Liebe!

🪐 Jupiter und dein Glück

Jupiter — der Planet der Expansion und Möglichkeiten — steht die ganze Woche in einer günstigen Position für <i>{sign}</i>. {name}, das bedeutet, zufällige Begegnungen könnten sich als schicksalhaft erweisen, und kleine Entscheidungen könnten große Konsequenzen haben.

Achte auf Zeichen des Schicksals: wiederholende Zahlen, unerwartete Anrufe, zufällige Begegnungen. Dein Element {element} macht dich besonders empfänglich für solche Hinweise!

⭐ <b>Astrofakt</b>: Jupiter ist der größte Planet im Sonnensystem! Er ist so groß, dass alle anderen Planeten zusammen in ihn passen würden. In der Astrologie ist sein Einfluss auch "groß" — er bringt Wachstum, Expansion und Glück!

🔮 Wie diese Information nutzen

{name}, Astrologie ist keine Magie — es ist Kenntnis von Rhythmen. Planeten diktieren nicht, sie schlagen günstige Momente vor. Deine Handlungen bestimmen das Ergebnis; Planeten schaffen nur den Hintergrund.

Nutze Wochenanfang für aktive Handlungen, Mitte für Kommunikation, Ende für Abschluss und Reflexion. Und denk daran: als <i>{sign}</i> des Elements {element} besitzt du eine einzigartige Fähigkeit, Energieströme zu spüren. Vertraue deiner Intuition — sie wird dich nicht im Stich lassen! ✨"""
    }
    
    # Тексты на португальском
    sections_pt = {
        "love": f"""❤️ AMOR E RELACIONAMENTOS
para você, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Energia geral da semana
{name}, esta semana trará reviravoltas interessantes na sua vida pessoal. Seu elemento é {elem}, e isso influencia como você constrói intimidade. Para signos de {elem}, é importante não forçar eventos, mas deixar os relacionamentos se desenvolverem naturalmente.

🌱 <b>Segunda-terça</b>: Tempo de honestidade
{name}, segunda e terça são perfeitas para conversas honestas. Se você quis dizer algo ao seu parceiro mas adiou, agora é o momento. As palavras vêm facilmente, e seu parceiro está pronto para ouvir. Quarta pode trazer leve tensão, não leve pequenos mal-entendidos muito pessoalmente.

⭐ Astrofato: Na segunda, a Lua forma um aspecto harmonioso com Vênus, o planeta do amor. Isso cria uma atmosfera de abertura e compreensão.

💞 Quinta-sexta: Pico de harmonia
Quinta e sexta são os dias mais harmoniosos para proximidade. As emoções se suavizam, é mais fácil encontrar terreno comum. {name}, ótimo momento para encontros românticos, planos conjuntos ou simplesmente tempo de qualidade juntos. Se você está solteiro, estes dias são favoráveis para novas conexões.

🌈 Fim de semana: Tempo de reflexão
Sábado pode parecer um pouco caótico, muito barulho externo e distrações. {name}, melhor passar tempo em ambiente tranquilo do que em multidão barulhenta. Domingo é um dia para refletir: o que funciona nos seus relacionamentos, o que precisa de atenção, o que vale a pena mudar.

🔮 Conselho do astrólogo
{name}, não tente controlar os sentimentos, nem os seus nem os dos outros. Deixe os relacionamentos serem o que são. A sinceridade agora é mais valiosa do que comportamento perfeito.""",

        "career": f"""💼 CARREIRA E PROJETOS
para você, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Panorama geral
{name}, sua esfera profissional esta semana requer foco e consistência. Seu signo é {sign}, o que lhe dá forças únicas no trabalho. Use-as ao máximo.

🌱 <b>Segunda-terça</b>: Limpar pendências
Início da semana é tempo para limpar acúmulos. {name}, tarefas antigas que ficaram penduradas por meses fecham facilmente agora. Não adie, dedique algumas horas e cuide do trabalho acumulado. Terça trará respostas aos seus esforços anteriores: resultados, e-mails, decisões.

⭐ Astrofato: Mercúrio, planeta de comunicação e acordos, forma um aspecto harmonioso com Júpiter na terça. É um momento favorável para assinar contratos e negociar aumentos.

💼 Quarta-quinta: Comunicação ativa
Meio da semana é um período de comunicação ativa. Reuniões, negociações, acordos. {name}, seja preciso na redação, documente acordos. Quinta é excelente para trabalho detalhado de processos. Organize seus documentos, tarefas e planos.

🎯 <b>Sexta-domingo</b>: Finalização e estratégia
Sexta favorece finalização. {name}, o que precisava de um empurrão final fecha agora. Sábado é um dia de cautela: não tome decisões apressadas, especialmente sobre mudanças importantes. Domingo é tempo para estratégia: para onde mover, quais prioridades escolher.

🔮 Conselho do astrólogo
{name}, foque em qualidade, não em quantidade. Melhor fazer três coisas excelentemente do que dez mal. Delegue o que não requer sua participação pessoal.""",

        "health": f"""🌿 SAÚDE E BEM-ESTAR
para você, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Mapa energético da semana
{name}, seu elemento é {elem}, e isso determina como você restaura forças. Para signos de {elem}, é importante monitorar o equilíbrio entre atividade e descanso.

⚡ <b>Segunda-quarta</b>: Alta atividade
Início da semana é um período de alta atividade. {name}, muita energia, vontade de realizar tudo. Isso é bom, mas não superestime sua capacidade. Quarta pode trazer uma pequena queda, é normal, apenas dê um respiro.

⭐ Astrofato: Na quarta, a Lua transita para fase crescente, um período natural de aumento de forças vitais. Seu corpo sente esse ritmo a nível celular.

💪 Quinta-sexta: Pico de recursos
Quinta e sexta são os dias mais energéticos. Se você precisa fazer algo que requer força e concentração, planeje para estes dias. {name}, atividade física agora é especialmente benéfica: esportes, caminhadas, dança, tudo que faz seu corpo se mover.

🧘 Importante sobre recuperação
{name}, seu elemento é {elem}. Isso determina o que você precisa para se recuperar. Não tente copiar métodos de outros, escute seu corpo.

Para signos de {elem} funciona: {"atividade e movimento, quanto mais você se move, mais energia aparece. Esportes, dança, novos lugares, este é seu combustível" if elem == "fire" else "descanso e conforto, você precisa de paz real. Banho quente, massagem, comida deliciosa, cama macia, esta é sua recuperação" if elem == "earth" else "comunicação e mudança de cenário, você precisa de novas impressões e conversas. Encontros com amigos, palestras interessantes, viagens, isso te carrega" if elem == "air" else "solidão e proximidade com a natureza, você precisa de silêncio e contato com água. Passeios à beira-mar, tempo sozinho, meditação, esta é sua fonte de força"}.

🌙 <b>Fim de semana</b>: Atenção ao corpo
Sábado é um dia para prestar atenção ao seu corpo. {name}, escute os sinais: o que dói, o que está tenso, o que precisa de cuidado. Domingo é tempo para planejar a próxima semana considerando seus recursos energéticos.

🔮 Conselho do astrólogo
{name}, sono, água, movimento são os três pilares da energia saudável. Não economize neles.""",

        "money": f"""💰 DINHEIRO E RECURSOS
para você, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Clima financeiro
{name}, esta semana não é sobre avanços financeiros repentinos, mas sobre gestão inteligente do que você tem. Seu signo é {sign}, e você tem uma relação especial com dinheiro característico deste signo.

🔍 Segunda-quarta: Revisão
Início da semana é tempo para revisar gastos. {name}, olhe cuidadosamente para onde o dinheiro vai. Talvez haja assinaturas que você não usa, ou gastos que pode evitar. Quarta é bom dia para pagar contas e fechar obrigações financeiras.

⭐ Astrofato: Na terça, Mercúrio forma um aspecto favorável com Saturno, planeta de estrutura e responsabilidade. É um momento excelente para planejamento financeiro e decisões de longo prazo.

💼 Quinta-sexta: Negociações
Meio da semana favorece negociações sobre dinheiro: salário, honorários, preços. {name}, seja específico com números, documente acordos. Sexta pode trazer um pequeno bônus agradável ou devolução de dívida.

🌙 <b>Fim de semana</b>: Planejamento
O fim de semana não é o melhor momento para grandes compras ou decisões financeiras. Especialmente sábado, muitas emoções, pouco cálculo sóbrio. Domingo é um dia para planejar finanças para a próxima semana ou mês.

💎 Sobre poupanças
{name}, se possível, separe pelo menos uma pequena quantia. Não precisa ser muito, regularidade é a chave. Mesmo 5-10% da renda se tornará um bom colchão em um ano.

🔮 Conselho do astrólogo
{name}, o dinheiro ama atenção e respeito. Mantenha registro de receitas e despesas, pelo menos aproximado. Isso dá controle e tranquilidade.""",

        "energy": f"""⚡ ENERGIA E FORÇA VITAL
para você, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Previsão energética da semana
{name}, seu elemento é {elem}, e esta é a chave para entender seus ritmos energéticos. Para signos de {elem}, esta semana será um tempo de descobertas importantes sobre seus próprios recursos.

🚀 Segunda-terça: Início alto
Início da semana traz aumento de energia. {name}, você sentirá que pode mover montanhas. É verdade, mas não se engane, o recurso não é infinito. Use estes dias para as tarefas mais importantes que requerem foco e esforço.

⭐ Astrofato: Na segunda, Marte, planeta de ação e energia, forma um aspecto harmonioso com o Sol. Isso dá um aumento de vitalidade e desejo de agir.

⚖️ <b>Quarta-quinta</b>: Ponto de equilíbrio
Meio da semana é tempo de equilíbrio. A energia é estável mas já não transborda. {name}, este é o momento perfeito para trabalho rítmico sem pressa. Seu signo {sign_translated} é especialmente sensível a sobrecargas agora, lembre-se disso.

🔥 <b>Sexta</b>: Pico de atividade
Sexta pode se tornar o dia mais produtivo da semana. Se você precisa terminar um projeto, ter uma reunião importante ou fazer algo que requer máxima energia, planeje para sexta. {name}, seu elemento {elem} este dia é especialmente favorável para ações ativas.

🌙 <b>Fim de semana</b>: Tempo de recuperação
Fins de semana não são para heroísmos. {name}, seu corpo sinaliza necessidade de descanso. Escute estes sinais. Para signos de {sign}, a recuperação é criticamente importante. O descanso de qualidade no fim de semana determina a produtividade da próxima semana.

💡 <b>O que apoiará a energia</b>:
Para elemento {elem}: {"movimento, ar fresco, água (pelo menos 1,5L por dia). Quanto mais você se move, mais energia aparece" if elem == "fire" else "descanso, conforto, práticas corporais. Você precisa de paz real para recarregar" if elem == "earth" else "comunicação, mudança de cenário, estímulo intelectual. Novas impressões te carregam" if elem == "air" else "solidão, liberação emocional, proximidade com natureza. Água e silêncio são sua fonte"}

Sono 7-8 horas (não economize nisso, {name})
Pausas a cada 90 minutos de trabalho
Contato com natureza (mesmo 15 minutos no parque importam)

🔮 Conselho do astrólogo
{name}, energia não é algo para gastar até a última gota. É um recurso que precisa ser investido sabiamente. Melhor fazer menos mas manter recursos do que se queimar no meio da semana.""",

        "advice": f"""✨ PRINCIPAIS CONSELHOS DA SEMANA
para você, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Seu signo e suas características
{name}, você é {sign}, e tem suas próprias forças únicas. O elemento {elem} determina como você interage com o mundo.

🎯 O que fazer esta semana
1️⃣ Prioridades: {name}, não tente fazer tudo. Escolha 2-3 tarefas-chave e foque nelas. O resto pode esperar.

2️⃣ Comunicação: Meio da semana (terça-quinta) é o melhor momento para conversas importantes. Suas palavras serão ouvidas, e ideias entendidas corretamente.

3️⃣ Decisões: Evite tomar decisões importantes no sábado. Muitas emoções e pouca clareza. {name}, adie para segunda.

4️⃣ Descanso: Mesmo se você se sentir energizado, não esqueça da recuperação. 7-8 horas de sono não é luxo, é necessidade.

5️⃣ Relacionamentos: Sexta é ideal para reconectar com aqueles com quem houve mal-entendidos. {name}, as emoções agora são mais suaves, as palavras vêm mais fácil.

⭐ Astrofato: Na sexta, Vênus forma um aspecto harmonioso com Netuno, isso aumenta a empatia, compreensão e capacidade de perdoar.

⚠️ O que evitar
Não se disperse em tarefas pequenas no início da semana
Não ignore a intuição, se algo parece errado, provavelmente é
Não economize em ferramentas e ajuda que realmente aceleram o trabalho

💎 Mantra da semana
"{name}, eu escolho o essencial, solto o secundário e confio no meu ritmo."

🔮 P.S. do astrólogo
{name}, lembre-se: o horóscopo não é um roteiro rígido, mas uma dica. Suas ações e escolhas determinam o resultado. Use a astrologia como ferramenta de consciência, não como desculpa para passividade.""",

        "astrofacts": f"""⭐ ASTROFATOS DA SEMANA
para você, {name} • {sign_emoji} <i>{sign_translated}</i> • {elem_emoji} <i>{element_translated}</i>

🌟 Influências planetárias desta semana

{name}, vamos entender quais planetas trabalham para você esta semana e como usar sua energia de forma mais eficaz!

🌙 A Lua e sua esfera emocional

Na segunda e terça, a Lua passa por um signo harmonioso para <i>{sign}</i>. Isso significa que sua intuição está aguçada, emoções estáveis, e decisões vêm facilmente. {name}, use estes dias para escolhas importantes — você não vai errar!

Na quarta a Lua transita para fase crescente. Para signos de {element}, este é um tempo de aumento natural de forças vitais. Se você sentiu declínio, após quarta a energia voltará.

⭐ <b>Astrofato</b>: A Lua completa um ciclo completo em 29,5 dias, mas sua influência em cada signo zodiacal muda a cada 2-3 dias. Como representante de <i>{sign}</i>, você é especialmente sensível aos trânsitos lunares!

💫 Mercúrio e as comunicações

Mercúrio — o planeta de comunicação e acordos — esta semana é especialmente favorável para <i>{sign}</i>. Na terça forma um aspecto harmonioso com Júpiter (o planeta de sorte e expansão).

O que isso significa para você, {name}? Suas palavras terão peso. Propostas serão aceitas. Ideias encontrarão ressonância. Terça e quinta são dias ideais para negociações, apresentações, conversas importantes.

⭐ <b>Astrofato</b>: Mercúrio é o planeta mais rápido do Sistema Solar, completando uma órbita completa ao redor do Sol em apenas 88 dias! Portanto, sua influência muda frequentemente, dando-lhe muitas oportunidades para aproveitar momentos favoráveis.

⚡ Marte e sua atividade

Marte — o planeta de ação — na segunda forma um aspecto forte com o Sol. {name}, isso dá um aumento de determinação e desejo de agir! Para signos de {element}, isso é especialmente notável — use segunda para começar coisas importantes.

Mas cuidado no sábado! Marte entrará em um aspecto tenso com Saturno. Este dia não é para ações arriscadas e movimentos bruscos. Melhor direcionar energia para planejamento, não para implementação.

⭐ <b>Astrofato</b>: Marte passa aproximadamente 6-7 semanas em cada signo zodiacal. Quando Marte transita seu signo ou elemento {element}, você sente um aumento especial de força e desejo de agir!

💝 Vênus e os relacionamentos

Vênus — o planeta do amor — na quinta e sexta passa por um setor favorável para signos de {element}. {name}, estes dias são ideais para proximidade, romance, reconciliação! Se você precisa consertar relacionamentos ou confessar sentimentos, escolha quinta ou sexta.

⭐ <b>Astrofato</b>: Vênus e Marte são os únicos planetas nomeados em homenagem a deuses do amor e da guerra. Seus aspectos entre si criam harmonia nos relacionamentos ou paixão e conflitos. Esta semana estão em relações neutras — paz e estabilidade no amor!

🪐 Júpiter e sua sorte

Júpiter — o planeta de expansão e oportunidades — está em uma posição favorável para <i>{sign}</i> toda a semana. {name}, isso significa que encontros casuais podem se revelar fatídicos, e pequenas decisões podem ter grandes consequências.

Preste atenção aos sinais do destino: números repetidos, chamadas inesperadas, encontros casuais. Seu elemento {element} torna você especialmente receptivo a tais dicas!

⭐ <b>Astrofato</b>: Júpiter é o maior planeta do Sistema Solar! É tão grande que todos os outros planetas poderiam caber dentro dele juntos. Na astrologia, sua influência também é "grande" — traz crescimento, expansão e sorte!

🔮 Como usar esta informação

{name}, astrologia não é magia — é conhecimento de ritmos. Os planetas não ditam, sugerem momentos favoráveis. Suas ações determinam o resultado; os planetas apenas criam o pano de fundo.

Use início da semana para ações ativas, meio para comunicações, final para finalização e reflexão. E lembre-se: como <i>{sign}</i> do elemento {element}, você possui uma capacidade única de sentir fluxos energéticos. Confie em sua intuição — ela não vai te decepcionar! ✨"""
    }
    
    # Тексты на индонезийском
    sections_id = {
        "love": f"""❤️ CINTA & HUBUNGAN
untuk Anda, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Energi minggu ini
{name}, minggu ini membawa perubahan menarik dalam kehidupan pribadi Anda. Elemen Anda adalah {elem}, yang mempengaruhi bagaimana Anda membangun keintiman. Untuk tanda {elem}, penting untuk tidak memaksakan peristiwa, tetapi membiarkan hubungan berkembang secara alami.

🌱 <b>Senin-Selasa</b>: Waktu untuk kejujuran
{name}, Senin dan Selasa sempurna untuk percakapan jujur. Jika Anda ingin mengatakan sesuatu kepada pasangan tetapi menunda, sekaranglah waktunya. Kata-kata datang mudah, dan pasangan Anda siap mendengarkan. Rabu mungkin membawa sedikit ketegangan, jangan ambil kesalahpahaman kecil terlalu pribadi.

⭐ Fakta astro: Pada Senin, Bulan membentuk aspek harmonis dengan Venus, planet cinta. Ini menciptakan atmosfer keterbukaan dan pemahaman.

💞 Kamis-Jumat: Puncak harmoni
Kamis dan Jumat adalah hari paling harmonis untuk kedekatan. Emosi menjadi lebih lembut, lebih mudah menemukan kesamaan. {name}, waktu yang bagus untuk kencan romantis, rencana bersama atau sekadar waktu berkualitas bersama. Jika Anda lajang, hari-hari ini menguntungkan untuk koneksi baru.

🌈 Akhir pekan: Waktu refleksi
Sabtu mungkin terasa agak kacau, banyak kebisingan eksternal dan gangguan. {name}, lebih baik menghabiskan waktu di lingkungan tenang daripada di kerumunan berisik. Minggu adalah hari untuk merefleksikan: apa yang berhasil dalam hubungan Anda, apa yang perlu perhatian, apa yang layak diubah.

🔮 Saran astrolog
{name}, jangan coba kendalikan perasaan, baik milik Anda maupun orang lain. Biarkan hubungan menjadi apa adanya. Ketulusan sekarang lebih berharga daripada perilaku sempurna.""",

        "career": f"""💼 KARIER & PROYEK
untuk Anda, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Gambaran umum
{name}, bidang profesional Anda minggu ini memerlukan fokus dan konsistensi. Tanda Anda adalah {sign}, memberi Anda kekuatan unik di tempat kerja. Gunakan sepenuhnya.

🌱 <b>Senin-Selasa</b>: Bersihkan tunggakan
Awal minggu adalah waktu untuk membersihkan tunggakan. {name}, tugas lama yang tergantung selama berbulan-bulan selesai dengan mudah sekarang. Jangan tunda, luangkan beberapa jam dan urus pekerjaan yang menumpuk. Selasa membawa respons untuk upaya Anda sebelumnya: hasil, email, keputusan.

⭐ Fakta astro: Merkurius, planet komunikasi dan kesepakatan, membentuk aspek harmonis dengan Jupiter pada Selasa. Ini waktu yang menguntungkan untuk menandatangani kontrak dan menegosiasikan kenaikan.

💼 Rabu-Kamis: Komunikasi aktif
Pertengahan minggu adalah periode komunikasi aktif. Pertemuan, negosiasi, kesepakatan. {name}, jadilah tepat dalam perumusan, dokumentasikan kesepakatan. Kamis sangat baik untuk pekerjaan proses yang detail. Atur dokumen, tugas, dan rencana Anda.

🎯 <b>Jumat-Minggu</b>: Penyelesaian dan strategi
Jumat mendukung penyelesaian. {name}, apa yang membutuhkan dorongan terakhir selesai sekarang. Sabtu adalah hari kehati-hatian: jangan membuat keputusan terburu-buru, terutama tentang perubahan besar. Minggu adalah waktu untuk strategi: ke mana bergerak, prioritas mana yang dipilih.

🔮 Saran astrolog
{name}, fokus pada kualitas, bukan kuantitas. Lebih baik melakukan tiga hal dengan sempurna daripada sepuluh dengan buruk. Delegasikan apa yang tidak memerlukan keterlibatan pribadi Anda.""",

        "health": f"""🌿 KESEHATAN & KESEJAHTERAAN
untuk Anda, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Peta energi minggu ini
{name}, elemen Anda adalah {elem}, yang menentukan bagaimana Anda memulihkan kekuatan. Untuk tanda {elem}, penting untuk memantau keseimbangan antara aktivitas dan istirahat.

⚡ <b>Senin-Rabu</b>: Aktivitas tinggi
Awal minggu adalah periode aktivitas tinggi. {name}, banyak energi, ingin mencapai segalanya. Itu bagus, tetapi jangan melebih-lebihkan kapasitas Anda. Rabu mungkin membawa penurunan kecil, itu normal, beri diri Anda istirahat.

⭐ Fakta astro: Pada Rabu, Bulan bertransisi ke fase waxing, periode alami peningkatan kekuatan hidup. Tubuh Anda merasakan ritme ini di tingkat seluler.

💪 Kamis-Jumat: Puncak sumber daya
Kamis dan Jumat adalah hari paling energik. Jika Anda perlu melakukan sesuatu yang membutuhkan kekuatan dan konsentrasi, rencanakan untuk hari-hari ini. {name}, aktivitas fisik sekarang sangat bermanfaat: olahraga, jalan-jalan, menari, apa pun yang membuat tubuh Anda bergerak.

🧘 Penting tentang pemulihan
{name}, elemen Anda adalah {elem}. Ini menentukan apa yang Anda butuhkan untuk pulih. Jangan mencoba menyalin metode orang lain, dengarkan tubuh Anda.

Untuk tanda {elem} berfungsi: {"aktivitas dan gerakan, semakin Anda bergerak, semakin banyak energi muncul. Olahraga, menari, tempat baru, ini bahan bakar Anda" if elem == "fire" else "istirahat dan kenyamanan, Anda membutuhkan kedamaian nyata. Mandi air hangat, pijat, makanan lezat, tempat tidur empuk, ini pemulihan Anda" if elem == "earth" else "komunikasi dan pergantian pemandangan, Anda membutuhkan kesan dan percakapan baru. Pertemuan dengan teman, ceramah menarik, perjalanan, ini mengisi Anda" if elem == "air" else "kesendirian dan kedekatan dengan alam, Anda membutuhkan kesunyian dan kontak dengan air. Jalan-jalan di tepi laut, waktu sendiri, meditasi, ini sumber kekuatan Anda"}.

🌙 <b>Akhir pekan</b>: Perhatian pada tubuh
Sabtu adalah hari untuk memberi perhatian pada tubuh Anda. {name}, dengarkan sinyal: apa yang sakit, apa yang tegang, apa yang perlu perawatan. Minggu adalah waktu untuk merencanakan minggu depan dengan mempertimbangkan sumber energi Anda.

🔮 Saran astrolog
{name}, tidur, air, gerakan adalah tiga pilar energi sehat. Jangan berhemat pada mereka.""",

        "money": f"""💰 UANG & SUMBER DAYA
untuk Anda, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Iklim keuangan
{name}, minggu ini bukan tentang terobosan keuangan mendadak, tetapi tentang pengelolaan cerdas apa yang Anda miliki. Tanda Anda adalah {sign}, dan Anda memiliki hubungan khusus dengan uang yang khas untuk tanda ini.

🔍 Senin-Rabu: Peninjauan
Awal minggu adalah waktu untuk meninjau pengeluaran. {name}, lihat dengan hati-hati ke mana uang pergi. Mungkin ada langganan yang tidak Anda gunakan, atau pengeluaran yang bisa Anda hindari. Rabu adalah hari yang baik untuk membayar tagihan dan menutup kewajiban keuangan.

⭐ Fakta astro: Pada Selasa, Merkurius membentuk aspek menguntungkan dengan Saturnus, planet struktur dan tanggung jawab. Ini momen yang sangat baik untuk perencanaan keuangan dan keputusan jangka panjang.

💼 Kamis-Jumat: Negosiasi
Pertengahan minggu mendukung negosiasi tentang uang: gaji, honorarium, harga. {name}, jadilah spesifik dengan angka, dokumentasikan kesepakatan. Jumat mungkin membawa bonus kecil yang menyenangkan atau pengembalian utang.

🌙 <b>Akhir pekan</b>: Perencanaan
Akhir pekan bukan waktu terbaik untuk pembelian besar atau keputusan keuangan. Terutama Sabtu, banyak emosi, sedikit perhitungan sober. Minggu adalah hari untuk merencanakan keuangan untuk minggu atau bulan depan.

💎 Tentang tabungan
{name}, jika memungkinkan, sisihkan setidaknya jumlah kecil. Tidak harus banyak, keteraturan adalah kuncinya. Bahkan 5-10% dari pendapatan akan menjadi bantalan yang baik dalam setahun.

🔮 Saran astrolog
{name}, uang mencintai perhatian dan rasa hormat. Catat pendapatan dan pengeluaran, setidaknya perkiraan. Ini memberi kontrol dan ketenangan.""",

        "energy": f"""⚡ ENERGI & KEKUATAN HIDUP
untuk Anda, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Ramalan energi minggu ini
{name}, elemen Anda adalah {elem}, dan ini adalah kunci untuk memahami ritme energi Anda. Untuk tanda {elem}, minggu ini akan menjadi waktu penemuan penting tentang sumber daya Anda sendiri.

🚀 Senin-Selasa: Awal tinggi
Awal minggu membawa lonjakan energi. {name}, Anda akan merasa bisa memindahkan gunung. Itu benar, tetapi jangan tertipu, sumber daya tidak tak terbatas. Gunakan hari-hari ini untuk tugas paling penting yang membutuhkan fokus dan usaha.

⭐ Fakta astro: Pada Senin, Mars, planet aksi dan energi, membentuk aspek harmonis dengan Matahari. Ini memberi lonjakan vitalitas dan keinginan untuk bertindak.

⚖️ <b>Rabu-Kamis</b>: Titik keseimbangan
Pertengahan minggu adalah waktu keseimbangan. Energi stabil tetapi tidak lagi melimpah. {name}, ini waktu sempurna untuk pekerjaan ritmis tanpa terburu-buru. Tanda Anda {sign} sangat sensitif terhadap kelebihan beban sekarang, ingat ini.

🔥 <b>Jumat</b>: Puncak aktivitas
Jumat bisa menjadi hari paling produktif minggu ini. Jika Anda perlu menyelesaikan proyek, mengadakan pertemuan penting atau melakukan sesuatu yang membutuhkan energi maksimum, rencanakan untuk Jumat. {name}, elemen Anda {elem} pada hari ini sangat mendukung untuk tindakan aktif.

🌙 <b>Akhir pekan</b>: Waktu pemulihan
Akhir pekan bukan untuk kepahlawanan. {name}, tubuh Anda memberi sinyal kebutuhan istirahat. Dengarkan sinyal ini. Untuk tanda {sign}, pemulihan sangat penting. Istirahat berkualitas di akhir pekan menentukan produktivitas minggu depan.

💡 <b>Apa yang akan mendukung energi</b>:
Untuk elemen {elem}: {"gerakan, udara segar, air (setidaknya 1,5L per hari). Semakin Anda bergerak, semakin banyak energi muncul" if elem == "fire" else "istirahat, kenyamanan, praktik tubuh. Anda membutuhkan kedamaian nyata untuk mengisi ulang" if elem == "earth" else "komunikasi, pergantian pemandangan, stimulasi intelektual. Kesan baru mengisi Anda" if elem == "air" else "kesendirian, pelepasan emosional, kedekatan dengan alam. Air dan kesunyian adalah sumber Anda"}

Tidur 7-8 jam (jangan berhemat pada ini, {name})
Jeda setiap 90 menit bekerja
Kontak dengan alam (bahkan 15 menit di taman penting)

🔮 Saran astrolog
{name}, energi bukan sesuatu untuk dihabiskan sampai tetes terakhir. Ini sumber daya yang perlu diinvestasikan dengan bijak. Lebih baik melakukan lebih sedikit tetapi mempertahankan sumber daya daripada terbakar di pertengahan minggu.""",

        "advice": f"""✨ NASIHAT UTAMA MINGGU INI
untuk Anda, {name} • {sign_emoji} <i>{sign_translated}</i>

💫 Tanda Anda dan karakteristiknya
{name}, Anda adalah {sign}, dan Anda memiliki kekuatan unik Anda sendiri. Elemen {elem} menentukan bagaimana Anda berinteraksi dengan dunia.

🎯 Apa yang harus dilakukan minggu ini
1️⃣ Prioritas: {name}, jangan mencoba melakukan semuanya. Pilih 2-3 tugas utama dan fokus pada mereka. Sisanya bisa menunggu.

2️⃣ Komunikasi: Pertengahan minggu (Selasa-Kamis) adalah waktu terbaik untuk percakapan penting. Kata-kata Anda akan didengar, dan ide-ide dipahami dengan benar.

3️⃣ Keputusan: Hindari membuat keputusan penting pada Sabtu. Terlalu banyak emosi dan sedikit kejelasan. {name}, tunda sampai Senin.

4️⃣ Istirahat: Bahkan jika Anda merasa berenergi, jangan lupa pemulihan. Tidur 7-8 jam bukan kemewahan, itu kebutuhan.

5️⃣ Hubungan: Jumat ideal untuk menyambung kembali dengan mereka yang Anda salah paham. {name}, emosi sekarang lebih lembut, kata-kata datang lebih mudah.

⭐ Fakta astro: Pada Jumat, Venus membentuk aspek harmonis dengan Neptunus, ini meningkatkan empati, pemahaman dan kemampuan untuk memaafkan.

⚠️ Apa yang harus dihindari
Jangan tersebar dalam tugas kecil di awal minggu
Jangan abaikan intuisi, jika sesuatu terasa salah, mungkin memang demikian
Jangan berhemat pada alat dan bantuan yang benar-benar mempercepat pekerjaan

💎 Mantra minggu ini
"{name}, saya memilih yang esensial, melepaskan yang sekunder dan mempercayai ritme saya."

🔮 P.S. dari astrolog
{name}, ingat: horoskop bukan skrip kaku, tetapi petunjuk. Tindakan dan pilihan Anda menentukan hasilnya. Gunakan astrologi sebagai alat kesadaran, bukan sebagai alasan untuk pasivitas.""",

        "astrofacts": f"""⭐ FAKTA ASTRO MINGGU INI
untuk Anda, {name} • {sign_emoji} <i>{sign_translated}</i> • {elem_emoji} <i>{element_translated}</i>

🌟 Pengaruh planet minggu ini

{name}, mari kita pahami planet mana yang bekerja untuk Anda minggu ini dan bagaimana menggunakan energi mereka paling efektif!

🌙 Bulan dan bidang emosional Anda

Senin dan Selasa, Bulan melewati tanda yang harmonis untuk <i>{sign}</i>. Ini berarti intuisi Anda tajam, emosi stabil, dan keputusan datang dengan mudah. {name}, gunakan hari-hari ini untuk pilihan penting — Anda tidak akan salah!

Rabu Bulan bertransisi ke fase waxing. Untuk tanda {element}, ini adalah waktu peningkatan alami kekuatan hidup. Jika Anda merasakan penurunan, setelah Rabu energi akan kembali.

⭐ <b>Fakta astro</b>: Bulan menyelesaikan siklus penuh dalam 29,5 hari, tetapi pengaruhnya pada setiap tanda zodiak berubah setiap 2-3 hari. Sebagai perwakilan <i>{sign}</i>, Anda sangat sensitif terhadap transit bulan!

💫 Merkurius dan komunikasi

Merkurius — planet komunikasi dan kesepakatan — minggu ini sangat menguntungkan untuk <i>{sign}</i>. Selasa membentuk aspek harmonis dengan Jupiter (planet keberuntungan dan ekspansi).

Apa artinya ini untuk Anda, {name}? Kata-kata Anda akan memiliki bobot. Proposal akan diterima. Ide akan menemukan resonansi. Selasa dan Kamis adalah hari ideal untuk negosiasi, presentasi, percakapan penting.

⭐ <b>Fakta astro</b>: Merkurius adalah planet tercepat di Tata Surya, menyelesaikan orbit penuh mengelilingi Matahari hanya dalam 88 hari! Oleh karena itu, pengaruhnya berubah sering, memberi Anda banyak kesempatan untuk menangkap momen yang menguntungkan.

⚡ Mars dan aktivitas Anda

Mars — planet aksi — pada Senin membentuk aspek kuat dengan Matahari. {name}, ini memberi lonjakan tekad dan keinginan untuk bertindak! Untuk tanda {element}, ini sangat terasa — gunakan Senin untuk memulai hal-hal penting.

Tetapi hati-hati pada Sabtu! Mars akan memasuki aspek tegang dengan Saturnus. Hari ini bukan untuk tindakan berisiko dan gerakan mendadak. Lebih baik arahkan energi ke perencanaan, bukan implementasi.

⭐ <b>Fakta astro</b>: Mars menghabiskan sekitar 6-7 minggu di setiap tanda zodiak. Ketika Mars transit tanda atau elemen Anda {element}, Anda merasakan lonjakan kekuatan khusus dan keinginan untuk bertindak!

💝 Venus dan hubungan

Venus — planet cinta — Kamis dan Jumat melewati sektor yang menguntungkan untuk tanda {element}. {name}, hari-hari ini ideal untuk kedekatan, romansa, rekonsiliasi! Jika Anda perlu memperbaiki hubungan atau mengaku perasaan, pilih Kamis atau Jumat.

⭐ <b>Fakta astro</b>: Venus dan Mars adalah satu-satunya planet yang dinamai menurut dewa cinta dan perang. Aspek mereka satu sama lain menciptakan harmoni dalam hubungan atau gairah dan konflik. Minggu ini mereka dalam hubungan netral — kedamaian dan stabilitas dalam cinta!

🪐 Jupiter dan keberuntungan Anda

Jupiter — planet ekspansi dan peluang — berada dalam posisi yang menguntungkan untuk <i>{sign}</i> sepanjang minggu. {name}, ini berarti pertemuan acak bisa ternyata fatalistik, dan keputusan kecil bisa memiliki konsekuensi besar.

Perhatikan tanda-tanda takdir: angka berulang, panggilan tak terduga, pertemuan kebetulan. Elemen Anda {element} membuat Anda sangat peka terhadap petunjuk semacam itu!

⭐ <b>Fakta astro</b>: Jupiter adalah planet terbesar di Tata Surya! Ini sangat besar sehingga semua planet lain bisa muat di dalamnya bersama-sama. Dalam astrologi, pengaruhnya juga "besar" — membawa pertumbuhan, ekspansi, dan keberuntungan!

🔮 Bagaimana menggunakan informasi ini

{name}, astrologi bukan sihir — itu pengetahuan tentang ritme. Planet tidak mendikte, mereka menyarankan momen yang menguntungkan. Tindakan Anda menentukan hasilnya; planet hanya menciptakan latar belakang.

Gunakan awal minggu untuk tindakan aktif, tengah untuk komunikasi, akhir untuk penyelesaian dan refleksi. Dan ingat: sebagai <i>{sign}</i> dari elemen {element}, Anda memiliki kemampuan unik untuk merasakan aliran energi. Percayai intuisi Anda — itu tidak akan mengecewakan Anda! ✨"""
    }
    
    # Выбираем правильный набор текстов по языку
    sections_map = {
        "ru": sections_ru,
        "en": sections_en,
        "es": sections_es,
        "de": sections_de,
        "pt": sections_pt,
        "id": sections_id,
    }
    
    sections = sections_map.get(lang, sections_en)
    return sections.get(section, "Section in development...")

def _render_week_card(user: UserOnboarding, now_utc: datetime,
                      sel_topic: str="love", sel_day: int=1, mode: str="overview"):
    import logging
    logger = logging.getLogger(__name__)
    
    # Получаем язык напрямую из объекта user
    lang = _safe_lang(getattr(user, 'language', None) or getattr(user, 'language_code', None))
    
    logger.info(f"🔍 renderweekcard: user attributes: language={getattr(user, 'language', None)}, languagecode={getattr(user, 'language_code', None)}, detected lang={lang}")

    # Определяем контент в зависимости от режима
    if mode == "overview":
        # Используем ПОЛНОСТЬЮ улучшенную функцию из horoscope_week.py
        user_dict = {
            "user_id": user.user_id,
            "name": user.name,
            "language": lang,
            "timezone": getattr(user, 'timezone', None) or getattr(user, 'tz', None) or 'UTC',
            "zodiac_sign": user.zodiac_sign,
            "birth_date": user.birth_date,
        }
        
        logger.info(f"🔍 _render_week_card: generating full personalized week overview")
        
        # Генерируем полный длинный персонализированный гороскоп
        fullweektext = render_week_horoscope(user, now_utc)
        
        logger.info(f"🔍 renderweekcard: generated overview ({len(fullweektext)} chars)")

        # Создаём полную клавиатуру с разделами ТОЧНО как в месячном гороскопе
        sections_text = {
            "ru": {
                "overview": "🔮 Обзор недели",
                "astrofacts": "⭐ Астрофакты",
                "love": "❤️ Любовь",
                "career": "💼 Карьера", 
                "health": "🌿 Здоровье",
                "money": "💰 Деньги",
                "energy": "⚡ Энергия",
                "advice": "✨ Советы",
                "back": "🔙 Назад"
            },
            "en": {
                "overview": "🔮 Week overview",
                "astrofacts": "⭐ Astrofacts",
                "love": "❤️ Love",
                "career": "💼 Career",
                "health": "🌿 Health", 
                "money": "💰 Money",
                "energy": "⚡ Energy",
                "advice": "✨ Advice",
                "back": "🔙 Back"
            },
            "de": {
                "overview": "🔮 Wochenübersicht",
                "astrofacts": "⭐ Astrofakten",
                "love": "❤️ Liebe",
                "career": "💼 Karriere",
                "health": "🌿 Gesundheit",
                "money": "💰 Geld",
                "energy": "⚡ Energie",
                "advice": "✨ Ratschläge",
                "back": "🔙 Zurück"
            },
            "es": {
                "overview": "🔮 Resumen semanal",
                "astrofacts": "⭐ Astrohechos",
                "love": "❤️ Amor",
                "career": "💼 Carrera",
                "health": "🌿 Salud",
                "money": "💰 Dinero",
                "energy": "⚡ Energía",
                "advice": "✨ Consejos",
                "back": "🔙 Volver"
            },
            "pt": {
                "overview": "🔮 Visão semanal",
                "astrofacts": "⭐ Astrofatos",
                "love": "❤️ Amor",
                "career": "💼 Carreira",
                "health": "🌿 Saúde",
                "money": "💰 Dinheiro",
                "energy": "⚡ Energia",
                "advice": "✨ Conselhos",
                "back": "🔙 Voltar"
            },
            "id": {
                "overview": "🔮 Ringkasan mingguan",
                "astrofacts": "⭐ Astrofakta",
                "love": "❤️ Cinta",
                "career": "💼 Karier",
                "health": "🌿 Kesehatan",
                "money": "💰 Uang",
                "energy": "⚡ Energi",
                "advice": "✨ Saran",
                "back": "🔙 Kembali"
            },
        }
        
        buttons = sections_text.get(lang, sections_text["en"])
        
        # Структура кнопок: первая кнопка на всю ширину, как в месячном
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=buttons["overview"], callback_data="main:week")],
            [
                InlineKeyboardButton(text=buttons["astrofacts"], callback_data="week:section:astrofacts"),
                InlineKeyboardButton(text=buttons["love"], callback_data="week:section:love")
            ],
            [
                InlineKeyboardButton(text=buttons["career"], callback_data="week:section:career"),
                InlineKeyboardButton(text=buttons["health"], callback_data="week:section:health")
            ],
            [
                InlineKeyboardButton(text=buttons["money"], callback_data="week:section:money"),
                InlineKeyboardButton(text=buttons["energy"], callback_data="week:section:energy")
            ],
            [InlineKeyboardButton(text=buttons["advice"], callback_data="week:section:advice")],
            [InlineKeyboardButton(text=buttons["back"], callback_data="main:menu")]
        ])
        return fullweektext, kb
    else:
        # Детальный режим - используем старую логику
        start_local, end_local, _ = _week_span(now_utc, getattr(user, 'timezone', None) or getattr(user, 'tz', None) or 'UTC')
        span = _span_text(start_local, end_local, lang)
        L = UI[lang]

        radarenergy, radaremotion = _bars_pair()
        title = L["WEEK"].format(span=span)
        
        # Передаём start_local и user_id для персонализации текстов
        user_id = getattr(user, 'user_id', 0)
        sign = getattr(user, 'zodiac_sign', '').lower() if hasattr(user, 'zodiac_sign') else ''
        tldr  = L["TLDR"].format(line=_tldr(lang, start_local, user_id, sign))
        top   = _badges_text(start_local, end_local, lang)
        radar = L["RADAR"].format(energy=radarenergy, emotions=radaremotion)
        
        # Детальный контент по темам (с персонализацией)
        content = _content_for(sel_topic, sel_day, mode, lang, start_local, user_id, sign)

        lines: List[str] = [
            title, top, tldr, "",
            radar, L["HINT"], "",
            f"{L['THEMES']} {UI[lang]['LOVE']} {UI[lang]['CAREER']} {UI[lang]['ENERGY']} {UI[lang]['MONEY']}",
            "",
            "", *content, "", L["EXTRA"]
        ]
        kb = _make_kb(lang, sel_topic, sel_day, mode)
        return "\n".join([x for x in lines if x]), kb

# ============ ДЛИННЫЙ ПЕРСОНАЛИЗИРОВАННЫЙ ГОРОСКОП НА НЕДЕЛЮ ============
def _generate_full_week_overview(lang: str, seed: int, name: str, sign: str, element: str, span: str, badges: str) -> str:
    """
    Генерирует длинный красивый гороскоп на неделю с персонализацией.
    Каждую неделю пользователь получает новый вариант!
    """
    
    # Получаем переведенные названия знака и стихии
    sign_translated = SIGN_NAMES.get(lang, SIGN_NAMES.get('en', {})).get(sign.lower(), sign.title())
    element_translated = ELEMENT_NAMES.get(lang, ELEMENT_NAMES.get('en', {})).get(element.lower(), element.title())
    
    # Эмоджи знаков
    signemojimap = {
        "aries":"♈","taurus":"♉","gemini":"♊","cancer":"♋","leo":"♌",
        "virgo":"♍","libra":"♎","scorpio":"♏","sagittarius":"♐",
        "capricorn":"♑","aquarius":"♒","pisces":"♓",
    }
    signemoji = signemojimap.get(sign.lower(), "✨")
    
    # Эмоджи стихий
    elementemojimap = {
        "fire": "🔥",
        "earth": "🌍", 
        "air": "💨",
        "water": "💧"
    }
    elememoji = elementemojimap.get(element.lower(), "✨")
    
    # 3 варианта на русском
    WEEKVARIANTSRU = [
        f"""📅 НЕДЕЛЯ {span}
{badges}

💫 <b>{name}, твой персональный прогноз!</b>
{signemoji} Знак: {sign_translated} | {elememoji} Стихия: {element_translated}

🌟 Общая энергия недели

{name}, эта неделя принесёт тебе интересные возможности! Твоя стихия {element_translated} сейчас особенно активна, и это создаёт благоприятный фон для новых начинаний. Как <i>{sign_translated}</i>, ты чувствуешь эти изменения на интуитивном уровне.

Первая половина недели будет насыщенной — много информации, контактов, идей. {name}, важно не распыляться, а выбрать 2-3 ключевых направления и сосредоточиться на них. Твой знак <i>{sign_translated}</i> умеет фокусироваться, используй это!

Вторая половина недели станет более спокойной и гармоничной. Это время для завершения начатого и подведения промежуточных итогов.

📆 Прогноз по дням

<b>🌱 Понедельник-вторник</b>: Старт недели энергичный! {name}, ты почувствуешь прилив сил и желание действовать. Стихия {element_translated} даёт тебе дополнительный импульс. Понедельник идеален для планирования, а во вторник уже можно начинать реализацию. Старые задачи закрываются легко, новые идеи приходят сами.

<b>⚡ Среда</b>: Середина недели — точка баланса. {name}, сегодня важно сохранять спокойствие и не принимать поспешных решений. Для {sign_translated}-знаков среда может принести неожиданные новости или встречи. Будь открыт к возможностям!

<b>💫 Четверг-пятница</b>: Самые гармоничные дни недели! {name}, твоя стихия {element_translated} в четверг-пятницу работает на полную мощность. Это время для важных переговоров, встреч, решений. В пятницу особенно благоприятно завершать проекты и получать результаты своих усилий.

<b>🌙 Выходные</b>: Суббота требует осторожности — избегай импульсивных решений и крупных трат. {name}, лучше провести этот день в спокойной обстановке. Воскресенье идеально для планирования следующей недели и восстановления сил.

🎯 Ключевые моменты

• Лучшие дни для важных дел: <b>четверг-пятница</b>
• День для осторожности: <b>суббота</b>
• Твоя сила, {name}: умение чувствовать правильный момент (дар знака {sign})
• Что поддержит: опора на стихию {element} — она твой союзник на этой неделе

✨ Совет астролога

{name}, помни: как <i>{sign_translated}</i>, ты обладаешь особой интуицией. Доверяй своим ощущениям! Стихия {element_translated} сейчас на твоей стороне — используй её энергию мудро. Не пытайся успеть всё — лучше сделать меньше, но качественно.

Эта неделя создана для того, чтобы ты раскрыл свой потенциал. Действуй! 🌟""",

        f"""📅 НЕДЕЛЯ {span}
{badges}

✨ Персональный прогноз для {name}
{signemoji} Твой знак: {sign_translated} | {elememoji} Твоя стихия: {element_translated}

🔮 Что звёзды говорят о твоей неделе

{name}, перед тобой неделя возможностей и открытий! Планеты выстроились так, что твой знак {sign_translated} получает особую поддержку. Стихия {element_translated}, к которой ты принадлежишь, сейчас активизирована, и это даёт тебе дополнительные силы.

Начало недели будет динамичным. {name}, ты почувствуешь, что хочется действовать, менять, улучшать. Это правильный импульс — следуй за ним! Для {sign_translated}-знаков такие периоды особенно продуктивны.

К середине недели ритм немного замедлится, но это не спад, а переход на другую волну. Время для диалогов, обмена идеями, совместной работы.

Конец недели принесёт результаты и ясность. {name}, ты увидишь плоды своих усилий!

🗓 День за днём

🌅 <b>Понедельник</b>: Неделя открывается мощно! {name}, твоя энергия на пике. Стихия {element_translated} поддерживает тебя в начинаниях. Знак {sign} в понедельник особенно эффективен в планировании — используй это для постановки целей на неделю.

🔥 <b>Вторник</b>: День действий и результатов! {name}, то, что ты запланировал в понедельник, начинает реализовываться. Старые дела закрываются быстро, новые стартуют легко. Для стихии {element} вторник — один из сильнейших дней.

⚖️ <b>Среда</b>: Точка равновесия. {name}, сегодня важно слушать не только разум, но и интуицию. {sign}-знаки особенно чувствительны к сигналам среды — доверяй своим ощущениям!

💎 <b>Четверг</b>: Золотой день недели! {name}, четверг идеален для всего важного: переговоров, встреч, презентаций, решений. Твоя стихия {element_translated} в этот день даёт максимальную поддержку.

🎉 <b>Пятница</b>: Время собирать урожай! {name}, пятница благоприятна для завершений и подведения итогов. Знак {sign} в конце недели особенно силён в финализации проектов.

🧘 <b>Суббота-воскресенье</b>: Выходные для восстановления. {name}, суббота может быть немного хаотичной — лучше провести её спокойно. Воскресенье — день для себя, своих близких и планирования будущего.

💡 Важно знать

{name}, твой знак {sign_translated} принадлежит к стихии {element}, и это определяет твой подход к жизни. На этой неделе используй сильные стороны своего знака:
- Действуй, когда чувствуешь внутреннюю готовность
- Доверяй интуиции в неясных ситуациях  
- Опирайся на свою стихию {element} — она твой источник силы

🌟 Астрологический совет

{name}, не гонись за количеством — выбирай качество. Как <i>{sign_translated}</i>, ты можешь многое, но важно направить энергию в правильное русло. Стихия {element_translated} даёт тебе ресурс — используй его мудро!

Помни: звёзды предлагают возможности, но решения всегда за тобой. ✨""",

        f"""📅 ПРОГНОЗ НА НЕДЕЛЮ {span}
{badges}

🌟 {name}, специально для тебя!
{signemoji} Знак зодиака: {sign_translated} | {elememoji} Стихия: {element_translated}

💫 Астрологическая картина недели

{name}, эта семидневка обещает быть интересной! Твой знак {sign_translated} сейчас находится в благоприятном астрологическом аспекте, а стихия {element_translated} активна и готова поддержать тебя в начинаниях.

Неделя делится на две части: первая (пн-ср) — активная, динамичная, вторая (чт-вс) — более спокойная и результативная. {name}, важно понимать эти ритмы и действовать в соответствии с ними.

Для {sign_translated}-знаков сейчас особенно важно следовать интуиции. Твоя стихия {element_translated} подсказывает правильные решения — слушай внутренний голос!

📖 Подробный прогноз

🌱 Начало недели (Пн-Вт)

{name}, понедельник и вторник — твои дни для активных действий! Стихия {element_translated} даёт тебе энергию и драйв. Как <i>{sign_translated}</i>, ты сейчас особенно эффективен в том, что требует инициативы и решительности.

Понедельник идеален для: планирования, запуска новых проектов, важных звонков и встреч. Вторник — для реализации задуманного и получения первых результатов.

{name}, не бойся проявлять инициативу! Твой знак {sign_translated} в начале недели поддержан планетами.

⚡ Середина недели (Среда)

Среда — переломный момент. {name}, сегодня темп немного снижается, но это не значит, что нужно останавливаться. Просто переключись с активных действий на коммуникации и обмен информацией.

Для стихии {element} среда — время для размышлений и анализа. {name}, как <i>{sign_translated}</i>, ты умеешь видеть детали — используй это!

💎 Вторая половина (Чт-Пт)

{name}, четверг и пятница — звёздные дни! Твоя стихия {element_translated} работает на полную мощность, знак {sign_translated} получает максимальную поддержку планет. Это время для важных шагов, решений, финализации проектов.

Четверг особенно благоприятен для: переговоров, заключения сделок, важных встреч. Пятница идеальна для: подведения итогов, получения результатов, завершения начатого.

{name}, не упусти эти дни — они самые продуктивные на неделе!

🌙 Выходные (Сб-Вс)

Суббота требует внимательности. {name}, избегай импульсивных решений и крупных трат. Лучше провести день в спокойной обстановке, с близкими или наедине с собой.

Воскресенье — день для восстановления и планирования. {name}, как <i>{sign_translated}</i>, ты нуждаешься в балансе активности и отдыха. Стихия {element_translated} требует перезагрузки — дай себе это!

🎯 Твои козыри на этой неделе

{name}, у тебя есть несколько сильных карт:
1. Знак {sign} — даёт тебе особые способности и интуицию
2. Стихия {element_translated} — твой источник энергии и вдохновения  
3. Планетарная поддержка — особенно в четверг-пятницу
4. Внутренняя мудрость — доверяй своим ощущениям!

✨ Заключительный совет

{name}, помни: ты — {sign}, и у тебя есть уникальные качества, которые помогут пройти эту неделю успешно. Опирайся на стихию {element}, слушай интуицию, действуй в гармонии с ритмами недели.

Звёзды на твоей стороне. Действуй с уверенностью! 🌟"""
    ]
    
    # 3 варианта на английском
    WEEKVARIANTSEN = [
        f"""📅 WEEK {span}
{badges}

💫 {name}, your personal forecast!
{signemoji} Sign: {sign_translated} | {elememoji} Element: {element_translated}

🌟 Week's Overall Energy

{name}, this week brings you interesting opportunities! Your element {element} is especially active now, creating a favorable background for new beginnings. As <i>{sign}</i>, you feel these changes on an intuitive level.

The first half of the week will be intense — lots of information, contacts, ideas. {name}, it's important not to scatter your energy, but choose 2-3 key directions and focus on them. Your sign {sign} knows how to focus — use this!

The second half of the week becomes calmer and more harmonious. This is time for completing what's started and taking stock.

📆 Day-by-Day Forecast

🌱 <b>Monday-Tuesday</b>: Week starts energetically! {name}, you'll feel a surge of strength and desire to act. Element {element} gives you extra momentum. Monday is ideal for planning, Tuesday for starting implementation. Old tasks close easily, new ideas come naturally.

⚡ <b>Wednesday</b>: Midweek — balance point. {name}, today it's important to stay calm and not make hasty decisions. For {sign} signs, Wednesday may bring unexpected news or meetings. Be open to opportunities!

💫 <b>Thursday-Friday</b>: Most harmonious days of the week! {name}, your element {element} on Thursday-Friday works at full power. This is time for important negotiations, meetings, decisions. Friday is especially favorable for completing projects and getting results.

🌙 <b>Weekend</b>: Saturday requires caution — avoid impulsive decisions and big expenses. {name}, better spend this day in a calm setting. Sunday is perfect for planning next week and restoring energy.

🎯 Key Points

• Best days for important matters: Thursday-Friday
• Day for caution: Saturday
• Your strength, {name}: ability to sense the right moment (gift of sign {sign})
• What supports you: reliance on element {element} — it's your ally this week

✨ Astrologer's Advice

{name}, remember: as <i>{sign}</i>, you possess special intuition. Trust your feelings! Element {element} is on your side now — use its energy wisely. Don't try to do everything — better do less, but with quality.

This week is created for you to reveal your potential. Take action! 🌟""",

        f"""📅 WEEK {span}
{badges}

✨ Personal forecast for {name}
{signemoji} Your sign: {sign_translated} | {elememoji} Your element: {element_translated}

🔮 What stars say about your week

{name}, you're facing a week of opportunities and discoveries! Planets aligned so your sign {sign} receives special support. Element {element}, to which you belong, is now activated, giving you additional strength.

Week's start will be dynamic. {name}, you'll feel you want to act, change, improve. This is the right impulse — follow it! For {sign} signs, such periods are especially productive.

By midweek the rhythm slows slightly, but this isn't decline, it's transition to another wave. Time for dialogues, exchanging ideas, collaborative work.

Week's end brings results and clarity. {name}, you'll see fruits of your efforts!

🗓 Day by Day

🌅 <b>Monday</b>: Week opens powerfully! {name}, your energy is at peak. Element {element} supports you in beginnings. Sign {sign} on Monday is especially effective in planning — use this for setting week's goals.

🔥 <b>Tuesday</b>: Day of actions and results! {name}, what you planned on Monday starts realizing. Old matters close quickly, new ones start easily. For element {element} Tuesday is one of the strongest days.

⚖️ <b>Wednesday</b>: Balance point. {name}, today it's important to listen not only to mind but also intuition. {sign} signs are especially sensitive to environment signals — trust your feelings!

💎 <b>Thursday</b>: Golden day of the week! {name}, Thursday is ideal for everything important: negotiations, meetings, presentations, decisions. Your element {element} this day gives maximum support.

🎉 <b>Friday</b>: Time to harvest! {name}, Friday is favorable for completions and summing up. Sign {sign} at week's end is especially strong in finalizing projects.

🧘 <b>Saturday-Sunday</b>: Weekend for recovery. {name}, Saturday may be somewhat chaotic — better spend it calmly. Sunday — day for yourself, your loved ones and planning future.

💡 Important to Know

{name}, your sign {sign} belongs to element {element}, and this determines your approach to life. This week use your sign's strengths:
- Act when you feel inner readiness
- Trust intuition in unclear situations
- Rely on your element {element} — it's your source of strength

🌟 Astrological Advice

{name}, don't chase quantity — choose quality. As <i>{sign}</i>, you can do much, but it's important to direct energy in the right direction. Element {element} gives you resource — use it wisely!

Remember: stars offer opportunities, but decisions are always yours. ✨""",

        f"""📅 FORECAST FOR WEEK {span}
{badges}

🌟 {name}, especially for you!
{signemoji} Zodiac sign: {sign_translated} | {elememoji} Element: {element_translated}

💫 Week's Astrological Picture

{name}, this seven-day period promises to be interesting! Your sign {sign} is now in favorable astrological aspect, and element {element} is active and ready to support you in endeavors.

Week divides into two parts: first (Mon-Wed) — active, dynamic, second (Thu-Sun) — calmer and more productive. {name}, it's important to understand these rhythms and act accordingly.

For {sign} signs now it's especially important to follow intuition. Your element {element} suggests right decisions — listen to inner voice!

📖 Detailed Forecast

🌱 Week's Start (Mon-Tue)

{name}, Monday and Tuesday are your days for active actions! Element {element} gives you energy and drive. As <i>{sign}</i>, you're now especially effective in what requires initiative and decisiveness.

Monday is ideal for: planning, launching new projects, important calls and meetings. Tuesday — for realizing what's conceived and getting first results.

{name}, don't fear showing initiative! Your sign {sign} at week's start is supported by planets.

⚡ Midweek (Wednesday)

Wednesday — turning point. {name}, today pace slightly decreases, but this doesn't mean you should stop. Just switch from active actions to communications and information exchange.

For element {element} Wednesday is time for reflection and analysis. {name}, as <i>{sign}</i>, you can see details — use this!

💎 Second Half (Thu-Fri)

{name}, Thursday and Friday — stellar days! Your element {element} works at full power, sign {sign} receives maximum planet support. This is time for important steps, decisions, finalizing projects.

Thursday especially favorable for: negotiations, making deals, important meetings. Friday ideal for: summing up, getting results, completing what's started.

{name}, don't miss these days — they're most productive of the week!

🌙 Weekend (Sat-Sun)

Saturday requires attentiveness. {name}, avoid impulsive decisions and large expenses. Better spend day in calm setting, with loved ones or alone.

Sunday — day for recovery and planning. {name}, as <i>{sign}</i>, you need balance of activity and rest. Element {element} requires recharge — give yourself this!

🎯 Your Trump Cards This Week

{name}, you have several strong cards:
1. Sign {sign} — gives you special abilities and intuition
2. Element {element} — your source of energy and inspiration
3. Planetary support — especially Thursday-Friday
4. Inner wisdom — trust your feelings!

✨ Final Advice

{name}, remember: you're {sign}, and you have unique qualities that will help you go through this week successfully. Rely on element {element}, listen to intuition, act in harmony with week's rhythms.

Stars are on your side. Act with confidence! 🌟"""
    ]
    
    # 3 варианта на немецком
    WEEKVARIANTSDE = [
        f"""📅 WOCHE {span}
{badges}

💫 {name}, deine persönliche Prognose!
{signemoji} Zeichen: {sign_translated} | {elememoji} Element: {element_translated}

🌟 Gesamtenergie der Woche

{name}, diese Woche bringt dir interessante Möglichkeiten! Dein Element {element} ist jetzt besonders aktiv und schafft einen günstigen Hintergrund für neue Anfänge. Als <i>{sign}</i> fühlst du diese Veränderungen auf intuitiver Ebene.

Die erste Wochenhälfte wird intensiv — viele Informationen, Kontakte, Ideen. {name}, wichtig ist, dich nicht zu verzetteln, sondern 2-3 Hauptrichtungen zu wählen und dich darauf zu konzentrieren. Dein Zeichen {sign} kann sich fokussieren — nutze das!

Die zweite Wochenhälfte wird ruhiger und harmonischer. Dies ist die Zeit, Begonnenes abzuschließen und Zwischenbilanz zu ziehen.

📆 Prognose nach Tagen

🌱 <b>Montag-Dienstag</b>: Wochenstart ist energiegeladen! {name}, du wirst einen Kraftschub und Handlungsdrang spüren. Element {element} gibt dir zusätzlichen Impuls. Montag ideal für Planung, Dienstag für Umsetzungsbeginn. Alte Aufgaben schließen sich leicht, neue Ideen kommen von selbst.

⚡ <b>Mittwoch</b>: Wochenmitte — Gleichgewichtspunkt. {name}, heute ist es wichtig, Ruhe zu bewahren und keine voreiligen Entscheidungen zu treffen. Für {sign}-Zeichen kann Mittwoch unerwartete Nachrichten oder Begegnungen bringen. Sei offen für Möglichkeiten!

💫 <b>Donnerstag-Freitag</b>: Harmonischste Tage der Woche! {name}, dein Element {element} arbeitet Donnerstag-Freitag mit voller Kraft. Dies ist Zeit für wichtige Verhandlungen, Meetings, Entscheidungen. Freitag ist besonders günstig für Projektabschlüsse und Ergebnisse.

🌙 <b>Wochenende</b>: Samstag erfordert Vorsicht — vermeide impulsive Entscheidungen und große Ausgaben. {name}, besser diesen Tag in ruhiger Atmosphäre verbringen. Sonntag perfekt für Planung der nächsten Woche und Kraftwiederherstellung.

🎯 Schlüsselpunkte

• Beste Tage für wichtige Angelegenheiten: Donnerstag-Freitag
• Tag für Vorsicht: Samstag
• Deine Stärke, {name}: Fähigkeit, den richtigen Moment zu spüren (Gabe des Zeichens {sign})
• Was unterstützt: Vertrauen auf Element {element} — es ist dein Verbündeter diese Woche

✨ Rat des Astrologen

{name}, denk dran: als <i>{sign}</i> besitzt du besondere Intuition. Vertraue deinen Gefühlen! Element {element} ist jetzt auf deiner Seite — nutze seine Energie weise. Versuch nicht alles zu schaffen — besser weniger, aber mit Qualität.

Diese Woche ist geschaffen, damit du dein Potenzial entfaltest. Handle! 🌟""",

        f"""📅 WOCHE {span}
{badges}

✨ Persönliche Prognose für {name}
{signemoji} Dein Zeichen: {sign_translated} | {elememoji} Dein Element: {element_translated}

🔮 Was die Sterne über deine Woche sagen

{name}, vor dir liegt eine Woche der Möglichkeiten und Entdeckungen! Die Planeten haben sich so ausgerichtet, dass dein Zeichen {sign} besondere Unterstützung erhält. Element {element}, zu dem du gehörst, ist jetzt aktiviert und gibt dir zusätzliche Kraft.

Wochenbeginn wird dynamisch. {name}, du wirst spüren, dass du handeln, verändern, verbessern möchtest. Das ist der richtige Impuls — folge ihm! Für {sign}-Zeichen sind solche Perioden besonders produktiv.

Zur Wochenmitte verlangsamt sich das Tempo etwas, aber das ist kein Abstieg, sondern Übergang auf eine andere Welle. Zeit für Dialoge, Ideenaustausch, gemeinsame Arbeit.

Wochenende bringt Ergebnisse und Klarheit. {name}, du wirst Früchte deiner Bemühungen sehen!

🗓 Tag für Tag

🌅 <b>Montag</b>: Woche öffnet sich kraftvoll! {name}, deine Energie ist auf dem Höhepunkt. Element {element} unterstützt dich bei Anfängen. Zeichen {sign} ist montags besonders effektiv in Planung — nutze dies für Wochenziele.

🔥 <b>Dienstag</b>: Tag der Taten und Ergebnisse! {name}, was du montags geplant hast, beginnt sich zu verwirklichen. Alte Angelegenheiten schließen sich schnell, neue starten leicht. Für Element {element} ist Dienstag einer der stärksten Tage.

⚖️ <b>Mittwoch</b>: Gleichgewichtspunkt. {name}, heute ist wichtig nicht nur Verstand zu hören, sondern auch Intuition. {sign}-Zeichen sind besonders sensibel für Umgebungssignale — vertraue deinen Gefühlen!

💎 <b>Donnerstag</b>: Goldener Tag der Woche! {name}, Donnerstag ist ideal für alles Wichtige: Verhandlungen, Meetings, Präsentationen, Entscheidungen. Dein Element {element} gibt an diesem Tag maximale Unterstützung.

🎉 <b>Freitag</b>: Zeit zu ernten! {name}, Freitag ist günstig für Abschlüsse und Resümees. Zeichen {sign} am Wochenende ist besonders stark im Finalisieren von Projekten.

🧘 <b>Samstag-Sonntag</b>: Wochenende zur Erholung. {name}, Samstag kann etwas chaotisch sein — besser ruhig verbringen. Sonntag — Tag für dich, deine Lieben und Zukunftsplanung.

💡 Wichtig zu wissen

{name}, dein Zeichen {sign} gehört zum Element {element}, und das bestimmt deinen Lebensansatz. Diese Woche nutze die Stärken deines Zeichens:
- Handle, wenn du innere Bereitschaft fühlst
- Vertraue Intuition in unklaren Situationen
- Stütze dich auf dein Element {element} — es ist deine Kraftquelle

🌟 Astrologischer Rat

{name}, jage nicht nach Quantität — wähle Qualität. Als <i>{sign}</i> kannst du viel, aber wichtig ist, Energie in richtige Richtung zu lenken. Element {element} gibt dir Ressource — nutze sie weise!

Denk dran: Sterne bieten Möglichkeiten, aber Entscheidungen liegen immer bei dir. ✨""",

        f"""📅 PROGNOSE FÜR WOCHE {span}
{badges}

🌟 {name}, speziell für dich!
{signemoji} Sternzeichen: {sign_translated} | {elememoji} Element: {element_translated}

💫 Astrologisches Bild der Woche

{name}, diese Sieben-Tage-Periode verspricht interessant zu werden! Dein Zeichen {sign} befindet sich jetzt in günstigem astrologischen Aspekt, und Element {element} ist aktiv und bereit, dich bei Vorhaben zu unterstützen.

Woche teilt sich in zwei Teile: erster (Mo-Mi) — aktiv, dynamisch, zweiter (Do-So) — ruhiger und produktiver. {name}, wichtig ist, diese Rhythmen zu verstehen und entsprechend zu handeln.

Für {sign}-Zeichen ist jetzt besonders wichtig, Intuition zu folgen. Dein Element {element} schlägt richtige Entscheidungen vor — höre auf innere Stimme!

📖 Detaillierte Prognose

🌱 Wochenbeginn (Mo-Di)

{name}, Montag und Dienstag sind deine Tage für aktive Handlungen! Element {element} gibt dir Energie und Drive. Als <i>{sign}</i> bist du jetzt besonders effektiv in dem, was Initiative und Entschlossenheit erfordert.

Montag ideal für: Planung, Start neuer Projekte, wichtige Anrufe und Meetings. Dienstag — für Umsetzung des Geplanten und erste Ergebnisse.

{name}, hab keine Angst Initiative zu zeigen! Dein Zeichen {sign} wird zu Wochenbeginn von Planeten unterstützt.

⚡ Wochenmitte (Mittwoch)

Mittwoch — Wendepunkt. {name}, heute verlangsamt sich das Tempo etwas, aber das bedeutet nicht, dass du stoppen sollst. Wechsle einfach von aktiven Handlungen zu Kommunikation und Informationsaustausch.

Für Element {element} ist Mittwoch Zeit für Überlegung und Analyse. {name}, als <i>{sign}</i> kannst du Details sehen — nutze das!

💎 Zweite Hälfte (Do-Fr)

{name}, Donnerstag und Freitag — Sternentage! Dein Element {element} arbeitet mit voller Kraft, Zeichen {sign} erhält maximale Planetenunterstützung. Dies ist Zeit für wichtige Schritte, Entscheidungen, Projektfinalisierung.

Donnerstag besonders günstig für: Verhandlungen, Geschäftsabschlüsse, wichtige Meetings. Freitag ideal für: Resümee, Ergebnisse, Abschluss Begonnenes.

{name}, verpasse diese Tage nicht — sie sind produktivste der Woche!

🌙 Wochenende (Sa-So)

Samstag erfordert Aufmerksamkeit. {name}, vermeide impulsive Entscheidungen und große Ausgaben. Besser Tag in ruhiger Umgebung verbringen, mit Lieben oder allein.

Sonntag — Tag für Erholung und Planung. {name}, als <i>{sign}</i> brauchst du Balance von Aktivität und Ruhe. Element {element} braucht Neustart — gib dir das!

🎯 Deine Trümpfe diese Woche

{name}, du hast mehrere starke Karten:
1. Zeichen {sign} — gibt dir besondere Fähigkeiten und Intuition
2. Element {element} — deine Quelle von Energie und Inspiration
3. Planetare Unterstützung — besonders Donnerstag-Freitag
4. Innere Weisheit — vertraue deinen Gefühlen!

✨ Abschließender Rat

{name}, denk dran: du bist {sign}, und du hast einzigartige Qualitäten, die dir helfen diese Woche erfolgreich zu meistern. Stütze dich auf Element {element}, höre auf Intuition, handle in Harmonie mit Wochenrhythmen.

Sterne sind auf deiner Seite. Handle mit Zuversicht! 🌟"""
    ]
    
    # 2 варианта на испанском
    WEEKVARIANTSES = [
        f"""📅 SEMANA {span}
{badges}

💫 {name}, ¡tu pronóstico personal!
{signemoji} Signo: {sign_translated} | {elememoji} Elemento: {element_translated}

🌟 Energía general de la semana

{name}, ¡esta semana te trae oportunidades interesantes! Tu elemento {element} está especialmente activo ahora, creando un trasfondo favorable para nuevos comienzos. Como <i>{sign}</i>, sientes estos cambios a nivel intuitivo.

La primera mitad de la semana será intensa — mucha información, contactos, ideas. {name}, es importante no dispersarte, sino elegir 2-3 direcciones clave y concentrarte en ellas. Tu signo {sign_translated} sabe cómo enfocarse — ¡úsalo!

La segunda mitad de la semana se vuelve más tranquila y armoniosa. Es tiempo para completar lo comenzado y hacer balance.

📆 Pronóstico día a día

🌱 <b>Lunes-Martes</b>: ¡La semana comienza con energía! {name}, sentirás un impulso de fuerza y deseo de actuar. El elemento {element} te da impulso extra. El lunes es ideal para planificar, el martes para comenzar la implementación. Las tareas viejas se cierran fácilmente, las nuevas ideas vienen naturalmente.

⚡ <b>Miércoles</b>: Mitad de semana — punto de equilibrio. {name}, hoy es importante mantener la calma y no tomar decisiones apresuradas. Para los signos {sign}, el miércoles puede traer noticias o encuentros inesperados. ¡Mantente abierto a las oportunidades!

💫 <b>Jueves-Viernes</b>: ¡Los días más armoniosos de la semana! {name}, tu elemento {element} el jueves-viernes trabaja a plena potencia. Es tiempo para negociaciones importantes, reuniones, decisiones. El viernes es especialmente favorable para completar proyectos y obtener resultados.

🌙 <b>Fin de semana</b>: El sábado requiere precaución — evita decisiones impulsivas y gastos grandes. {name}, mejor pasar este día en un ambiente tranquilo. El domingo es perfecto para planificar la próxima semana y restaurar energías.

🎯 Puntos clave

• Mejores días para asuntos importantes: jueves-viernes
• Día de precaución: sábado
• Tu fuerza, {name}: capacidad de sentir el momento correcto (don del signo {sign_translated})
• Lo que te apoya: confianza en el elemento {element} — es tu aliado esta semana

✨ Consejo del astrólogo

{name}, recuerda: como <i>{sign}</i>, posees intuición especial. ¡Confía en tus sentimientos! El elemento {element} está de tu lado ahora — usa su energía sabiamente. No intentes hacer todo — mejor hacer menos, pero con calidad.

¡Esta semana está creada para que reveles tu potencial. Actúa! 🌟""",

        f"""📅 SEMANA {span}
{badges}

✨ Pronóstico personal para {name}
{signemoji} Tu signo: {sign_translated} | {elememoji} Tu elemento: {element_translated}

🔮 Lo que las estrellas dicen sobre tu semana

{name}, ¡te enfrentas a una semana de oportunidades y descubrimientos! Los planetas se alinearon para que tu signo {sign_translated} reciba apoyo especial. El elemento {element}, al que perteneces, ahora está activado, dándote fuerza adicional.

El inicio de la semana será dinámico. {name}, sentirás que quieres actuar, cambiar, mejorar. ¡Este es el impulso correcto — síguelo! Para los signos {sign}, tales períodos son especialmente productivos.

A mitad de semana el ritmo disminuye un poco, pero esto no es declive, es transición a otra ola. Tiempo para diálogos, intercambio de ideas, trabajo colaborativo.

El fin de semana trae resultados y claridad. {name}, ¡verás los frutos de tus esfuerzos!

🗓 Día a día

🌅 <b>Lunes</b>: ¡La semana se abre poderosamente! {name}, tu energía está en el pico. El elemento {element} te apoya en los comienzos. El signo {sign_translated} los lunes es especialmente efectivo en la planificación — úsalo para establecer metas de la semana.

🔥 <b>Martes</b>: ¡Día de acciones y resultados! {name}, lo que planeaste el lunes comienza a realizarse. Los asuntos viejos se cierran rápidamente, los nuevos comienzan fácilmente. Para el elemento {element} el martes es uno de los días más fuertes.

⚖️ <b>Miércoles</b>: Punto de equilibrio. {name}, hoy es importante escuchar no solo la mente sino también la intuición. ¡Los signos {sign} son especialmente sensibles a las señales del entorno — confía en tus sentimientos!

💎 <b>Jueves</b>: ¡Día dorado de la semana! {name}, el jueves es ideal para todo lo importante: negociaciones, reuniones, presentaciones, decisiones. Tu elemento {element} este día da máximo apoyo.

🎉 <b>Viernes</b>: ¡Tiempo de cosechar! {name}, el viernes es favorable para completar y hacer balance. El signo {sign_translated} al final de semana es especialmente fuerte en finalizar proyectos.

🧘 <b>Sábado-Domingo</b>: Fin de semana para recuperación. {name}, el sábado puede ser algo caótico — mejor pasarlo tranquilamente. Domingo — día para ti, tus seres queridos y planificar el futuro.

🎯 Tus cartas ganadoras esta semana

{name}, tienes varias cartas fuertes:
1. Signo {sign} — te da habilidades especiales e intuición
2. Elemento {element} — tu fuente de energía e inspiración
3. Apoyo planetario — especialmente jueves-viernes
4. Sabiduría interna — ¡confía en tus sentimientos!

✨ Consejo final

{name}, recuerda: eres {sign}, y tienes cualidades únicas que te ayudarán a pasar esta semana exitosamente. Apóyate en el elemento {element}, escucha la intuición, actúa en armonía con los ritmos de la semana.

Las estrellas están de tu lado. ¡Actúa con confianza! 🌟"""
    ]
    
    # 2 варианта на португальском
    WEEKVARIANTSPT = [
        f"""📅 SEMANA {span}
{badges}

💫 {name}, sua previsão pessoal!
{signemoji} Signo: {sign_translated} | {elememoji} Elemento: {element_translated}

🌟 Energia geral da semana

{name}, esta semana traz oportunidades interessantes para você! Seu elemento {element} está especialmente ativo agora, criando um pano de fundo favorável para novos começos. Como <i>{sign}</i>, você sente essas mudanças em nível intuitivo.

A primeira metade da semana será intensa — muita informação, contatos, ideias. {name}, é importante não se dispersar, mas escolher 2-3 direções principais e se concentrar nelas. Seu signo {sign_translated} sabe como focar — use isso!

A segunda metade da semana fica mais calma e harmoniosa. É tempo para completar o que foi começado e fazer um balanço intermediário.

📆 Previsão dia a dia

🌱 <b>Segunda-Terça</b>: A semana começa com energia! {name}, você sentirá um impulso de força e desejo de agir. O elemento {element} te dá impulso extra. Segunda é ideal para planejamento, terça para começar a implementação. Tarefas antigas se fecham facilmente, novas ideias vêm naturalmente.

⚡ <b>Quarta</b>: Meio da semana — ponto de equilíbrio. {name}, hoje é importante manter a calma e não tomar decisões apressadas. Para os signos {sign}, quarta pode trazer notícias ou encontros inesperados. Esteja aberto a oportunidades!

💫 <b>Quinta-Sexta</b>: Os dias mais harmoniosos da semana! {name}, seu elemento {element} na quinta-sexta trabalha em plena potência. É tempo para negociações importantes, reuniões, decisões. Sexta é especialmente favorável para completar projetos e obter resultados.

🌙 <b>Fim de semana</b>: Sábado requer cautela — evite decisões impulsivas e gastos grandes. {name}, melhor passar este dia em ambiente tranquilo. Domingo é perfeito para planejar a próxima semana e restaurar energias.

🎯 Pontos-chave

• Melhores dias para assuntos importantes: quinta-sexta
• Dia de cautela: sábado
• Sua força, {name}: capacidade de sentir o momento certo (dom do signo {sign_translated})
• O que te apoia: confiança no elemento {element} — é seu aliado esta semana

✨ Conselho do astrólogo

{name}, lembre-se: como <i>{sign}</i>, você possui intuição especial. Confie em seus sentimentos! O elemento {element} está do seu lado agora — use sua energia sabiamente. Não tente fazer tudo — melhor fazer menos, mas com qualidade.

Esta semana foi criada para você revelar seu potencial. Aja! 🌟""",

        f"""📅 SEMANA {span}
{badges}

✨ Previsão pessoal para {name}
{signemoji} Seu signo: {sign_translated} | {elememoji} Seu elemento: {element_translated}

🔮 O que as estrelas dizem sobre sua semana

{name}, você está enfrentando uma semana de oportunidades e descobertas! Os planetas se alinharam para que seu signo {sign_translated} receba apoio especial. O elemento {element}, ao qual você pertence, está agora ativado, dando-lhe força adicional.

O início da semana será dinâmico. {name}, você sentirá vontade de agir, mudar, melhorar. Este é o impulso certo — siga-o! Para os signos {sign}, tais períodos são especialmente produtivos.

No meio da semana o ritmo diminui um pouco, mas isso não é declínio, é transição para outra onda. Tempo para diálogos, troca de ideias, trabalho colaborativo.

O fim da semana traz resultados e clareza. {name}, você verá os frutos de seus esforços!

🗓 Dia a dia

🌅 <b>Segunda</b>: A semana se abre poderosamente! {name}, sua energia está no pico. O elemento {element} te apoia nos começos. O signo {sign_translated} nas segundas é especialmente eficaz no planejamento — use isso para estabelecer metas da semana.

🔥 <b>Terça</b>: Dia de ações e resultados! {name}, o que você planejou na segunda começa a se realizar. Assuntos antigos se fecham rapidamente, novos começam facilmente. Para o elemento {element} terça é um dos dias mais fortes.

⚖️ <b>Quarta</b>: Ponto de equilíbrio. {name}, hoje é importante ouvir não apenas a mente mas também a intuição. Os signos {sign} são especialmente sensíveis aos sinais do ambiente — confie em seus sentimentos!

💎 <b>Quinta</b>: Dia dourado da semana! {name}, quinta é ideal para tudo importante: negociações, reuniões, apresentações, decisões. Seu elemento {element} neste dia dá máximo apoio.

🎉 <b>Sexta</b>: Tempo de colher! {name}, sexta é favorável para completar e fazer balanço. O signo {sign_translated} no fim de semana é especialmente forte em finalizar projetos.

🧘 <b>Sábado-Domingo</b>: Fim de semana para recuperação. {name}, sábado pode ser um pouco caótico — melhor passá-lo tranquilamente. Domingo — dia para você, seus entes queridos e planejar o futuro.

🎯 Seus trunfos esta semana

{name}, você tem várias cartas fortes:
1. Signo {sign} — te dá habilidades especiais e intuição
2. Elemento {element} — sua fonte de energia e inspiração
3. Apoio planetário — especialmente quinta-sexta
4. Sabedoria interna — confie em seus sentimentos!

✨ Conselho final

{name}, lembre-se: você é {sign}, e você tem qualidades únicas que vão te ajudar a passar esta semana com sucesso. Apoie-se no elemento {element}, ouça a intuição, aja em harmonia com os ritmos da semana.

As estrelas estão do seu lado. Aja com confiança! 🌟"""
    ]
    
    # 2 варианта на индонезийском
    WEEKVARIANTSID = [
        f"""📅 MINGGU {span}
{badges}

💫 {name}, ramalan pribadi Anda!
{signemoji} Zodiak: {sign_translated} | {elememoji} Elemen: {element_translated}

🌟 Energi umum minggu ini

{name}, minggu ini membawakan Anda peluang menarik! Elemen {element} Anda sangat aktif sekarang, menciptakan latar belakang yang menguntungkan untuk awal yang baru. Sebagai <i>{sign}</i>, Anda merasakan perubahan ini di tingkat intuitif.

Paruh pertama minggu akan intens — banyak informasi, kontak, ide. {name}, penting untuk tidak menyebar, tapi pilih 2-3 arah utama dan fokus pada mereka. Zodiak {sign} Anda tahu cara fokus — gunakan ini!

Paruh kedua minggu menjadi lebih tenang dan harmonis. Ini waktu untuk menyelesaikan yang dimulai dan membuat ringkasan sementara.

📆 Ramalan per hari

🌱 <b>Senin-Selasa</b>: Minggu dimulai dengan energi! {name}, Anda akan merasakan lonjakan kekuatan dan keinginan untuk bertindak. Elemen {element} memberi Anda dorongan ekstra. Senin ideal untuk perencanaan, Selasa untuk mulai implementasi. Tugas lama ditutup dengan mudah, ide baru datang secara alami.

⚡ <b>Rabu</b>: Pertengahan minggu — titik keseimbangan. {name}, hari ini penting untuk tetap tenang dan tidak membuat keputusan terburu-buru. Untuk zodiak {sign_translated}, Rabu mungkin membawa berita atau pertemuan tak terduga. Terbuka untuk peluang!

💫 <b>Kamis-Jumat</b>: Hari paling harmonis dalam minggu! {name}, elemen {element} Anda pada Kamis-Jumat bekerja dengan kekuatan penuh. Ini waktu untuk negosiasi penting, pertemuan, keputusan. Jumat sangat menguntungkan untuk menyelesaikan proyek dan mendapat hasil.

🌙 <b>Akhir pekan</b>: Sabtu memerlukan kehati-hatian — hindari keputusan impulsif dan pengeluaran besar. {name}, lebih baik habiskan hari ini di lingkungan yang tenang. Minggu sempurna untuk merencanakan minggu depan dan memulihkan energi.

🎯 Poin-poin kunci

• Hari terbaik untuk urusan penting: Kamis-Jumat
• Hari untuk berhati-hati: Sabtu
• Kekuatan Anda, {name}: kemampuan merasakan momen yang tepat (anugerah zodiak {sign_translated})
• Yang mendukung Anda: kepercayaan pada elemen {element} — ini sekutu Anda minggu ini

✨ Nasihat dari astrolog

{name}, ingat: sebagai {sign}, Anda memiliki intuisi khusus. Percayai perasaan Anda! Elemen {element} ada di pihak Anda sekarang — gunakan energinya dengan bijak. Jangan coba lakukan semuanya — lebih baik lakukan lebih sedikit, tapi dengan kualitas.

Minggu ini diciptakan untuk Anda mengungkapkan potensi Anda. Bertindaklah! 🌟""",

        f"""📅 MINGGU {span}
{badges}

✨ Ramalan pribadi untuk {name}
{signemoji} Zodiak Anda: {sign_translated} | {elememoji} Elemen Anda: {element_translated}

🔮 Apa yang bintang katakan tentang minggu Anda

{name}, Anda menghadapi minggu peluang dan penemuan! Planet-planet sejajar sehingga zodiak {sign_translated} Anda menerima dukungan khusus. Elemen {element}, yang Anda miliki, sekarang diaktifkan, memberi Anda kekuatan tambahan.

Awal minggu akan dinamis. {name}, Anda akan merasa ingin bertindak, mengubah, memperbaiki. Ini dorongan yang benar — ikuti! Untuk zodiak {sign_translated}, periode seperti itu sangat produktif.

Di pertengahan minggu ritme sedikit melambat, tapi ini bukan penurunan, ini transisi ke gelombang lain. Waktu untuk dialog, pertukaran ide, kerja kolaboratif.

Akhir minggu membawa hasil dan kejelasan. {name}, Anda akan melihat buah dari usaha Anda!

🗓 Hari demi hari

🌅 <b>Senin</b>: Minggu terbuka dengan kuat! {name}, energi Anda ada di puncak. Elemen {element} mendukung Anda di awal. Zodiak {sign} pada hari Senin sangat efektif dalam perencanaan — gunakan ini untuk menetapkan tujuan minggu.

🔥 <b>Selasa</b>: Hari tindakan dan hasil! {name}, apa yang Anda rencanakan pada Senin mulai terwujud. Urusan lama ditutup dengan cepat, yang baru dimulai dengan mudah. Untuk elemen {element} Selasa adalah salah satu hari terkuat.

⚖️ <b>Rabu</b>: Titik keseimbangan. {name}, hari ini penting untuk mendengarkan tidak hanya pikiran tetapi juga intuisi. Zodiak {sign} sangat sensitif terhadap sinyal lingkungan — percayai perasaan Anda!

💎 <b>Kamis</b>: Hari emas minggu! {name}, Kamis ideal untuk semua yang penting: negosiasi, pertemuan, presentasi, keputusan. Elemen {element} Anda hari ini memberi dukungan maksimal.

🎉 <b>Jumat</b>: Waktu untuk menuai! {name}, Jumat menguntungkan untuk menyelesaikan dan meringkas. Zodiak {sign} di akhir minggu sangat kuat dalam menyelesaikan proyek.

🧘 <b>Sabtu-Minggu</b>: Akhir pekan untuk pemulihan. {name}, Sabtu mungkin agak kacau — lebih baik habiskan dengan tenang. Minggu — hari untuk Anda, orang yang Anda cintai, dan merencanakan masa depan.

🎯 Kartu truf Anda minggu ini

{name}, Anda punya beberapa kartu kuat:
1. Zodiak {sign} — memberi Anda kemampuan khusus dan intuisi
2. Elemen {element} — sumber energi dan inspirasi Anda
3. Dukungan planet — terutama Kamis-Jumat
4. Kebijaksanaan batin — percayai perasaan Anda!

✨ Nasihat akhir

{name}, ingat: Anda adalah {sign}, dan Anda memiliki kualitas unik yang akan membantu Anda melewati minggu ini dengan sukses. Andalkan elemen {element}, dengarkan intuisi, bertindak selaras dengan ritme minggu.

Bintang ada di pihak Anda. Bertindaklah dengan percaya diri! 🌟"""
    ]
    
    # Словарь всех вариантов
    variants_map = {
        "ru": WEEKVARIANTSRU,
        "en": WEEKVARIANTSEN,
        "de": WEEKVARIANTSDE,
        "es": WEEKVARIANTSES,
        "pt": WEEKVARIANTSPT,
        "id": WEEKVARIANTSID,
    }
    
    variants = variants_map.get(lang, WEEKVARIANTSEN)
    idx = _get_week_variant(seed, len(variants))
    return variants[idx]

def render_week_horoscope(user: UserOnboarding, now_utc: datetime):
    """Генерирует длинный персонализированный гороскоп на неделю"""
    import logging
    logger = logging.getLogger(__name__)

    # Язык пользователя
    lang = _safe_lang(getattr(user, "language", None) or getattr(user, "language_code", None))

    logger.info(
        "🔍 renderweekhoroscope: user.language=%r, detected lang=%s",
        getattr(user, "language", None),
        lang,
    )

    # Базовые данные пользователя
    name = (getattr(user, "name", None) or "Friend").strip().title()
    sign = (getattr(user, "zodiac_sign", None) or "aquarius").lower()

    # Определяем стихию по знаку
    element_map = {
        "aries": "fire", "leo": "fire", "sagittarius": "fire",
        "taurus": "earth", "virgo": "earth", "capricorn": "earth",
        "gemini": "air", "libra": "air", "aquarius": "air",
        "cancer": "water", "scorpio": "water", "pisces": "water",
    }
    element = element_map.get(sign, "air")

    # Временной интервал недели
    tz_name = getattr(user, "timezone", None) or getattr(user, "tz", None) or "UTC"
    start_local, end_local, _ = _week_span(now_utc, tz_name)
    span = _span_text(start_local, end_local, lang)

    # Бейджи (Луна, ретроград)
    badges = _badges_text(start_local, end_local, lang)

    # Персонализационный сид
    user_id = getattr(user, "user_id", 0)
    seed = _get_week_seed(start_local, user_id)

    # Полный текст
    fulltext = _generate_full_week_overview(lang, seed, name, sign, element, span, badges)

    logger.info("🔍 renderweekhoroscope: generated %d chars", len(fulltext))
    return fulltext

# ----------------- ПАМЯТЬ СОСТОЯНИЯ -----------------
# Простое хранилище состояния для каждого пользователя
_user_state: Dict[int, Dict[str, Any]] = {}

def _mem_get(cb: CallbackQuery, key: str, default=None):
    """Получить значение из памяти состояния пользователя"""
    user_id = cb.from_user.id
    if user_id not in _user_state:
        _user_state[user_id] = {}
    return _user_state[user_id].get(key, default)

def _mem_set(cb: CallbackQuery, key: str, value):
    """Сохранить значение в память состояния пользователя"""
    user_id = cb.from_user.id
    if user_id not in _user_state:
        _user_state[user_id] = {}
    _user_state[user_id][key] = value

async def _user_lang(cb: CallbackQuery) -> str:
    """Получить язык пользователя"""
    user = getattr(cb, 'from_user', None)
    if user and hasattr(user, 'language_code'):
        return _safe_lang(user.language_code)
    return "ru"

# ----------------- ROUTER -----------------
router = Router(name="week")

@router.callback_query(F.data == "main:week")
@require_access("week")  # ← ДЕКОРАТОР: только Premium доступ
async def open_week(cb: CallbackQuery):
    # Загружаем ПОЛНЫЕ данные пользователя из БД
    from app.db import get_user
    user_data = await get_user(cb.from_user.id)
    
    # Правильно достаём язык из базы (может быть 'lang' или 'language')
    user_lang = user_data.get('lang') or user_data.get('language') or 'ru'
    logger.info(f"🔍 open_week: user_id={cb.from_user.id}, detected lang={user_lang}")
    
    # Создаём UserOnboarding объект
    user = UserOnboarding(
        user_id=cb.from_user.id,
        name=user_data.get('birth_name') or cb.from_user.first_name or 'Friend',
        language=user_lang,
        timezone=user_data.get('usertz') or user_data.get('birth_tz') or 'Europe/Moscow',
        zodiac_sign=user_data.get('zodiac_sign'),
        birth_date=user_data.get('birth_date'),
        birth_time=user_data.get('birth_time_exact'),
        birth_place=user_data.get('birth_city'),
    )
    
    # Сбрасываем состояние и показываем общий обзор
    _mem_set(cb, "mode", "overview")
    text, kb = _render_week_card(user, now_utc=datetime.utcnow(), mode="overview")
    await safe_edit_text(cb, text, reply_markup=kb, disable_web_page_preview=True)
    await cb.answer()

@router.callback_query(F.data.startswith("week:topic:"))
async def set_topic(cb: CallbackQuery):
    # Загружаем ПОЛНЫЕ данные пользователя
    from app.db import get_user
    user_data = await get_user(cb.from_user.id)
    
    # Правильно достаём язык из базы (может быть 'lang' или 'language')
    user_lang = user_data.get('lang') or user_data.get('language') or 'ru'
    
    user = UserOnboarding(
        user_id=cb.from_user.id,
        name=user_data.get('birth_name') or cb.from_user.first_name or 'Friend',
        language=user_lang,
        timezone=user_data.get('usertz') or user_data.get('birth_tz') or 'Europe/Moscow',
        zodiac_sign=user_data.get('zodiac_sign'),
        birth_date=user_data.get('birth_date'),
        birth_time=user_data.get('birth_time_exact'),
        birth_place=user_data.get('birth_city'),
    )
    
    topic = cb.data.split(":")[2]
    # При выборе темы автоматически переключаемся на режим "short" (Важное)
    current_mode = _mem_get(cb, "mode", "short")
    if current_mode == "overview":
        current_mode = "short"
    text, kb = _render_week_card(user, datetime.utcnow(),
                                 sel_topic=topic,
                                 sel_day=_mem_get(cb, "day", 1),
                                 mode=current_mode)
    _mem_set(cb, "topic", topic)
    _mem_set(cb, "mode", current_mode)  # Сохраняем обновленный режим
    await safe_edit_text(cb, text, reply_markup=kb, disable_web_page_preview=True)
    await cb.answer()

@router.callback_query(F.data.startswith("week:day:"))
async def set_day(cb: CallbackQuery):
    # Загружаем ПОЛНЫЕ данные пользователя
    from app.db import get_user
    user_data = await get_user(cb.from_user.id)
    
    # Правильно достаём язык из базы
    user_lang = user_data.get('lang') or user_data.get('language') or 'ru'
    
    user = UserOnboarding(
        user_id=cb.from_user.id,
        name=user_data.get('birth_name') or cb.from_user.first_name or 'Friend',
        language=user_lang,
        timezone=user_data.get('usertz') or user_data.get('birth_tz') or 'Europe/Moscow',
        zodiac_sign=user_data.get('zodiac_sign'),
        birth_date=user_data.get('birth_date'),
        birth_time=user_data.get('birth_time_exact'),
        birth_place=user_data.get('birth_city'),
    )
    
    day = int(cb.data.split(":")[2])
    # При выборе дня автоматически переключаемся на режим "short", если был overview
    current_mode = _mem_get(cb, "mode", "short")
    if current_mode == "overview":
        current_mode = "short"
    text, kb = _render_week_card(user, datetime.utcnow(),
                                 sel_topic=_mem_get(cb, "topic", "love"),
                                 sel_day=day,
                                 mode=current_mode)
    _mem_set(cb, "day", day)
    _mem_set(cb, "mode", current_mode)
    await safe_edit_text(cb, text, reply_markup=kb, disable_web_page_preview=True)
    await cb.answer()

@router.callback_query(F.data.startswith("week:mode:"))
async def set_mode(cb: CallbackQuery):
    # Загружаем ПОЛНЫЕ данные пользователя
    from app.db import get_user
    user_data = await get_user(cb.from_user.id)
    
    # Правильно достаём язык из базы
    user_lang = user_data.get('lang') or user_data.get('language') or 'ru'
    
    user = UserOnboarding(
        user_id=cb.from_user.id,
        name=user_data.get('birth_name') or cb.from_user.first_name or 'Friend',
        language=user_lang,
        timezone=user_data.get('usertz') or user_data.get('birth_tz') or 'Europe/Moscow',
        zodiac_sign=user_data.get('zodiac_sign'),
        birth_date=user_data.get('birth_date'),
        birth_time=user_data.get('birth_time_exact'),
        birth_place=user_data.get('birth_city'),
    )
    
    mode = cb.data.split(":")[2]
    # При переключении режима выбираем тему, если её нет
    current_topic = _mem_get(cb, "topic", "love")
    text, kb = _render_week_card(user, datetime.utcnow(),
                                 sel_topic=current_topic,
                                 sel_day=_mem_get(cb, "day", 1),
                                 mode=mode)
    _mem_set(cb, "mode", mode)
    _mem_set(cb, "topic", current_topic)  # Сохраняем тему
    await safe_edit_text(cb, text, reply_markup=kb, disable_web_page_preview=True)
    await cb.answer()

@router.callback_query(F.data == "week:badge:full")
async def badge_full(cb: CallbackQuery):
    # показать пояснение по Луне прямо в карточке
    # Загружаем ПОЛНЫЕ данные пользователя
    from app.db import get_user
    user_data = await get_user(cb.from_user.id)
    
    # Правильно достаём язык из базы
    user_lang = user_data.get('lang') or user_data.get('language') or 'ru'
    
    user = UserOnboarding(
        user_id=cb.from_user.id,
        name=user_data.get('birth_name') or cb.from_user.first_name or 'Friend',
        language=user_lang,
        timezone=user_data.get('usertz') or user_data.get('birth_tz') or 'Europe/Moscow',
        zodiac_sign=user_data.get('zodiac_sign'),
        birth_date=user_data.get('birth_date'),
        birth_time=user_data.get('birth_time_exact'),
        birth_place=user_data.get('birth_city'),
    )
    
    lang = _safe_lang(await get_user_lang(cb))
    L = UI[lang]
    text, kb = _render_week_card(
        user, datetime.utcnow(),
        sel_topic=_mem_get(cb, "topic", "love"),
        sel_day=_mem_get(cb, "day", 1),
        mode=_mem_get(cb, "mode", "short"),
    )
    text = text + "\n" + "ℹ️ " + L["BADGEINFOFULL"]
    await safe_edit_text(cb, text, reply_markup=kb, disable_web_page_preview=True)
    await cb.answer()
@router.callback_query(F.data == "week:badge:jup")
async def badge_jup(cb: CallbackQuery):
    # показать пояснение по ретрограду прямо в карточке
    # Загружаем ПОЛНЫЕ данные пользователя
    from app.db import get_user
    user_data = await get_user(cb.from_user.id)
    
    # Правильно достаём язык из базы
    user_lang = user_data.get('lang') or user_data.get('language') or 'ru'
    
    user = UserOnboarding(
        user_id=cb.from_user.id,
        name=user_data.get('birth_name') or cb.from_user.first_name or 'Friend',
        language=user_lang,
        timezone=user_data.get('usertz') or user_data.get('birth_tz') or 'Europe/Moscow',
        zodiac_sign=user_data.get('zodiac_sign'),
        birth_date=user_data.get('birth_date'),
        birth_time=user_data.get('birth_time_exact'),
        birth_place=user_data.get('birth_city'),
    )
    
    lang = _safe_lang(await get_user_lang(cb))
    L = UI[lang]
    text, kb = _render_week_card(
        user, datetime.utcnow(),
        sel_topic=_mem_get(cb, "topic", "love"),
        sel_day=_mem_get(cb, "day", 1),
        mode=_mem_get(cb, "mode", "short"),
    )
    text = text + "\n" + "ℹ️ " + L["BADGEINFOJUP"]
    await safe_edit_text(cb, text, reply_markup=kb, disable_web_page_preview=True)
    await cb.answer()

@router.callback_query(F.data.startswith("week:section:"))
async def show_section(cb: CallbackQuery):
    """Показывает детальный раздел: любовь, карьера, энергия, деньги"""
    # Загружаем ПОЛНЫЕ данные пользователя
    from app.db import get_user
    user_data = await get_user(cb.from_user.id)
    
    # Правильно достаём язык из базы (может быть 'lang' или 'language')
    user_lang = user_data.get('lang') or user_data.get('language') or 'ru'
    
    logger.info(f"🔍 showsection: user_data keys: {list(user_data.keys())}, lang={user_lang}")
    
    user = UserOnboarding(
        user_id=cb.from_user.id,
        name=user_data.get('birth_name') or cb.from_user.first_name or 'Friend',
        language=user_lang,
        timezone=user_data.get('usertz') or user_data.get('birth_tz') or 'Europe/Moscow',
        zodiac_sign=user_data.get('zodiac_sign'),
        birth_date=user_data.get('birth_date'),
        birth_time=user_data.get('birth_time_exact'),
        birth_place=user_data.get('birth_city'),
    )
    
    section = cb.data.split(":")[2]  # love, career, energy, money
    lang = _safe_lang(user_lang)
    
    logger.info(f"🔍 show_section: final lang={lang}, section={section}")
    
    # Генерируем текст раздела
    text = _render_section(section, user, lang)
    
    # Создаём ту же клавиатуру, что и в overview
    sections_text = {
        "ru": {
            "overview": "🔮 Обзор недели",
            "astrofacts": "⭐ Астрофакты",
            "love": "❤️ Любовь",
            "career": "💼 Карьера", 
            "health": "🌿 Здоровье",
            "money": "💰 Деньги",
            "energy": "⚡ Энергия",
            "advice": "✨ Советы",
            "back": "🔙 Назад"
        },
        "en": {
            "overview": "🔮 Week overview",
            "astrofacts": "⭐ Astrofacts",
            "love": "❤️ Love",
            "career": "💼 Career",
            "health": "🌿 Health", 
            "money": "💰 Money",
            "energy": "⚡ Energy",
            "advice": "✨ Advice",
            "back": "🔙 Back"
        },
        "de": {
            "overview": "🔮 Wochenübersicht",
            "astrofacts": "⭐ Astrofakten",
            "love": "❤️ Liebe",
            "career": "💼 Karriere",
            "health": "🌿 Gesundheit",
            "money": "💰 Geld",
            "energy": "⚡ Energie",
            "advice": "✨ Ratschläge",
            "back": "🔙 Zurück"
        },
        "es": {
            "overview": "🔮 Resumen semanal",
            "astrofacts": "⭐ Astrohechos",
            "love": "❤️ Amor",
            "career": "💼 Carrera",
            "health": "🌿 Salud",
            "money": "💰 Dinero",
            "energy": "⚡ Energía",
            "advice": "✨ Consejos",
            "back": "🔙 Volver"
        },
        "pt": {
            "overview": "🔮 Visão semanal",
            "astrofacts": "⭐ Astrofatos",
            "love": "❤️ Amor",
            "career": "💼 Carreira",
            "health": "🌿 Saúde",
            "money": "💰 Dinheiro",
            "energy": "⚡ Energia",
            "advice": "✨ Conselhos",
            "back": "🔙 Voltar"
        },
        "id": {
            "overview": "🔮 Ringkasan mingguan",
            "astrofacts": "⭐ Astrofakta",
            "love": "❤️ Cinta",
            "career": "💼 Karier",
            "health": "🌿 Kesehatan",
            "money": "💰 Uang",
            "energy": "⚡ Energi",
            "advice": "✨ Saran",
            "back": "🔙 Kembali"
        },
    }
    
    buttons = sections_text.get(lang, sections_text["en"])
    
    # Структура кнопок: первая на всю ширину
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=buttons["overview"], callback_data="main:week")],
        [
            InlineKeyboardButton(text=buttons["astrofacts"], callback_data="week:section:astrofacts"),
            InlineKeyboardButton(text=buttons["love"], callback_data="week:section:love")
        ],
        [
            InlineKeyboardButton(text=buttons["career"], callback_data="week:section:career"),
            InlineKeyboardButton(text=buttons["health"], callback_data="week:section:health")
        ],
        [
            InlineKeyboardButton(text=buttons["money"], callback_data="week:section:money"),
            InlineKeyboardButton(text=buttons["energy"], callback_data="week:section:energy")
        ],
        [InlineKeyboardButton(text=buttons["advice"], callback_data="week:section:advice")],
        [InlineKeyboardButton(text=buttons["back"], callback_data="main:menu")]
    ])
    
    await safe_edit_text(cb, text, reply_markup=kb, disable_web_page_preview=True)
    await cb.answer()

# --- aliases for Week button callbacks (auto-added) ---
try:
    router.callbackquery(F.data == "main:week")(open_week)
    router.callbackquery(F.data == "week")(open_week)
    router.callbackquery(F.data == "menu:week")(open_week)
    router.callbackquery(F.data == "open_week")(open_week)
except Exception:
    pass
# --- end aliases ---

# --- safe edit (auto-added) ---
async def safe_edit_text(cb, text, reply_markup=None, **kwargs):
    try:
        await cb.message.edit_text(text, reply_markup=reply_markup, **kwargs)
        return True
    except TelegramBadRequest as e:
        if "message is not modified" in str(e).lower():
            try: await cb.answer()
            except Exception: pass
            return False
        raise
# --- end safe edit ---
# ----------------- ГЛАВНОЕ МЕНЮ -----------------
@router.callback_query(F.data == "main:menu")
async def showmainmenu(cb: CallbackQuery):
    """Возврат в главное меню с гороскопом дня"""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    # Кнопки в 2 колонки
    keyboard = [
        [
            InlineKeyboardButton(text="📅 Сегодня", callback_data="main:today"),
            InlineKeyboardButton(text="🗓 Неделя", callback_data="main:week")
        ],
        [
            InlineKeyboardButton(text="📆 Месяц", callback_data="main:month"),
            InlineKeyboardButton(text="💑 Совместимость", callback_data="main:compat")
        ],
        [
            InlineKeyboardButton(text="⚙️ Настройки", callback_data="main:settings"),
            InlineKeyboardButton(text="👑 Premium", callback_data="main:premium")
        ],
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    # Показываем гороскоп дня
    try:
        from datetime import datetime, timezone
        from app.features.horoscopetoday import render_today_horoscope, build_user
        u = await build_user(cb.from_user.id, cb.from_user.first_name)
        text = render_today_horoscope(user=u, now_utc=datetime.now(timezone.utc))
    except Exception:
        # Если не получилось загрузить гороскоп, показываем просто меню
        text = "🔮 *Главное меню*\n\nВыберите раздел:"
    
    try:
        await cb.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    except Exception:
        await cb.message.answer(text, reply_markup=kb, parse_mode="Markdown")
    await cb.answer()

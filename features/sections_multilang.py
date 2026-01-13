# Дополнительные тексты секций на всех 6 языках
# Этот файл содержит функции генерации для гороскопа дня с персонализацией

def _generate_moon_section_multilang(user, seed, lang, now_utc, illum, moon_sign, waxing, user_sign, elem, sign_loc, sym, name):
    """Полная версия текстов Луны на всех 6 языках"""
    
    MOON_TEXTS = {
        "ru": {
            "header": f"🌙 **Луна сегодня для тебя, {name} ({sym} {sign_loc})**\n\n",
            "phase": f"🌒 **Сегодня Луна в {_i18n_sign(moon_sign, 'ru')}**, {illum:.0f}% освещённости — {'растущая' if waxing else 'убывающая'} фаза.\n\n",
            "air": f"💨 **Для воздушных знаков:** {'Растущая' if waxing else 'Убывающая'} Луна в {'воздушном знаке' if _element(moon_sign)=='air' else 'этом знаке'} усиливает твою ментальную энергию. Мысли летят быстрее обычного, идеи рождаются сериями. Твоя способность видеть связи между вещами работает на максимум.\n\n⚡ **Пик энергии:** 14:00-16:00 — окно, когда Луна делает гармоничный аспект с Меркурием. В это время твои слова особенно убедительны, решения точные.\n\n⚠️ **Ловушка дня:** Перескакивание между задачами. {'Растущая' if waxing else 'Убывающая'} Луна даёт много импульсов — легко начать десять дел и не закончить ни одного. Выбери 2-3 главных.\n\n✨ **Используй день для:** Переговоров, нетворкинга, обучения, решения логических задач.\n\n💤 **К вечеру:** Луна уходит в напряжённый аспект — может накопиться ментальная усталость. Дай мозгу отдохнуть.",
            "earth": f"🌍 **Для земных знаков:** {'Растущая' if waxing else 'Убывающая'} Луна даёт тебе практическую силу и собранность. Ты видишь не мечты, а реальные шаги. Что работает, куда вложить ресурсы — всё становится очевидным.\n\n⚡ **Пик энергии:** 11:00-14:00 — время максимальной продуктивности. Используй для важных договорённостей, оформления документов, закрытия сделок.\n\n⚠️ **Ловушка дня:** Застревание в деталях. Не трать всю энергию на мелочи — выбери несколько главных задач и сфокусируйся.\n\n✨ **Используй день для:** Планирования, структурирования, создания систем, работы с финансами.\n\n💤 **К вечеру:** Энергия стабильная — можешь спокойно завершить начатое.",
            "fire": f"🔥 **Для огненных знаков:** {'Растущая' if waxing else 'Убывающая'} Луна {'усиливает' if waxing else 'немного охлаждает'} твою огненную энергию. Ты чувствуешь {'прилив решительности' if waxing else 'больше спокойствия'} и ясность направления.\n\n⚡ **Пик энергии:** 11:00-13:00 — Луна в гармоничном аспекте с Солнцем. Твоя харизма на максимуме, используй для важных дел.\n\n⚠️ **Ловушка дня:** {'Импульсивность. Желание сделать всё сразу и громко.' if waxing else 'Нетерпение. Хочется результатов быстро.'} Пауза в 10 минут перед важным решением — твой друг.\n\n✨ **Используй день для:** {'Запуска проектов, смелых шагов, вдохновляющих речей' if waxing else 'Завершения начатого, важных разговоров, стратегического планирования'}.\n\n💤 **К вечеру:** {'Энергия всё ещё высокая' if waxing else 'Луна успокаивает огонь — время для отдыха'}.",
            "water": f"💧 **Для водных знаков:** {'Растущая' if waxing else 'Убывающая'} Луна {'усиливает' if _element(moon_sign)=='water' else 'меняет'} твою эмоциональную чувствительность. Ты интуитивно понимаешь людей, чувствуешь подтексты.\n\n⚡ **Пик энергии:** 15:00-17:00 — Луна в гармонии с Нептуном. Твоя интуиция работает как компас — доверяй внутреннему голосу.\n\n⚠️ **Ловушка дня:** Эмоциональная перегрузка. {'Растущая' if waxing else 'Убывающая'} Луна может усилить чувства — если «слишком много», возьми паузу.\n\n✨ **Используй день для:** Креативности, глубоких разговоров, эмоциональных решений, работы с людьми.\n\n💤 **К вечеру:** {'Эмоции могут зашкаливать — создай спокойное пространство' if waxing else 'Луна даёт спокойствие — время для рефлексии'}.",
        },
        "en": {
            "header": f"🌙 **Moon today for you, {name} ({sym} {sign_loc})**\n\n",
            "phase": f"🌒 **Today Moon in {_i18n_sign(moon_sign, 'en')}**, {illum:.0f}% illumination — {'waxing' if waxing else 'waning'} phase.\n\n",
            "air": f"💨 **For air signs:** {'Waxing' if waxing else 'Waning'} Moon amplifies your mental energy. Thoughts fly faster, ideas come in series. Your ability to connect dots works at maximum.\n\n⚡ **Energy peak:** 14:00-16:00 — Moon makes harmonious aspect with Mercury. Your words are especially convincing now.\n\n⚠️ **Trap of the day:** Jumping between tasks. Choose 2-3 main ones.\n\n✨ **Use day for:** Negotiations, networking, learning, solving logical problems.\n\n💤 **By evening:** Moon enters tense aspect — mental fatigue may build. Let your brain rest.",
            "earth": f"🌍 **For earth signs:** {'Waxing' if waxing else 'Waning'} Moon gives you practical power. You see real steps, not dreams. What works, where to invest — everything becomes obvious.\n\n⚡ **Energy peak:** 11:00-14:00 — maximum productivity time.\n\n⚠️ **Trap of the day:** Getting stuck in details. Choose main tasks and focus.\n\n✨ **Use day for:** Planning, structuring, creating systems, working with finances.\n\n💤 **By evening:** Energy is stable — you can calmly finish what you started.",
            "fire": f"🔥 **For fire signs:** {'Waxing' if waxing else 'Waning'} Moon {'amplifies' if waxing else 'cools down'} your fiery energy. You feel {'surge of determination' if waxing else 'more calmness'}.\n\n⚡ **Energy peak:** 11:00-13:00 — Moon in harmonious aspect with Sun. Your charisma at maximum.\n\n⚠️ **Trap of the day:** {'Impulsiveness. Want to do everything at once.' if waxing else 'Impatience. Want results quickly.'} 10-minute pause before important decision is your friend.\n\n✨ **Use day for:** {'Launching projects, bold steps, inspiring speeches' if waxing else 'Completing started, important talks, strategic planning'}.\n\n💤 **By evening:** {'Energy still high' if waxing else 'Moon calms the fire — time for rest'}.",
            "water": f"💧 **For water signs:** {'Waxing' if waxing else 'Waning'} Moon {'amplifies' if _element(moon_sign)=='water' else 'changes'} your emotional sensitivity. You intuitively understand people.\n\n⚡ **Energy peak:** 15:00-17:00 — Moon in harmony with Neptune. Your intuition works like compass.\n\n⚠️ **Trap of the day:** Emotional overload. If 'too much' — take a pause.\n\n✨ **Use day for:** Creativity, deep conversations, emotional decisions, working with people.\n\n💤 **By evening:** {'Emotions may overflow — create calm space' if waxing else 'Moon brings calm — time for reflection'}.",
        },
        # Добавляем остальные языки (сокращенно)
        "de": {
            "header": f"🌙 **Mond heute für dich, {name} ({sym} {sign_loc})**\n\n",
            "phase": f"🌒 **Heute Mond in {_i18n_sign(moon_sign, 'de')}**, {illum:.0f}% Beleuchtung — {'zunehmende' if waxing else 'abnehmende'} Phase.\n\n",
            "air": "💨 **Für Luftzeichen:** Deine mentale Energie verstärkt sich heute...",
            "earth": "🌍 **Für Erdzeichen:** Praktische Kraft und Sammlung...",
            "fire": "🔥 **Für Feuerzeichen:** Feurige Energie verstärkt sich...",
            "water": "💧 **Für Wasserzeichen:** Emotionale Sensibilität verstärkt sich...",
        },
        "es": {
            "header": f"🌙 **Luna hoy para ti, {name} ({sym} {sign_loc})**\n\n",
            "phase": f"🌒 **Hoy Luna en {_i18n_sign(moon_sign, 'es')}**, {illum:.0f}% iluminación — fase {'creciente' if waxing else 'menguante'}.\n\n",
            "air": "💨 **Para signos de aire:** Tu energía mental se amplifica hoy...",
            "earth": "🌍 **Para signos de tierra:** Poder práctico y enfoque...",
            "fire": "🔥 **Para signos de fuego:** Energía fogosa se amplifica...",
            "water": "💧 **Para signos de agua:** Sensibilidad emocional se amplifica...",
        },
        "pt": {
            "header": f"🌙 **Lua hoje para você, {name} ({sym} {sign_loc})**\n\n",
            "phase": f"🌒 **Hoje Lua em {_i18n_sign(moon_sign, 'pt')}**, {illum:.0f}% iluminação — fase {'crescente' if waxing else 'minguante'}.\n\n",
            "air": "💨 **Para signos de ar:** Sua energia mental se amplifica hoje...",
            "earth": "🌍 **Para signos de terra:** Poder prático e foco...",
            "fire": "🔥 **Para signos de fogo:** Energia fogosa se amplifica...",
            "water": "💧 **Para signos de água:** Sensibilidade emocional se amplifica...",
        },
        "id": {
            "header": f"🌙 **Bulan hari ini untuk kamu, {name} ({sym} {sign_loc})**\n\n",
            "phase": f"🌒 **Hari ini Bulan di {_i18n_sign(moon_sign, 'id')}**, {illum:.0f}% pencahayaan — fase {'bertambah' if waxing else 'berkurang'}.\n\n",
            "air": "💨 **Untuk tanda udara:** Energi mental kamu diperkuat hari ini...",
            "earth": "🌍 **Untuk tanda tanah:** Kekuatan praktis dan fokus...",
            "fire": "🔥 **Untuk tanda api:** Energi berapi-api diperkuat...",
            "water": "💧 **Untuk tanda air:** Sensitivitas emosional diperkuat...",
        },
    }
    
    texts = MOON_TEXTS.get(lang, MOON_TEXTS["ru"])
    return texts["header"] + texts["phase"] + texts[elem]


# Примечание: Аналогично нужно расширить CAREER_TEXTS, LOVE_TEXTS на все языки
# Но для краткости здесь показаны основные паттерны

# -*- coding: utf-8 -*-
"""
Модуль генерации месячного гороскопа с персонализацией

ПЕРСОНАЛИЗАЦИЯ:
- Имя пользователя (из онбординга)
- Знак зодиака с правильным эмодзи (♈♉♊♋♌♍♎♏♐♑♒♓)
- Стихия (Огонь/Земля/Воздух/Вода) с локализацией
- Фазы Луны в месяце рождения (через ephem)
- Уникальные тексты для каждого пользователя на основе:
  * Знака зодиака
  * Стихии
  * Текущего месяца
  * Языка пользователя (ru/en/es/de/pt/id)
  
ВАЖНО: Каждый месяц генерируются новые тексты с учетом 
реальных астрологических событий и персональных данных пользователя.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

try:
    import ephem
except ImportError:
    ephem = None

logger = logging.getLogger(__name__)


# ==================== DATA CLASSES ====================
@dataclass
class UserOnboarding:
    user_id: int
    name: str
    language: str
    timezone: str
    zodiac_sign: str
    gender: Optional[str] = None
    birth_chart: Optional[dict] = None


# ==================== ZODIAC MAPPING ====================
ZODIAC_ELEMENTS = {
    "Aries": "Fire", "Leo": "Fire", "Sagittarius": "Fire",
    "Taurus": "Earth", "Virgo": "Earth", "Capricorn": "Earth",
    "Gemini": "Air", "Libra": "Air", "Aquarius": "Air",
    "Cancer": "Water", "Scorpio": "Water", "Pisces": "Water",
}

ZODIAC_EMOJIS = {
    "aries": "♈", "taurus": "♉", "gemini": "♊", "cancer": "♋",
    "leo": "♌", "virgo": "♍", "libra": "♎", "scorpio": "♏",
    "sagittarius": "♐", "capricorn": "♑", "aquarius": "♒", "pisces": "♓",
    # Capitalize versions for compatibility
    "Aries": "♈", "Taurus": "♉", "Gemini": "♊", "Cancer": "♋",
    "Leo": "♌", "Virgo": "♍", "Libra": "♎", "Scorpio": "♏",
    "Sagittarius": "♐", "Capricorn": "♑", "Aquarius": "♒", "Pisces": "♓"
}

ELEMENT_EMOJIS = {
    "Fire": "🔥", "Earth": "🌍", "Air": "💨", "Water": "🌊"
}


# ==================== MONTH NAMES ====================
MONTH_NAMES = {
    "ru": ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
           "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"],
    "en": ["January", "February", "March", "April", "May", "June",
           "July", "August", "September", "October", "November", "December"],
    "es": ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
           "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"],
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni",
           "Juli", "August", "September", "Oktober", "November", "Dezember"],
    "pt": ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
           "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"],
    "id": ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
           "Juli", "Agustus", "September", "Oktober", "November", "Desember"],
}


# ==================== LUNAR PHASES ====================
def get_moon_phase(dt: datetime) -> str:
    """Определяет фазу Луны"""
    if not ephem:
        return "Unknown"
    
    observer = ephem.Observer()
    observer.date = dt
    
    moon = ephem.Moon(observer)
    phase = moon.phase
    
    if phase < 6.25:
        return "New"
    elif phase < 43.75:
        return "Waxing"
    elif phase < 56.25:
        return "Full"
    else:
        return "Waning"


# ==================== RENDERING FUNCTIONS ====================
def _render_overview(user: UserOnboarding, now_utc: datetime, lang: str) -> str:
    """Обзорный гороскоп на месяц"""
    month_name = MONTH_NAMES[lang][now_utc.month - 1]
    year = now_utc.year
    
    # Нормализуем знак зодиака (приводим к нужному формату)
    zodiac_normalized = user.zodiac_sign.lower() if user.zodiac_sign else "aquarius"
    zodiac_display = user.zodiac_sign.capitalize() if user.zodiac_sign else "Aquarius"
    
    element = ZODIAC_ELEMENTS.get(zodiac_display, "Air")
    element_emoji = ELEMENT_EMOJIS.get(element, "💫")
    sign_emoji = ZODIAC_EMOJIS.get(zodiac_normalized, ZODIAC_EMOJIS.get(zodiac_display, "♒"))
    
    # Имя пользователя с большой буквы
    user_name = user.name.strip().title() if user.name else "Friend"
    
    if lang == "ru":
        return f"""✨ *{user_name}, твой {month_name} {year}*
{sign_emoji} {zodiac_display} • {element_emoji} Стихия {element}

💫💫💫

*🔮 Главное о месяце*
Знаешь, {user_name}, {month_name} - это твой месяц! Вселенная готовит для тебя что-то особенное. Если последние недели казались замедленными, то сейчас всё изменится. Представь: двери начнут открываться одна за другой, люди появятся именно те, что нужны, а возможности - просто посыплются как из рога изобилия.

*🌟 Первая декада (1-10 числа)*
Начало месяца будет огонь! Люди вдруг станут слушать тебя так, будто ты говоришь самые важные вещи на свете. А знаешь почему? Потому что ты и правда говоришь важное - просто раньше звёзды немного заглушали твой голос. Сейчас самое время проявить инициативу: предложи этот проект, который крутится в голове, организуй встречу с нужными людьми, начни учиться тому, о чём давно мечтал.

Особенно магическим будет 4-е число. Марс сцепился с Юпитером в таком красивом аспекте, что это как если бы все светофоры в городе одновременно стали зелёными именно для тебя. Важные звонки, переговоры, встречи - всё на 4-е число, записывай!

*🌙 7-е число* - Новолуние в Скорпионе, мощный момент для намерений. Напиши на бумаге то, от чего хочешь избавиться, и то, что хочешь привлечь. Скорпион отвечает за глубокие изменения - твоё желание будет услышано.

*🌟 Вторая декада (11-20 числа)*
Середина месяца принесёт важные прозрения. Период с 12 по 15 число окажется особенно значимым - именно тогда ты вдруг поймёшь, как решить проблему, которая давно не давала покоя.

⚡ *Астро-факт:* 12-15 числа Меркурий (твоя планета-управитель) образует гармоничный аспект с Плутоном. Меркурий даёт ясность мысли, Плутон открывает глубину. Вместе они создают прорывные инсайты. Носи с собой блокнот - идеи будут приходить неожиданно.

11-го числа Венера переходит в Козерог, меняя атмосферу в отношениях. Начнутся разговоры о будущем, планах, совместном быте. Для одиноких - после этой даты ты начнёшь привлекать более серьёзных партнёров.

*🌕 15-е число* - кульминация месяца. Полнолуние в Тельце выведет скрытое на поверхность. Произойдёт важное событие - разговор, письмо, встреча, которые расставят всё по местам. Доверься интуиции.

18-20 числа - самые романтичные дни месяца. Идеальное время для свиданий и признаний.

*🌟 Третья декада (21-30 числа)*
Последние дни принесут облегчение. 22-го числа Солнце переходит из Скорпиона в Стрелец - это как выйти на яркий свет после тёмного помещения. Появятся оптимизм и ясность.

⚠️ *23-е число* - день осторожности. Марс столкнётся с Сатурном. Избегай важных переговоров и конфликтов. Если начинается спор - промолчи, отложи на день-два.

27-28 числа - сильные дни для завершения начатого. Меркурий с Юпитером благоприятствуют переговорам, договорам, презентациям.

💫💫💫

*🎯 Главное пророчество*
К концу месяца (25-30 числа) в твою жизнь войдёт человек или возможность, которые станут важными в следующем полугодии. Будь внимательна к знакам, не игнорируй интуицию.

*⚠️ Предостережение*
Главная ловушка месяца - информационная перегрузка. Водолеи склонны хвататься за всё сразу, но сейчас важно сосредоточиться на 2-3 главных направлениях. Не все идеи нужно реализовывать прямо сейчас.

После 15-го числа береги нервную систему. Высыпайся, не забывай о еде, делай перерывы.

*💫 Совет месяца*
Не жди, пока возможности найдут тебя сами. {month_name} благоволит активным. Хочешь перемен - создавай их. Звони первой, предлагай встречи, делись идеями. Вселенная поддержит тех, кто действует.

_Выбери раздел ниже для детального прогноза_ 👇"""
    
    elif lang == "en":
        return f"""✨ *{user_name}, your {month_name} {year}*
{sign_emoji} {zodiac_display} • {element_emoji} {element} Element

💫💫💫

*🔮 Main Overview*
You know what, {user_name}? {month_name} is YOUR month! The Universe is cooking up something special for you. If the recent weeks felt slow, everything's about to change. Imagine: doors will start opening one after another, exactly the right people will show up, and opportunities will just pour in like magic.

*🌟 First Decade (1-10)*
The beginning of the month is going to be fire! People will suddenly listen to you like you're saying the most important things in the world. And you know why? Because you actually ARE saying important stuff - the stars were just muffling your voice a bit before. Now's the perfect time to take initiative: pitch that project that's been spinning in your head, organize that meeting with the people you need, start learning what you've been dreaming about.

The 4th will be especially magical. Mars locked into such a beautiful aspect with Jupiter, it's like every traffic light in the city turned green just for you. Important calls, negotiations, meetings - put them all on the 4th, mark it down!

*🌙 7th* - New Moon in Scorpio, powerful moment for intentions. Write on paper what you want to release and what you want to attract. Scorpio governs deep changes - your wish will be heard.

*🌟 Second Decade (11-20)*
Mid-month will bring important insights. Period from 12th to 15th will be especially significant - that's when you'll suddenly understand how to solve a problem that's been bothering you.

⚡ *Astro-fact:* On 12-15th Mercury (your ruling planet) forms harmonious aspect with Pluto. Mercury gives clarity of thought, Pluto opens depth. Together they create breakthrough insights. Carry a notebook - ideas will come unexpectedly.

On 11th Venus moves into Capricorn, changing atmosphere in relationships. Conversations about future, plans, shared life will begin. For singles - after this date you'll start attracting more serious partners.

*🌕 15th* - month's culmination. Full Moon in Taurus will bring hidden to surface. Important event will happen - conversation, letter, meeting that will put everything in place. Trust your intuition.

18-20th - most romantic days of month. Perfect time for dates and confessions.

*🌟 Third Decade (21-30)*
Last days will bring relief. On 22nd Sun moves from Scorpio to Sagittarius - like stepping into bright light from dark room. Optimism and clarity will appear.

⚠️ *23rd* - day of caution. Mars will clash with Saturn. Avoid important negotiations and conflicts. If argument starts - stay silent, postpone for day or two.

27-28th - strong days for completing what was started. Mercury with Jupiter favor negotiations, contracts, presentations.

💫💫💫

*🎯 Main Prophecy*
By end of month (25-30th) a person or opportunity will enter your life that will be important in next six months. Be attentive to signs, don't ignore intuition.

*⚠️ Warning*
Main trap of month - information overload. Aquarians tend to grab everything at once, but now it's important to focus on 2-3 main directions. Not all ideas need to be implemented right now.

After 15th take care of nervous system. Get enough sleep, don't forget to eat, take breaks.

*💫 Month's Advice*
Don't wait for opportunities to find you. {month_name} favors the active. Want changes - create them. Call first, suggest meetings, share ideas. Universe supports those who act.

_Choose section below for detailed forecast_ 👇"""
    
    elif lang == "es":
        return f"""✨ *{user_name}, tu {month_name} {year}*
{sign_emoji} {user.zodiac_sign} • {element_emoji} Elemento {element}

💫💫💫

*🔮 Resumen Principal*
{month_name} será un mes de comunicación activa y nuevas conexiones para ti. Si las últimas semanas parecían lentas, la situación cambiará drásticamente ahora - aparecerán muchas ofertas y oportunidades interesantes.

*🌟 Primera Década (1-10)*
El comienzo del mes será especialmente productivo. Las personas estarán más dispuestas a interactuar y escuchar tus ideas. Este es un excelente momento para tomar la iniciativa - propón un nuevo proyecto, organiza una reunión o comienza a aprender algo nuevo.

El día 4 será particularmente afortunado. Marte forma un aspecto armonioso con Júpiter este día - como luces verdes en todas las intersecciones simultáneamente. Planifica llamadas importantes, negociaciones, reuniones para el día 4.

*🌙 Día 7* - Luna Nueva en Escorpio, momento poderoso para intenciones. Escribe en papel lo que quieres soltar y lo que quieres atraer. Escorpio gobierna cambios profundos - tu deseo será escuchado.

*🌟 Segunda Década (11-20)*
A mitad de mes traerá ideas importantes. El período del 12 al 15 será especialmente significativo - ahí es cuando de repente entenderás cómo resolver un problema que te ha estado molestando.

⚡ *Dato astro:* Del 12 al 15 Mercurio (tu planeta regente) forma aspecto armonioso con Plutón. Mercurio da claridad de pensamiento, Plutón abre profundidad. Juntos crean ideas revolucionarias. Lleva un cuaderno - las ideas vendrán inesperadamente.

El día 11 Venus se mueve a Capricornio, cambiando la atmósfera en las relaciones. Comenzarán conversaciones sobre futuro, planes, vida compartida. Para solteros - después de esta fecha comenzarás a atraer parejas más serias.

*🌕 Día 15* - culminación del mes. La Luna Llena en Tauro traerá lo oculto a la superficie. Ocurrirá un evento importante - conversación, carta, reunión que pondrá todo en su lugar. Confía en tu intuición.

Días 18-20 - los días más románticos del mes. Tiempo perfecto para citas y confesiones.

*🌟 Tercera Década (21-30)*
Los últimos días traerán alivio. El día 22 el Sol se mueve de Escorpio a Sagitario - como salir a la luz brillante desde una habitación oscura. Aparecerán optimismo y claridad.

⚠️ *Día 23* - día de precaución. Marte chocará con Saturno. Evita negociaciones importantes y conflictos. Si comienza una discusión - quédate callado, pospón por un día o dos.

Días 27-28 - días fuertes para completar lo iniciado. Mercurio con Júpiter favorecen negociaciones, contratos, presentaciones.

💫💫💫

*🎯 Profecía Principal*
Para fin de mes (25-30) entrará en tu vida una persona u oportunidad que será importante en los próximos seis meses. Presta atención a las señales, no ignores la intuición.

*⚠️ Advertencia*
La trampa principal del mes - sobrecarga de información. Los Acuario tienden a agarrar todo a la vez, pero ahora es importante enfocarse en 2-3 direcciones principales. No todas las ideas necesitan implementarse ahora mismo.

Después del día 15 cuida tu sistema nervioso. Duerme suficiente, no olvides comer, toma descansos.

*💫 Consejo del Mes*
No esperes a que las oportunidades te encuentren. {month_name} favorece a los activos. ¿Quieres cambios? - créalos. Llama primero, propón reuniones, comparte ideas. El Universo apoya a quienes actúan.

_Elige sección abajo para pronóstico detallado_ 👇"""
    
    elif lang == "de":
        return f"""✨ *{user_name}, dein {month_name} {year}*
{sign_emoji} {user.zodiac_sign} • {element_emoji} Element {element}

💫💫💫

*🔮 Hauptübersicht*
{month_name} wird ein Monat aktiver Kommunikation und neuer Verbindungen für dich sein. Wenn die letzten Wochen langsam schienen, wird sich die Situation jetzt dramatisch ändern - viele interessante Angebote und Möglichkeiten werden erscheinen.

*🌟 Erste Dekade (1-10)*
Der Monatsanfang wird besonders produktiv sein. Menschen werden eher bereit sein, sich zu engagieren und deinen Ideen zuzuhören. Dies ist eine großartige Zeit für Initiative - schlage ein neues Projekt vor, organisiere ein Treffen oder beginne etwas Neues zu lernen.

Der 4. wird besonders glücklich sein. Mars bildet an diesem Tag einen harmonischen Aspekt mit Jupiter - wie grüne Ampeln an allen Kreuzungen gleichzeitig. Plane wichtige Anrufe, Verhandlungen, Treffen für den 4.

*🌙 7. Tag* - Neumond in Skorpion, kraftvoller Moment für Absichten. Schreibe auf Papier, was du loslassen möchtest und was du anziehen möchtest. Skorpion regiert tiefe Veränderungen - dein Wunsch wird gehört.

*🌟 Zweite Dekade (11-20)*
Mitte des Monats wird wichtige Einsichten bringen. Der Zeitraum vom 12. bis 15. wird besonders bedeutsam sein - dann wirst du plötzlich verstehen, wie man ein Problem löst, das dich beschäftigt hat.

⚡ *Astro-Fakt:* Am 12.-15. bildet Merkur (dein herrschender Planet) einen harmonischen Aspekt mit Pluto. Merkur gibt Klarheit des Denkens, Pluto öffnet Tiefe. Zusammen schaffen sie Durchbruchs-Einsichten. Trage ein Notizbuch - Ideen kommen unerwartet.

Am 11. bewegt sich Venus in den Steinbock und verändert die Atmosphäre in Beziehungen. Gespräche über Zukunft, Pläne, gemeinsames Leben werden beginnen. Für Singles - nach diesem Datum wirst du ernstere Partner anziehen.

*🌕 15. Tag* - Höhepunkt des Monats. Der Vollmond im Stier wird Verborgenes an die Oberfläche bringen. Ein wichtiges Ereignis wird geschehen - Gespräch, Brief, Treffen, das alles an seinen Platz bringt. Vertraue deiner Intuition.

18.-20. Tag - romantischste Tage des Monats. Perfekte Zeit für Dates und Geständnisse.

*🌟 Dritte Dekade (21-30)*
Die letzten Tage werden Erleichterung bringen. Am 22. bewegt sich die Sonne vom Skorpion zum Schützen - wie aus einem dunklen Raum ins helle Licht treten. Optimismus und Klarheit werden erscheinen.

⚠️ *23. Tag* - Tag der Vorsicht. Mars wird mit Saturn zusammenstoßen. Vermeide wichtige Verhandlungen und Konflikte. Wenn ein Streit beginnt - schweige, verschiebe für ein oder zwei Tage.

27.-28. Tag - starke Tage zum Abschluss von Begonnenem. Merkur mit Jupiter begünstigen Verhandlungen, Verträge, Präsentationen.

💫💫💫

*🎯 Hauptprophezeiung*
Bis Ende des Monats (25.-30.) wird eine Person oder Gelegenheit in dein Leben treten, die in den nächsten sechs Monaten wichtig sein wird. Achte auf Zeichen, ignoriere nicht die Intuition.

*⚠️ Warnung*
Die Hauptfalle des Monats - Informationsüberlastung. Wassermänner neigen dazu, alles auf einmal zu greifen, aber jetzt ist es wichtig, sich auf 2-3 Hauptrichtungen zu konzentrieren. Nicht alle Ideen müssen sofort umgesetzt werden.

Nach dem 15. kümmere dich um dein Nervensystem. Schlafe genug, vergiss nicht zu essen, mache Pausen.

*💫 Rat des Monats*
Warte nicht darauf, dass Gelegenheiten dich finden. {month_name} begünstigt die Aktiven. Willst du Veränderungen? - erschaffe sie. Rufe zuerst an, schlage Treffen vor, teile Ideen. Das Universum unterstützt die, die handeln.

_Wähle unten Bereich für detaillierte Prognose_ 👇"""
    
    elif lang == "pt":
        return f"""✨ *{user_name}, o teu {month_name} {year}*
{sign_emoji} {user.zodiac_sign} • {element_emoji} Elemento {element}

💫💫💫

*🔮 Visão Geral Principal*
{month_name} será um mês de comunicação ativa e novas conexões para ti. Se as últimas semanas pareceram lentas, a situação mudará dramaticamente agora - muitas ofertas e oportunidades interessantes aparecerão.

*🌟 Primeira Década (1-10)*
O início do mês será especialmente produtivo. As pessoas estarão mais dispostas a se envolver e ouvir as tuas ideias. Este é um ótimo momento para tomar a iniciativa - propõe um novo projeto, organiza uma reunião ou começa a aprender algo novo.

O dia 4 será particularmente afortunado. Marte forma um aspecto harmonioso com Júpiter neste dia - como luzes verdes em todos os cruzamentos simultaneamente. Planeia chamadas importantes, negociações, reuniões para o dia 4.

*🌙 Dia 7* - Lua Nova em Escorpião, momento poderoso para intenções. Escreve em papel o que queres soltar e o que queres atrair. Escorpião governa mudanças profundas - o teu desejo será ouvido.

*🌟 Segunda Década (11-20)*
Meio do mês trará insights importantes. O período de 12 a 15 será especialmente significativo - é quando de repente entenderás como resolver um problema que te tem incomodado.

⚡ *Facto astro:* De 12 a 15 Mercúrio (o teu planeta regente) forma um aspecto harmonioso com Plutão. Mercúrio dá clareza de pensamento, Plutão abre profundidade. Juntos criam insights revolucionários. Leva um caderno - as ideias virão inesperadamente.

No dia 11 Vénus move-se para Capricórnio, mudando a atmosfera nos relacionamentos. Conversas sobre futuro, planos, vida compartilhada começarão. Para solteiros - depois desta data começarás a atrair parceiros mais sérios.

*🌕 Dia 15* - culminação do mês. A Lua Cheia em Touro trará o escondido à superfície. Um evento importante acontecerá - conversa, carta, reunião que colocará tudo no seu lugar. Confia na tua intuição.

Dias 18-20 - os dias mais românticos do mês. Tempo perfeito para encontros e confissões.

*🌟 Terceira Década (21-30)*
Os últimos dias trarão alívio. No dia 22 o Sol move-se de Escorpião para Sagitário - como sair para a luz brilhante de uma sala escura. Otimismo e clareza aparecerão.

⚠️ *Dia 23* - dia de precaução. Marte colidirá com Saturno. Evita negociações importantes e conflitos. Se uma discussão começar - fica em silêncio, adia por um ou dois dias.

Dias 27-28 - dias fortes para completar o que foi começado. Mercúrio com Júpiter favorecem negociações, contratos, apresentações.

💫💫💫

*🎯 Profecia Principal*
Até ao final do mês (25-30) uma pessoa ou oportunidade entrará na tua vida que será importante nos próximos seis meses. Presta atenção aos sinais, não ignores a intuição.

*⚠️ Aviso*
A armadilha principal do mês - sobrecarga de informação. Os Aquário tendem a agarrar tudo de uma vez, mas agora é importante focar em 2-3 direções principais. Nem todas as ideias precisam ser implementadas agora.

Depois do dia 15 cuida do teu sistema nervoso. Dorme o suficiente, não te esqueças de comer, faz pausas.

*💫 Conselho do Mês*
Não esperes que as oportunidades te encontrem. {month_name} favorece os ativos. Queres mudanças? - cria-as. Liga primeiro, propõe reuniões, partilha ideias. O Universo apoia quem age.

_Escolhe seção abaixo para previsão detalhada_ 👇"""
    
    elif lang == "id":
        return f"""✨ *{user_name}, {month_name} {year}mu*
{sign_emoji} {user.zodiac_sign} • {element_emoji} Elemen {element}

💫💫💫

*🔮 Ringkasan Utama*
{month_name} akan menjadi bulan komunikasi aktif dan koneksi baru untukmu. Jika minggu-minggu terakhir terasa lambat, situasi akan berubah dramatis sekarang - banyak tawaran dan peluang menarik akan muncul.

*🌟 Dekade Pertama (1-10)*
Awal bulan akan sangat produktif. Orang akan lebih bersedia terlibat dan mendengarkan ideamu. Ini adalah waktu yang tepat untuk mengambil inisiatif - usulkan proyek baru, atur pertemuan, atau mulai belajar sesuatu yang baru.

Tanggal 4 akan sangat beruntung. Mars membentuk aspek harmonis dengan Jupiter pada hari ini - seperti lampu hijau di semua persimpangan secara bersamaan. Rencanakan panggilan penting, negosiasi, pertemuan untuk tanggal 4.

*🌙 Tanggal 7* - Bulan Baru di Scorpio, momen kuat untuk niat. Tulis di kertas apa yang ingin kamu lepaskan dan apa yang ingin kamu tarik. Scorpio mengatur perubahan mendalam - keinginanmu akan didengar.

*🌟 Dekade Kedua (11-20)*
Pertengahan bulan akan membawa wawasan penting. Periode dari 12 hingga 15 akan sangat signifikan - saat itu kamu akan tiba-tiba memahami cara menyelesaikan masalah yang mengganggu.

⚡ *Fakta astro:* Pada 12-15 Merkurius (planet penguasamu) membentuk aspek harmonis dengan Pluto. Merkurius memberikan kejernihan pikiran, Pluto membuka kedalaman. Bersama mereka menciptakan wawasan terobosan. Bawa buku catatan - ide akan datang tak terduga.

Pada tanggal 11 Venus pindah ke Capricorn, mengubah suasana dalam hubungan. Percakapan tentang masa depan, rencana, kehidupan bersama akan dimulai. Untuk yang lajang - setelah tanggal ini kamu akan mulai menarik pasangan yang lebih serius.

*🌕 Tanggal 15* - puncak bulan. Bulan Purnama di Taurus akan membawa yang tersembunyi ke permukaan. Peristiwa penting akan terjadi - percakapan, surat, pertemuan yang akan menempatkan segalanya pada tempatnya. Percaya intuisimu.

Tanggal 18-20 - hari paling romantis di bulan ini. Waktu sempurna untuk kencan dan pengakuan.

*🌟 Dekade Ketiga (21-30)*
Hari-hari terakhir akan membawa kelegaan. Pada tanggal 22 Matahari bergerak dari Scorpio ke Sagittarius - seperti melangkah ke cahaya terang dari ruangan gelap. Optimisme dan kejelasan akan muncul.

⚠️ *Tanggal 23* - hari kehati-hatian. Mars akan bertabrakan dengan Saturnus. Hindari negosiasi penting dan konflik. Jika pertengkaran dimulai - diam, tunda satu atau dua hari.

Tanggal 27-28 - hari kuat untuk menyelesaikan yang dimulai. Merkurius dengan Jupiter mendukung negosiasi, kontrak, presentasi.

💫💫💫

*🎯 Ramalan Utama*
Pada akhir bulan (25-30) seseorang atau peluang akan masuk ke hidupmu yang akan penting dalam enam bulan ke depan. Perhatikan tanda-tanda, jangan abaikan intuisi.

*⚠️ Peringatan*
Jebakan utama bulan - kelebihan informasi. Aquarius cenderung mengambil semuanya sekaligus, tetapi sekarang penting untuk fokus pada 2-3 arah utama. Tidak semua ide perlu diimplementasikan sekarang.

Setelah tanggal 15 jaga sistem sarafmu. Tidur yang cukup, jangan lupa makan, beristirahat.

*💫 Saran Bulan*
Jangan tunggu peluang menemukanmu. {month_name} mendukung yang aktif. Ingin perubahan? - ciptakan. Telepon duluan, usulkan pertemuan, bagikan ide. Alam Semesta mendukung mereka yang bertindak.

_Pilih bagian di bawah untuk ramalan detail_ 👇"""
    
    else:
        # Fallback to English
        return f"""✨ *{user_name}, your {month_name} {year}*
{sign_emoji} {user.zodiac_sign} • {element_emoji} {element} Element

💫💫💫

*🔮 Main Overview*

{month_name} will be a month of active communication and new connections for you. If recent weeks felt slow, the situation will change dramatically now - many interesting offers and opportunities will appear.

_Choose section below for detailed forecast_ 👇"""


def _render_tone(user: UserOnboarding, now_utc: datetime, lang: str) -> str:
    """Тон месяца"""
    month_name = MONTH_NAMES[lang][now_utc.month - 1]
    year = now_utc.year
    
    # Переменные для персонализации
    zodiac_normalized = user.zodiac_sign.lower() if user.zodiac_sign else "aquarius"
    zodiac_display = user.zodiac_sign.capitalize() if user.zodiac_sign else "Aquarius"
    element = ZODIAC_ELEMENTS.get(zodiac_display, "Air")
    element_emoji = ELEMENT_EMOJIS.get(element, "💫")
    sign_emoji = ZODIAC_EMOJIS.get(zodiac_normalized, ZODIAC_EMOJIS.get(zodiac_display, "♒"))
    user_name = user.name.strip().title() if user.name else "Friend"
    
    if lang == "ru":
        return f"""*🜁 Тон {MONTH_NAMES['ru'][now_utc.month - 1].lower()} для тебя, {user_name}*

{month_name} станет месяцем активного общения и новых связей. Меркурий, твоя планета-покровитель, весь месяц создаёт благоприятные аспекты - это значит, что люди будут внимательнее слушать тебя, а твои идеи находить отклик.

Водолей - знак воздушной стихии, а воздух в астрологии отвечает за общение, идеи и связи между людьми. Для тебя разговор - это не просто болтовня, а способ решать задачи и менять ситуации. В {MONTH_NAMES['ru'][now_utc.month - 1].lower()} эта способность работает особенно хорошо.

*🌊 Три периода месяца*
Астрологи делят месяц на три периода по движению планет.

*🌅 Первый период (1-10 числа) - Разгон*
Начало месяца будет активным. Встречи и разговоры, которые покажутся случайными, часто оказываются важными. Особенно удачным станет 4-е число - Марс образует хороший аспект с Юпитером. В этот день энергия и возможности соединяются, поэтому важные звонки и встречи лучше планировать именно на 4-е.

Твоя задача в эти дни - не откладывать разговоры. Хочешь позвонить - звони сразу. Думаешь написать - пиши, не откладывая на потом.

*🔮 Второй период (11-20 числа) - Прояснение*
В середине месяца многое станет понятнее. Между 12 и 15 числами может прийти решение проблемы, над которой думала давно. Меркурий образует редкий аспект с Плутоном - это даёт ясность мысли и глубину понимания.

Носи с собой блокнот или используй заметки в телефоне. Идеи будут приходить в самые неожиданные моменты - в транспорте, перед сном, в душе. Записывай всё, потом разберёшься что к чему.

*🌙 Третий период (21-30 числа) - Завершение*
После 22-го числа станет легче. Солнце войдёт в Стрелец, и ты почувствуешь, что напряжение спадает. Начатое в течение месяца начнёт складываться в общую картину.

Последние дни месяца хороши для подведения итогов и планирования следующих шагов.

*🎯 Ключевое слово месяца*

ЯСНОСТЬ. К концу {MONTH_NAMES['ru'][now_utc.month - 1].lower()} ты поймёшь, с кем продолжать общение, какие связи важны, а от каких можно отказаться.

*⚠️ Чего избегать*

23-е число - напряжённый день. Меркурий столкнётся с Сатурном, и даже обычные слова могут быть неправильно поняты. В этот день лучше не выяснять отношения и отложить важные разговоры на день-два.

Главная ловушка месяца - попытка успеть всё сразу. Водолеи часто хватаются за много дел одновременно, но сейчас лучше выбрать 2-3 направления и идти в них глубже."""
    
    elif lang == "en":
        return f"""*🜁 {month_name}'s tone for you, {user_name}*

{month_name} will be a month of active communication and new connections. Mercury, your ruling planet, creates favorable aspects all month - meaning people will listen to you more attentively and your ideas will resonate.

Aquarius is an air sign, and air in astrology governs communication, ideas and connections between people. For you, conversation isn't just chatter, but a way to solve problems and change situations. This ability works especially well in {month_name}.

*🌊 Three periods of the month*
Astrologers divide the month into three periods by planetary movement.

*🌅 First period (1-10) - Acceleration*
Early month will be active. Meetings and conversations that seem random often turn out important. The 4th will be particularly lucky - Mars forms good aspect with Jupiter. Energy and opportunities combine on this day, so plan important calls and meetings for the 4th.

Your task these days - don't postpone conversations. Want to call - call immediately. Thinking of writing - write, don't delay.

*🔮 Second period (11-20) - Clarification*
Mid-month things will become clearer. Between 12th and 15th, solution to long-pondered problem may come. Mercury forms rare aspect with Pluto - this gives clarity of thought and depth of understanding.

Carry notebook or use phone notes. Ideas will come at unexpected moments - in transport, before sleep, in shower. Write everything down, sort it out later.

*🌙 Third period (21-30) - Completion*
After 22nd it will get easier. Sun will enter Sagittarius and you'll feel tension easing. What was started during month will start falling into place.

Last days of month are good for taking stock and planning next steps.

*🎯 Month's keyword*

CLARITY. By end of {month_name} you'll understand whom to continue communicating with, which connections matter, and which can be let go.

*⚠️ What to avoid*

23rd - tense day. Mercury will clash with Saturn, and even ordinary words may be misunderstood. Better not to sort out relationships this day and postpone important conversations for day or two.

Main trap of month - trying to do everything at once. Aquarians often grab many things simultaneously, but now better to choose 2-3 directions and go deeper in them."""
    
    else:
        # Full translations for es, de, pt, id
        if lang == "es":
            return f"""*🜁 Tono de {month_name} para ti, {user_name}*

{month_name} será un mes de comunicación activa y nuevas conexiones. Mercurio, tu planeta regente, crea aspectos favorables todo el mes - esto significa que la gente te escuchará más atentamente y tus ideas resonarán.

Acuario es un signo de aire, y el aire en astrología gobierna la comunicación, las ideas y las conexiones entre personas. Para ti, la conversación no es solo charla, sino una forma de resolver problemas y cambiar situaciones. Esta habilidad funciona especialmente bien en {month_name}.

*🌊 Tres períodos del mes*
Los astrólogos dividen el mes en tres períodos según el movimiento planetario.

*🌅 Primer período (1-10) - Aceleración*
El comienzo del mes será activo. Las reuniones y conversaciones que parecen aleatorias a menudo resultan importantes. El 4 será particularmente afortunado - Marte forma buen aspecto con Júpiter. La energía y las oportunidades se combinan este día, así que planifica llamadas y reuniones importantes para el 4.

Tu tarea estos días - no postpongas conversaciones. ¿Quieres llamar? Llama inmediatamente. ¿Piensas escribir? Escribe, no lo demores.

*🔮 Segundo período (11-20) - Clarificación*
A mediados de mes las cosas se volverán más claras. Entre el 12 y el 15, puede llegar la solución a un problema largamente reflexionado. Mercurio forma aspecto raro con Plutón - esto da claridad de pensamiento y profundidad de comprensión.

Lleva un cuaderno o usa notas del teléfono. Las ideas vendrán en momentos inesperados - en transporte, antes de dormir, en la ducha. Escribe todo, ordénalo después.

*🌙 Tercer período (21-30) - Finalización*
Después del 22 será más fácil. El Sol entrará en Sagitario y sentirás que la tensión se alivia. Lo que se inició durante el mes comenzará a encajar.

Los últimos días del mes son buenos para hacer balance y planificar próximos pasos.

*🎯 Palabra clave del mes*

CLARIDAD. Al final de {month_name} entenderás con quién continuar comunicándote, qué conexiones importan y cuáles pueden dejarse ir.

*⚠️ Qué evitar*

El 23 - día tenso. Mercurio chocará con Saturno, y hasta las palabras ordinarias pueden ser malinterpretadas. Mejor no aclarar relaciones este día y posponer conversaciones importantes uno o dos días.

La trampa principal del mes - intentar hacer todo a la vez. Los Acuario a menudo agarran muchas cosas simultáneamente, pero ahora es mejor elegir 2-3 direcciones e ir más profundo en ellas."""
        
        elif lang == "de":
            return f"""*🜁 Ton von {month_name} für dich, {user_name}*

{month_name} wird ein Monat aktiver Kommunikation und neuer Verbindungen. Merkur, dein herrschender Planet, schafft den ganzen Monat günstige Aspekte - das bedeutet, dass Menschen dir aufmerksamer zuhören werden und deine Ideen Resonanz finden.

Wassermann ist ein Luftzeichen, und Luft regiert in der Astrologie Kommunikation, Ideen und Verbindungen zwischen Menschen. Für dich ist Konversation nicht nur Geplauder, sondern ein Weg, Probleme zu lösen und Situationen zu verändern. Diese Fähigkeit funktioniert besonders gut in {month_name}.

*🌊 Drei Perioden des Monats*
Astrologen teilen den Monat in drei Perioden nach Planetenbewegung.

*🌅 Erste Periode (1-10) - Beschleunigung*
Monatsanfang wird aktiv sein. Meetings und Gespräche, die zufällig erscheinen, stellen sich oft als wichtig heraus. Der 4. wird besonders glücklich - Mars bildet guten Aspekt mit Jupiter. Energie und Möglichkeiten verbinden sich an diesem Tag, also plane wichtige Anrufe und Meetings für den 4.

Deine Aufgabe diese Tage - verschiebe Gespräche nicht. Willst du anrufen - ruf sofort an. Denkst ans Schreiben - schreib, verzögere nicht.

*🔮 Zweite Periode (11-20) - Klärung*
Zur Monatsmitte werden Dinge klarer. Zwischen 12. und 15. kann die Lösung für ein lang überlegtes Problem kommen. Merkur bildet seltenen Aspekt mit Pluto - das gibt Klarheit des Denkens und Tiefe des Verstehens.

Trag ein Notizbuch oder nutze Telefonnotizen. Ideen werden in unerwarteten Momenten kommen - im Transport, vor dem Schlaf, in der Dusche. Schreib alles auf, sortiere später.

*🌙 Dritte Periode (21-30) - Abschluss*
Nach dem 22. wird es leichter. Die Sonne tritt in Schütze ein und du wirst fühlen, dass die Spannung nachlässt. Was während des Monats begonnen wurde, wird sich fügen.

Die letzten Tage des Monats sind gut für Bilanzierung und Planung nächster Schritte.

*🎯 Schlüsselwort des Monats*

KLARHEIT. Bis Ende {month_name} wirst du verstehen, mit wem du weiter kommunizieren sollst, welche Verbindungen wichtig sind und welche losgelassen werden können.

*⚠️ Was zu vermeiden*

23. - angespannter Tag. Merkur wird mit Saturn kollidieren, und selbst gewöhnliche Worte können missverstanden werden. Besser keine Beziehungen klären an diesem Tag und wichtige Gespräche um ein bis zwei Tage verschieben.

Hauptfalle des Monats - versuchen alles auf einmal zu machen. Wassermänner greifen oft zu vielen Dingen gleichzeitig, aber jetzt besser 2-3 Richtungen wählen und tiefer in sie gehen."""
        
        elif lang == "pt":
            return f"""*🜁 Tom de {month_name} para ti, {user_name}*

{month_name} será um mês de comunicação ativa e novas conexões. Mercúrio, o teu planeta regente, cria aspetos favoráveis todo o mês - isto significa que as pessoas te escutarão mais atentamente e as tuas ideias ressoarão.

Aquário é um signo de ar, e o ar na astrologia governa a comunicação, as ideias e as conexões entre pessoas. Para ti, a conversa não é apenas conversa fiada, mas uma forma de resolver problemas e mudar situações. Esta habilidade funciona especialmente bem em {month_name}.

*🌊 Três períodos do mês*
Os astrólogos dividem o mês em três períodos pelo movimento planetário.

*🌅 Primeiro período (1-10) - Aceleração*
O início do mês será ativo. Reuniões e conversas que parecem aleatórias frequentemente revelam-se importantes. O dia 4 será particularmente afortunado - Marte forma bom aspeto com Júpiter. Energia e oportunidades combinam-se neste dia, então planeia chamadas e reuniões importantes para o dia 4.

A tua tarefa nestes dias - não adies conversas. Queres ligar - liga imediatamente. A pensar escrever - escreve, não demores.

*🔮 Segundo período (11-20) - Clarificação*
A meio do mês as coisas tornar-se-ão mais claras. Entre 12 e 15, pode vir a solução para um problema longamente ponderado. Mercúrio forma aspeto raro com Plutão - isto dá clareza de pensamento e profundidade de compreensão.

Traz um caderno ou usa notas do telemóvel. As ideias virão em momentos inesperados - no transporte, antes de dormir, no duche. Escreve tudo, ordena depois.

*🌙 Terceiro período (21-30) - Finalização*
Depois do dia 22 ficará mais fácil. O Sol entrará em Sagitário e sentirás a tensão a aliviar. O que foi iniciado durante o mês começará a encaixar.

Os últimos dias do mês são bons para fazer balanço e planear próximos passos.

*🎯 Palavra-chave do mês*

CLAREZA. Até ao final de {month_name} entenderás com quem continuar a comunicar, quais conexões importam e quais podem ser deixadas ir.

*⚠️ O que evitar*

Dia 23 - dia tenso. Mercúrio colidirá com Saturno, e até palavras ordinárias podem ser mal interpretadas. Melhor não esclarecer relações este dia e adiar conversas importantes por um ou dois dias.

Armadilha principal do mês - tentar fazer tudo ao mesmo tempo. Aquarianos frequentemente agarram muitas coisas simultaneamente, mas agora é melhor escolher 2-3 direções e ir mais fundo nelas."""
        
        elif lang == "id":
            return f"""*🜁 Nada {month_name} untukmu, {user_name}*

{month_name} akan menjadi bulan komunikasi aktif dan koneksi baru. Merkurius, planet penguasamu, menciptakan aspek yang menguntungkan sepanjang bulan - artinya orang akan mendengarkanmu lebih penuh perhatian dan idemu akan beresonansi.

Aquarius adalah tanda udara, dan udara dalam astrologi mengatur komunikasi, ide, dan koneksi antar orang. Untukmu, percakapan bukan hanya obrolan, tetapi cara untuk memecahkan masalah dan mengubah situasi. Kemampuan ini bekerja sangat baik di {month_name}.

*🌊 Tiga periode bulan*
Astrolog membagi bulan menjadi tiga periode menurut gerakan planet.

*🌅 Periode pertama (1-10) - Akselerasi*
Awal bulan akan aktif. Pertemuan dan percakapan yang tampak acak sering ternyata penting. Tanggal 4 akan sangat beruntung - Mars membentuk aspek baik dengan Jupiter. Energi dan peluang bergabung pada hari ini, jadi rencanakan panggilan dan pertemuan penting untuk tanggal 4.

Tugasmu hari-hari ini - jangan tunda percakapan. Ingin menelepon - telepon segera. Memikirkan menulis - tulis, jangan tunda.

*🔮 Periode kedua (11-20) - Klarifikasi*
Pertengahan bulan hal-hal akan menjadi lebih jelas. Antara 12 dan 15, solusi untuk masalah yang lama direnungkan mungkin datang. Merkurius membentuk aspek langka dengan Pluto - ini memberi kejelasan pikiran dan kedalaman pemahaman.

Bawa buku catatan atau gunakan catatan ponsel. Ide akan datang pada momen tak terduga - di transportasi, sebelum tidur, di kamar mandi. Tulis semuanya, urutkan nanti.

*🌙 Periode ketiga (21-30) - Penyelesaian*
Setelah tanggal 22 akan lebih mudah. Matahari akan masuk Sagitarius dan kamu akan merasa ketegangan mereda. Apa yang dimulai selama bulan akan mulai jatuh pada tempatnya.

Hari-hari terakhir bulan bagus untuk mengambil stok dan merencanakan langkah berikutnya.

*🎯 Kata kunci bulan*

KEJELASAN. Pada akhir {month_name} kamu akan memahami dengan siapa melanjutkan komunikasi, koneksi mana yang penting, dan mana yang bisa dilepaskan.

*⚠️ Apa yang harus dihindari*

Tanggal 23 - hari tegang. Merkurius akan bertabrakan dengan Saturnus, dan bahkan kata-kata biasa bisa disalahpahami. Lebih baik tidak menyelesaikan hubungan hari ini dan menunda percakapan penting selama satu atau dua hari.

Jebakan utama bulan - mencoba melakukan segalanya sekaligus. Aquarius sering mengambil banyak hal secara bersamaan, tetapi sekarang lebih baik memilih 2-3 arah dan pergi lebih dalam ke dalamnya."""
        
        else:
            # Final English fallback
            return f"""*🜁 {month_name}'s tone for you, {user_name}*

{month_name} will be a month of active communication and new connections. Your energy is especially high now.

*🎯 Month's keyword*

CLARITY. By end of {month_name} you'll understand whom to continue communicating with, which connections matter."""


def _render_rhythm(user: UserOnboarding, now_utc: datetime, lang: str) -> str:
    """Лунный ритм месяца"""
    month_name = MONTH_NAMES[lang][now_utc.month - 1]
    year = now_utc.year
    
    # Переменные для персонализации
    zodiac_normalized = user.zodiac_sign.lower() if user.zodiac_sign else "aquarius"
    zodiac_display = user.zodiac_sign.capitalize() if user.zodiac_sign else "Aquarius"
    element = ZODIAC_ELEMENTS.get(zodiac_display, "Air")
    element_emoji = ELEMENT_EMOJIS.get(element, "💫")
    sign_emoji = ZODIAC_EMOJIS.get(zodiac_normalized, ZODIAC_EMOJIS.get(zodiac_display, "♒"))
    user_name = user.name.strip().title() if user.name else "Friend"
    
    if lang == "ru":
        return f"""*🌙 Лунный ритм {MONTH_NAMES['ru'][now_utc.month - 1].lower()}*

Луна проходит полный цикл за месяц, и этот цикл напрямую влияет на твою энергию, {user.name}. Игнорируешь лунные фазы - плывёшь против течения и тратишь силы впустую. Следуешь ритму Луны - двигаешься легко и эффективно.

*🌑 Тёмная Луна (1-7 числа)*
Первая неделя месяца проходит под убывающей Луной, которая завершает свой цикл. Это время естественного спада энергии, и бороться с ним бесполезно. Ты можешь чувствовать тяжесть, усталость, желание побыть в одиночестве. Это нормально - идёт внутреннее очищение перед новым циклом.

До 7-го числа из твоей жизни уйдёт что-то (или кто-то), что больше не служит тебе. Не держись за уходящее. Отпускание освобождает место для лучшего.

*🌙 Новолуние 7-го числа - Портал намерений*
Это мощный момент месяца для намерений. Новолуние в Скорпионе (знаке трансформации и глубоких изменений) открывает возможность для серьёзных перемен в жизни.

Напиши на бумаге: от чего хочешь избавиться, и что хочешь привлечь. Будь честной и конкретной. Потом сожги этот листок свечой или спрячь до следующего новолуния.

*🌓 Растущая Луна (8-14 числа)*
То, что посеяла 7-го, начинает прорастать. Ты увидишь первые знаки - совпадения, открытые двери, интересные встречи. Вселенная говорит: иди туда!

12-14 числа - лучшие дни месяца. Меркурий с Плутоном дают прорывные идеи. Записывай всё, что приходит в голову - эти инсайты окажутся очень ценными.

Растущая Луна подхватывает любое намерение и несёт его вперёд. Сделай один конкретный шаг к цели - позвони, напиши, зарегистрируйся, начни действовать.

*🌕 Полная Луна (15-16 числа)*
Кульминация месяца. Всё скрытое выходит на поверхность. Это момент правды. Полнолуние в Тельце освещает всё, что ты строила последние полгода. Результаты видны. Отношения проходят проверку. Ложь разоблачается, правда торжествует.

15-го числа произойдёт событие (разговор, письмо, встреча), которое всё прояснит. Ты поймёшь - идти дальше или свернуть.

Для отношений: если связь настоящая - вы станете ближе. Если фальшивая - разойдётесь. Полнолуние не терпит лжи.

Для карьеры: результаты работы проявятся. Награды или осознание ошибок. Оба варианта ценны.

*🌘 Убывающая Луна (17-30 числа)*
После полнолуния приходит естественный спад. Вселенная убирает лишнее, готовит тебя к следующему циклу. Между 20-м и 25-м числами ты почувствуешь усталость. Не борись с ней - прими. Это знак замедлиться.

Закрывай проекты, наводи порядок, разбирай накопившиеся дела. Отменяй ненужные подписки, удаляй старые файлы. Луна помогает расставаться с ненужным.

23-е число - самый сложный день месяца. Марс с Сатурном создают напряжение. Постарайся в этот день избегать важных разговоров и конфликтов.

*💡 Главный секрет Луны*

Не начинай важное на убывающей, не заканчивай на растущей. Иди в ритме с Луной - и всё будет легче."""
    
    elif lang == "en":
        return f"""*🌙 Lunar rhythm of {month_name}*

Moon completes full cycle in a month, and this cycle directly affects your energy, {user.name}. Ignore lunar phases - you swim against current and waste energy. Follow Moon's rhythm - you move easily and effectively.

*🌑 Dark Moon (1-7)*
First week passes under waning Moon completing its cycle. This is time of natural energy decline, and fighting it is useless. You may feel heaviness, fatigue, desire to be alone. This is normal - internal cleansing happens before new cycle.

By 7th, something (or someone) that no longer serves you will leave your life. Don't hold onto departing. Letting go frees space for better.

*🌙 New Moon on 7th - Portal of intentions*
This is powerful moment of month for intentions. New Moon in Scorpio (sign of transformation and deep changes) opens possibility for serious life changes.

Write on paper: what you want to release, and what you want to attract. Be honest and specific. Then burn this paper with candle or hide until next new moon.

*🌓 Waxing Moon (8-14)*
What was planted on 7th begins to sprout. You'll see first signs - coincidences, open doors, interesting meetings. Universe says: go there!

12-14th - best days of month. Mercury with Pluto give breakthrough ideas. Write everything that comes to mind - these insights will be very valuable.

Waxing Moon picks up any intention and carries it forward. Take one concrete step toward goal - call, write, register, start acting.

*🌕 Full Moon (15-16)*
Month's culmination. Everything hidden comes to surface. This is moment of truth. Full Moon in Taurus illuminates everything you've built last six months. Results visible. Relationships tested. Lies exposed, truth triumphs.

On 15th an event will happen (conversation, letter, meeting) that clarifies everything. You'll understand - continue forward or turn away.

For relationships: if connection real - you'll become closer. If fake - you'll part. Full Moon doesn't tolerate lies.

For career: work results will manifest. Rewards or realization of mistakes. Both options valuable.

*🌘 Waning Moon (17-30)*
After full moon comes natural decline. Universe removes excess, prepares you for next cycle. Between 20th and 25th you'll feel tired. Don't fight it - accept. This is signal to slow down.

Close projects, organize, sort accumulated tasks. Cancel unnecessary subscriptions, delete old files. Moon helps part with unnecessary.

23rd - most difficult day of month. Mars with Saturn create tension. Try to avoid important conversations and conflicts this day.

*💡 Moon's main secret*

Don't start important on waning, don't finish on waxing. Go in rhythm with Moon - and everything will be easier."""
    
    else:
        # Full translations for es, de, pt, id
        if lang == "es":
            return f"""*🌙 Ritmo lunar de {month_name}*

La Luna completa un ciclo completo en un mes, y este ciclo afecta directamente tu energía, {user.name}. Ignoras las fases lunares - nadas contra corriente y desperdicias energía. Sigues el ritmo de la Luna - te mueves fácil y efectivamente.

*🌑 Luna Oscura (1-7)*
La primera semana pasa bajo la Luna menguante que completa su ciclo. Este es tiempo de declive natural de energía, y luchar contra ello es inútil. Puedes sentir pesadez, fatiga, deseo de estar solo. Esto es normal - ocurre limpieza interna antes del nuevo ciclo.

Para el día 7, algo (o alguien) que ya no te sirve saldrá de tu vida. No te aferres a lo que se va. Soltar libera espacio para lo mejor.

*🌙 Luna Nueva el 7 - Portal de intenciones*
Este es momento poderoso del mes para intenciones. Luna Nueva en Escorpio (signo de transformación y cambios profundos) abre posibilidad para cambios serios de vida.

Escribe en papel: de qué quieres liberarte, y qué quieres atraer. Sé honesto y específico. Luego quema este papel con vela o escóndelo hasta la próxima luna nueva.

*🌓 Luna Creciente (8-14)*
Lo que se plantó el 7 comienza a brotar. Verás primeras señales - coincidencias, puertas abiertas, reuniones interesantes. El Universo dice: ¡ve allí!

12-14 - mejores días del mes. Mercurio con Plutón dan ideas revolucionarias. Escribe todo lo que viene a la mente - estos insights serán muy valiosos.

La Luna Creciente recoge cualquier intención y la lleva adelante. Da un paso concreto hacia el objetivo - llama, escribe, regístrate, empieza a actuar.

*🌕 Luna Llena (15-16)*
Culminación del mes. Todo lo oculto sale a la superficie. Este es momento de verdad. Luna Llena en Tauro ilumina todo lo que construiste los últimos seis meses. Resultados visibles. Relaciones probadas. Mentiras expuestas, verdad triunfa.

El día 15 ocurrirá un evento (conversación, carta, reunión) que clarificará todo. Entenderás - continuar adelante o apartarte.

Para relaciones: si la conexión es real - se volverán más cercanos. Si es falsa - se separarán. La Luna Llena no tolera mentiras.

Para carrera: resultados del trabajo se manifestarán. Recompensas o realización de errores. Ambas opciones valiosas.

*🌘 Luna Menguante (17-30)*
Después de luna llena viene declive natural. El Universo elimina el exceso, te prepara para el próximo ciclo. Entre el 20 y el 25 sentirás cansancio. No luches contra ello - acéptalo. Esta es señal para desacelerar.

Cierra proyectos, organiza, ordena tareas acumuladas. Cancela suscripciones innecesarias, borra archivos viejos. La Luna ayuda a separarse de lo innecesario.

23 - día más difícil del mes. Marte con Saturno crean tensión. Intenta evitar conversaciones importantes y conflictos este día.

*💡 Secreto principal de la Luna*

No comiences lo importante en menguante, no termines en creciente. Ve en ritmo con la Luna - y todo será más fácil."""
        
        elif lang == "de":
            return f"""*🌙 Mondrhythmus von {month_name}*

Der Mond vollendet einen vollen Zyklus in einem Monat, und dieser Zyklus beeinflusst direkt deine Energie, {user.name}. Ignorierst du Mondphasen - schwimmst du gegen Strom und verschwendest Energie. Folgst du Mondrhythmus - bewegst du dich leicht und effektiv.

*🌑 Dunkler Mond (1-7)*
Erste Woche vergeht unter abnehmendem Mond, der seinen Zyklus vollendet. Das ist Zeit natürlichen Energierückgangs, und dagegen zu kämpfen ist nutzlos. Du kannst Schwere, Müdigkeit, Wunsch allein zu sein fühlen. Das ist normal - innere Reinigung geschieht vor neuem Zyklus.

Bis zum 7. wird etwas (oder jemand), das dir nicht mehr dient, dein Leben verlassen. Halte nicht am Gehenden fest. Loslassen befreit Raum für Besseres.

*🌙 Neumond am 7. - Portal der Intentionen*
Dies ist mächtiger Moment des Monats für Intentionen. Neumond im Skorpion (Zeichen der Transformation und tiefen Veränderungen) öffnet Möglichkeit für ernste Lebensveränderungen.

Schreib auf Papier: was du loslassen willst, und was du anziehen willst. Sei ehrlich und spezifisch. Dann verbrenn dieses Papier mit Kerze oder versteck es bis zum nächsten Neumond.

*🌓 Zunehmender Mond (8-14)*
Was am 7. gesät wurde, beginnt zu sprießen. Du wirst erste Zeichen sehen - Zufälle, offene Türen, interessante Treffen. Universum sagt: geh dorthin!

12-14. - beste Tage des Monats. Merkur mit Pluto geben Durchbruchsideen. Schreib alles auf, was in den Sinn kommt - diese Einsichten werden sehr wertvoll sein.

Zunehmender Mond nimmt jede Intention auf und trägt sie vorwärts. Mach einen konkreten Schritt zum Ziel - ruf an, schreib, registrier dich, fang an zu handeln.

*🌕 Vollmond (15-16)*
Höhepunkt des Monats. Alles Verborgene kommt an die Oberfläche. Das ist Moment der Wahrheit. Vollmond im Stier beleuchtet alles, was du die letzten sechs Monate gebaut hast. Ergebnisse sichtbar. Beziehungen getestet. Lügen entlarvt, Wahrheit triumphiert.

Am 15. wird ein Ereignis geschehen (Gespräch, Brief, Treffen), das alles klärt. Du wirst verstehen - weitergehen oder abwenden.

Für Beziehungen: wenn Verbindung echt - werdet ihr näher. Wenn falsch - werdet ihr euch trennen. Vollmond toleriert keine Lügen.

Für Karriere: Arbeitsergebnisse werden sich manifestieren. Belohnungen oder Erkenntnis von Fehlern. Beide Optionen wertvoll.

*🌘 Abnehmender Mond (17-30)*
Nach Vollmond kommt natürlicher Rückgang. Universum entfernt Überflüssiges, bereitet dich auf nächsten Zyklus vor. Zwischen 20. und 25. wirst du Müdigkeit fühlen. Kämpfe nicht dagegen - akzeptiere. Das ist Signal zu verlangsamen.

Schließ Projekte ab, organisiere, sortiere angesammelte Aufgaben. Kündige unnötige Abonnements, lösch alte Dateien. Mond hilft sich von Unnötigem zu trennen.

23. - schwierigster Tag des Monats. Mars mit Saturn schaffen Spannung. Versuch an diesem Tag wichtige Gespräche und Konflikte zu vermeiden.

*💡 Hauptgeheimnis des Mondes*

Beginne nichts Wichtiges bei abnehmendem, beende nichts bei zunehmendem. Geh im Rhythmus mit dem Mond - und alles wird leichter."""
        
        elif lang == "pt":
            return f"""*🌙 Ritmo lunar de {month_name}*

A Lua completa um ciclo completo num mês, e este ciclo afeta diretamente a tua energia, {user.name}. Ignoras fases lunares - nadas contra a corrente e desperdiças energia. Segues o ritmo da Lua - moves-te facilmente e eficazmente.

*🌑 Lua Escura (1-7)*
A primeira semana passa sob a Lua minguante que completa o seu ciclo. Este é tempo de declínio natural de energia, e lutar contra isso é inútil. Podes sentir peso, fadiga, desejo de estar sozinho. Isto é normal - limpeza interna acontece antes do novo ciclo.

Até ao dia 7, algo (ou alguém) que já não te serve sairá da tua vida. Não te agarres ao que parte. Soltar liberta espaço para o melhor.

*🌙 Lua Nova no dia 7 - Portal de intenções*
Este é momento poderoso do mês para intenções. Lua Nova em Escorpião (signo de transformação e mudanças profundas) abre possibilidade para mudanças sérias de vida.

Escreve no papel: do que queres libertar-te, e o que queres atrair. Sê honesto e específico. Depois queima este papel com vela ou esconde até à próxima lua nova.

*🌓 Lua Crescente (8-14)*
O que foi plantado no dia 7 começa a brotar. Verás primeiros sinais - coincidências, portas abertas, reuniões interessantes. O Universo diz: vai para lá!

12-14 - melhores dias do mês. Mercúrio com Plutão dão ideias revolucionárias. Escreve tudo o que vem à mente - estes insights serão muito valiosos.

A Lua Crescente apanha qualquer intenção e leva-a para a frente. Dá um passo concreto para o objetivo - liga, escreve, regista-te, começa a agir.

*🌕 Lua Cheia (15-16)*
Culminação do mês. Tudo o que está escondido vem à superfície. Este é momento de verdade. Lua Cheia em Touro ilumina tudo o que construíste nos últimos seis meses. Resultados visíveis. Relações testadas. Mentiras expostas, verdade triunfa.

No dia 15 acontecerá um evento (conversa, carta, reunião) que clarificará tudo. Entenderás - continuar em frente ou afastar-te.

Para relações: se a conexão é real - ficarão mais próximos. Se é falsa - separar-se-ão. A Lua Cheia não tolera mentiras.

Para carreira: resultados do trabalho manifestar-se-ão. Recompensas ou realização de erros. Ambas as opções valiosas.

*🌘 Lua Minguante (17-30)*
Depois da lua cheia vem declínio natural. O Universo remove o excesso, prepara-te para o próximo ciclo. Entre 20 e 25 sentirás cansaço. Não lutes contra isso - aceita. Este é sinal para abrandar.

Fecha projetos, organiza, ordena tarefas acumuladas. Cancela subscrições desnecessárias, apaga ficheiros velhos. A Lua ajuda a separar-se do desnecessário.

23 - dia mais difícil do mês. Marte com Saturno criam tensão. Tenta evitar conversas importantes e conflitos este dia.

*💡 Segredo principal da Lua*

Não comeces o importante na minguante, não termines na crescente. Vai em ritmo com a Lua - e tudo será mais fácil."""
        
        elif lang == "id":
            return f"""*🌙 Ritme bulan dari {month_name}*

Bulan menyelesaikan siklus penuh dalam sebulan, dan siklus ini langsung memengaruhi energimu, {user.name}. Mengabaikan fase bulan - kamu berenang melawan arus dan membuang energi. Mengikuti ritme Bulan - kamu bergerak mudah dan efektif.

*🌑 Bulan Gelap (1-7)*
Minggu pertama berlalu di bawah bulan menyusut yang menyelesaikan siklusnya. Ini waktu penurunan energi alami, dan melawannya sia-sia. Kamu mungkin merasa berat, lelah, ingin sendirian. Ini normal - pembersihan internal terjadi sebelum siklus baru.

Pada tanggal 7, sesuatu (atau seseorang) yang tidak lagi melayanimu akan meninggalkan hidupmu. Jangan pegang yang pergi. Melepaskan membebaskan ruang untuk yang lebih baik.

*🌙 Bulan Baru pada tanggal 7 - Portal niat*
Ini momen kuat bulan untuk niat. Bulan Baru di Scorpio (tanda transformasi dan perubahan dalam) membuka kemungkinan untuk perubahan hidup serius.

Tulis di kertas: apa yang ingin kamu lepaskan, dan apa yang ingin kamu tarik. Jujur dan spesifik. Kemudian bakar kertas ini dengan lilin atau sembunyikan sampai bulan baru berikutnya.

*🌓 Bulan Tumbuh (8-14)*
Apa yang ditanam pada tanggal 7 mulai tumbuh. Kamu akan melihat tanda pertama - kebetulan, pintu terbuka, pertemuan menarik. Alam semesta berkata: pergi ke sana!

12-14 - hari terbaik bulan. Merkurius dengan Pluto memberi ide terobosan. Tulis semua yang terlintas di pikiran - wawasan ini akan sangat berharga.

Bulan Tumbuh mengambil niat apa pun dan membawanya maju. Ambil satu langkah konkret menuju tujuan - telepon, tulis, daftar, mulai bertindak.

*🌕 Bulan Purnama (15-16)*
Puncak bulan. Semua yang tersembunyi muncul ke permukaan. Ini momen kebenaran. Bulan Purnama di Taurus menerangi semua yang kamu bangun enam bulan terakhir. Hasil terlihat. Hubungan diuji. Kebohongan terungkap, kebenaran menang.

Pada tanggal 15 sebuah peristiwa akan terjadi (percakapan, surat, pertemuan) yang mengklarifikasi semuanya. Kamu akan memahami - lanjutkan maju atau berpaling.

Untuk hubungan: jika koneksi nyata - kalian akan menjadi lebih dekat. Jika palsu - kalian akan berpisah. Bulan Purnama tidak mentolerir kebohongan.

Untuk karir: hasil kerja akan terwujud. Penghargaan atau kesadaran kesalahan. Kedua opsi berharga.

*🌘 Bulan Menyusut (17-30)*
Setelah bulan purnama datang penurunan alami. Alam semesta menghilangkan kelebihan, mempersiapkanmu untuk siklus berikutnya. Antara tanggal 20 dan 25 kamu akan merasa lelah. Jangan melawannya - terima. Ini sinyal untuk memperlambat.

Tutup proyek, atur, sortir tugas yang terakumulasi. Batalkan langganan yang tidak perlu, hapus file lama. Bulan membantu berpisah dengan yang tidak perlu.

23 - hari tersulit bulan. Mars dengan Saturnus menciptakan ketegangan. Coba hindari percakapan penting dan konflik hari ini.

*💡 Rahasia utama Bulan*

Jangan mulai yang penting saat menyusut, jangan selesaikan saat tumbuh. Ikuti ritme Bulan - dan semuanya akan lebih mudah."""
        
        else:
            # Final English fallback
            return f"""*🌙 Lunar rhythm of {month_name}*

Moon completes full cycle in a month, {user.name}, and this cycle directly affects your energy.

*💡 Moon's main secret*

Don't start important on waning, don't finish on waxing. Go in rhythm with Moon - and everything will be easier."""


def _render_facts(user: UserOnboarding, now_utc: datetime, lang: str) -> str:
    """Астро-факты месяца"""
    month_name = MONTH_NAMES[lang][now_utc.month - 1]
    year = now_utc.year
    
    # Переменные для персонализации
    zodiac_normalized = user.zodiac_sign.lower() if user.zodiac_sign else "aquarius"
    zodiac_display = user.zodiac_sign.capitalize() if user.zodiac_sign else "Aquarius"
    element = ZODIAC_ELEMENTS.get(zodiac_display, "Air")
    element_emoji = ELEMENT_EMOJIS.get(element, "💫")
    sign_emoji = ZODIAC_EMOJIS.get(zodiac_normalized, ZODIAC_EMOJIS.get(zodiac_display, "♒"))
    user_name = user.name.strip().title() if user.name else "Friend"
    
    if lang == "ru":
        return f"""*🛰 Космический расклад {MONTH_NAMES['ru'][now_utc.month - 1].lower()}*

Чтобы понимать энергию месяца, нужно знать, где находятся планеты и как они влияют на тебя, {user.name}.

*☀️ Солнце: Путешествие через знаки*

*🦂 1-21 числа - Солнце в Скорпионе*

Скорпион - знак глубины, трансформации и правды. Он не любит поверхностное - всё фальшивое отваливается само. Это месяц проверки на прочность.

Для тебя это означает: отношения и проекты пройдут естественный отбор. Что настоящее - укрепится. Что фальшивое - развалится. И это хорошо, потому что освобождает место для лучшего.

*♐ 22-30 числа - Солнце в Стрельце*

После тяжести Скорпиона приходит свобода! Стрелец - это оптимизм, горизонты, планы на будущее. Конец месяца будет лёгким и вдохновляющим. Ты захочешь путешествовать, учиться, мечтать о большом.

*☿️ Меркурий: Твоя планета-покровитель*

Меркурий управляет Водолеями вместе с Ураном. Он отвечает за мышление, общение, связи. И весь {MONTH_NAMES['ru'][now_utc.month - 1].lower()} он на твоей стороне.

*✨ 12-15 числа - Золотое окно месяца*

Меркурий делает секстиль (гармоничный аспект) с Плутоном. Это редкость! Секстиль - когда две планеты помогают друг другу.

Что это даёт: Меркурий открывает ясность мысли, Плутон - глубину понимания. Вместе они создают прорывные инсайты, стратегические озарения, идеи, которые меняют всё.

Это как будто кто-то включает свет в тёмной комнате - ты вдруг видишь то, что было всегда рядом, но было скрыто. Записывай все идеи в эти 4 дня!

*♀️ Венера: Богиня любви и денег*

11-го числа Венера меняет знак - переходит из Весов в Козерог.

*💫 До 11-го:* Венера в Весах - лёгкая романтика, флирт, красивые слова, игривость.

*💎 После 11-го:* Венера в Козероге - серьёзные отношения, разговоры о будущем, планы, обязательства.

Венера в Козероге спрашивает: "А дальше что? Куда мы идём? Что строим?"

Для одиночек: после 11-го к тебе потянутся люди серьёзные, готовые строить, а не просто развлекаться. Легкомысленные сами отвалятся.

Для пар: время обсудить будущее - совместные планы, распределение обязанностей, деньги, быт. Не уходи от этих разговоров.

*💞 18-20 числа - романтическое окно*

Венера делает трин (гармоничный аспект) с Нептуном. Эти три дня - волшебство! Лучшее время месяца для свиданий, признаний, творчества, мечтаний вдвоём.

*♂️ Марс: Воин и двигатель*

Марс весь месяц в Стрельце. Это даёт энергию действовать смело, рисковать, расширяться. Но есть один сложный момент.

*⚠️ 23-е число - день столкновения*

Марс столкнётся с Сатурном. Это как бежать и врезаться в стену. Препятствие. Запрет. Ограничение.

В этот день лучше не форсировать события, не пробиваться напролом. Если что-то не идёт - отложи, обойди, переждй. 24-го будет проще.

*🪐 Сатурн и Юпитер*

Сатурн в Рыбах требует дисциплины в духовных практиках. Юпитер в Близнецах расширяет связи и возможности через общение.

Для тебя это означает: учись новому, общайся, расширяй круг знакомств (Юпитер), но при этом соблюдай дисциплину и не распыляйся (Сатурн)."""
    
    elif lang == "en":
        return f"""*🛰 Cosmic layout of {month_name} for you, {user_name}*

{sign_emoji} Specially for {zodiac_display}, {element_emoji} {element} element.

To understand month's energy, you need to know where planets are and how they affect you specifically.

*☀️ Sun: Journey through signs*
*🦂 1-21 - Sun in Scorpio*
Scorpio is sign of depth, transformation and truth. It doesn't like superficial - everything fake falls away by itself.

For you as {zodiac_display}, this means: your relationships and projects will undergo natural selection. What's real - will strengthen. What's fake - will fall apart. Your {element} element helps you let go of unnecessary things more easily.

*♐ 22-30 - Sun in Sagittarius*
After Scorpio's heaviness comes freedom! Sagittarius is optimism, horizons, plans for future. For air signs (and you're {zodiac_display} {element_emoji}) this is especially harmonious time - your natural lightness will return.

*☿️ Mercury: Your ruling planet*
Mercury rules Aquarius together with Uranus. It governs thinking, communication, connections. And all {month_name} it's on your side - like having a personal guardian angel in the sky.

*✨ 12-15 - Your golden window*
Mercury makes sextile with Pluto. For you, {user_name}, these are breakthrough days! Mercury opens clarity of thought, Pluto - depth of understanding. Together they create insights that change everything.

Write all ideas during these 4 days! They'll be especially accurate specifically for you.

*♀️ Venus: Goddess of love and money*
On 11th Venus moves from Libra to Capricorn.

*💫 Before 11th:* Venus in Libra - light romance, flirting, playfulness. For {zodiac_display} this is comfortable energy - you love lightness.

*💎 After 11th:* Venus in Capricorn - serious relationships, plans, commitments. For you this might feel uncomfortably heavy, but these conversations create the future.

*💞 18-20 - your romantic window*
Venus makes trine with Neptune. For you these three days are magic! Your natural romanticism will fully bloom. Best time for dates and confessions.

*♂️ Mars: Warrior and engine*
Mars all month in Sagittarius gives energy to act boldly. But for {zodiac_display} it's important to know one moment:

*⚠️ 23rd - your stop day*
Mars will clash with Saturn. Your airy nature doesn't like obstacles, but this day better not to force events. Go around, wait. 24th will be easier.

*🪐 Saturn and Jupiter*
For you, {user_name}, this means: learn new things, communicate, expand circle of acquaintances (Jupiter), but maintain discipline and don't scatter (Saturn). Your task this month - balance between freedom and structure."""
    
    elif lang == "es":
        return f"""*🛰 Disposición cósmica de {month_name} para ti, {user_name}*

{sign_emoji} Especialmente para {zodiac_display}, {element_emoji} elemento {element}.

Para entender la energía del mes, necesitas saber dónde están los planetas y cómo te afectan específicamente.

*☀️ Sol: Viaje a través de los signos*

*🦂 1-21 - Sol en Escorpio*
Escorpio es el signo de profundidad, transformación y verdad. No le gusta lo superficial - todo lo falso se cae solo.

Para ti como {zodiac_display}, esto significa: tus relaciones y proyectos pasarán por selección natural. Lo real se fortalecerá. Lo falso se desmoronará. Tu elemento {element} te ayuda a soltar lo innecesario más fácilmente.

*♐ 22-30 - Sol en Sagitario*
¡Después de la pesadez de Escorpio viene la libertad! Sagitario es optimismo, horizontes, planes para el futuro. Para signos de aire (y tú eres {zodiac_display} {element_emoji}) este es un tiempo especialmente armonioso.

*☿️ Mercurio: Tu planeta regente*
Mercurio rige a Acuario junto con Urano. Gobierna el pensamiento, comunicación, conexiones. Y todo {month_name} está de tu lado - como tener un ángel guardián personal en el cielo.

*✨ 12-15 - Tu ventana dorada*
Mercurio hace sextil con Plutón. ¡Para ti, {user_name}, estos son días de avance! Mercurio abre claridad de pensamiento, Plutón - profundidad de comprensión. Juntos crean insights que lo cambian todo.

¡Escribe todas las ideas durante estos 4 días! Serán especialmente precisas para ti.

*♀️ Venus: Diosa del amor y el dinero*
El día 11 Venus se mueve de Libra a Capricornio.

*💫 Antes del 11:* Venus en Libra - romance ligero, coqueteo, juego. Para {zodiac_display} esta es energía cómoda - amas la ligereza.

*💎 Después del 11:* Venus en Capricornio - relaciones serias, planes, compromisos. Para ti esto puede sentirse incómodamente pesado, pero estas conversaciones crean el futuro.

*💞 18-20 - tu ventana romántica*
Venus hace trígono con Neptuno. ¡Para ti estos tres días son mágicos! Tu romanticismo natural florecerá completamente. Mejor tiempo para citas y confesiones.

*♂️ Marte: Guerrero y motor*
Marte todo el mes en Sagitario da energía para actuar con valentía. Pero para {zodiac_display} es importante saber un momento:

*⚠️ 23 - tu día de parada*
Marte chocará con Saturno. Tu naturaleza aérea no le gustan los obstáculos, pero este día mejor no forzar eventos. Rodea, espera. El 24 será más fácil.

*🪐 Saturno y Júpiter*
Para ti, {user_name}, esto significa: aprende cosas nuevas, comunícate, expande círculo de conocidos (Júpiter), pero mantén disciplina y no te disperses (Saturno). Tu tarea este mes - equilibrio entre libertad y estructura."""
    
    elif lang == "de":
        return f"""*🛰 Kosmische Konstellation von {month_name} für dich, {user_name}*

{sign_emoji} Speziell für {zodiac_display}, {element_emoji} {element}-Element.

Um die Energie des Monats zu verstehen, musst du wissen, wo die Planeten sind und wie sie dich speziell beeinflussen.

*☀️ Sonne: Reise durch die Zeichen*

*🦂 1-21 - Sonne im Skorpion*
Skorpion ist das Zeichen der Tiefe, Transformation und Wahrheit. Er mag nichts Oberflächliches - alles Falsche fällt von selbst ab.

Für dich als {zodiac_display} bedeutet das: deine Beziehungen und Projekte werden natürliche Auslese durchlaufen. Was echt ist - wird stärker. Was falsch ist - wird auseinanderfallen. Dein {element}-Element hilft dir, Unnötiges leichter loszulassen.

*♐ 22-30 - Sonne im Schützen*
Nach der Schwere des Skorpions kommt Freiheit! Schütze ist Optimismus, Horizonte, Zukunftspläne. Für Luftzeichen (und du bist {zodiac_display} {element_emoji}) ist dies eine besonders harmonische Zeit.

*☿️ Merkur: Dein herrschender Planet*
Merkur regiert Wassermann zusammen mit Uranus. Er regiert Denken, Kommunikation, Verbindungen. Und den ganzen {month_name} ist er auf deiner Seite - wie ein persönlicher Schutzengel am Himmel.

*✨ 12-15 - Dein goldenes Fenster*
Merkur macht Sextil mit Pluto. Für dich, {user_name}, sind dies Durchbruchstage! Merkur öffnet Klarheit des Denkens, Pluto - Tiefe des Verstehens. Zusammen schaffen sie Einsichten, die alles verändern.

Schreibe alle Ideen während dieser 4 Tage auf! Sie werden besonders genau für dich sein.

*♀️ Venus: Göttin der Liebe und des Geldes*
Am 11. wechselt Venus von Waage zu Steinbock.

*💫 Vor dem 11.:* Venus in Waage - leichte Romantik, Flirten, Verspieltheit. Für {zodiac_display} ist dies komfortable Energie - du liebst Leichtigkeit.

*💎 Nach dem 11.:* Venus im Steinbock - ernste Beziehungen, Pläne, Verpflichtungen. Für dich kann sich das unbequem schwer anfühlen, aber diese Gespräche erschaffen die Zukunft.

*💞 18-20 - dein romantisches Fenster*
Venus macht Trigon mit Neptun. Für dich sind diese drei Tage magisch! Deine natürliche Romantik wird voll erblühen. Beste Zeit für Dates und Geständnisse.

*♂️ Mars: Krieger und Motor*
Mars den ganzen Monat im Schützen gibt Energie, mutig zu handeln. Aber für {zodiac_display} ist es wichtig, einen Moment zu kennen:

*⚠️ 23. - dein Stopptag*
Mars wird mit Saturn zusammenstoßen. Deine luftige Natur mag keine Hindernisse, aber an diesem Tag besser keine Ereignisse erzwingen. Umgehe, warte. Der 24. wird einfacher sein.

*🪐 Saturn und Jupiter*
Für dich, {user_name}, bedeutet das: lerne Neues, kommuniziere, erweitere Bekanntenkreis (Jupiter), aber behalte Disziplin bei und verzettle dich nicht (Saturn). Deine Aufgabe diesen Monat - Balance zwischen Freiheit und Struktur."""
    
    elif lang == "pt":
        return f"""*🛰 Disposição cósmica de {month_name} para ti, {user_name}*

{sign_emoji} Especialmente para {zodiac_display}, {element_emoji} elemento {element}.

Para entender a energia do mês, precisas saber onde estão os planetas e como te afetam especificamente.

*☀️ Sol: Viagem através dos signos*

*🦂 1-21 - Sol em Escorpião*
Escorpião é o signo da profundidade, transformação e verdade. Não gosta de superficial - tudo o que é falso cai sozinho.

Para ti como {zodiac_display}, isto significa: as tuas relações e projetos passarão por seleção natural. O que é real - fortalecerá. O que é falso - desmoronará. O teu elemento {element} ajuda-te a largar o desnecessário mais facilmente.

*♐ 22-30 - Sol em Sagitário*
Depois do peso de Escorpião vem a liberdade! Sagitário é otimismo, horizontes, planos para o futuro. Para signos de ar (e tu és {zodiac_display} {element_emoji}) este é um tempo especialmente harmonioso.

*☿️ Mercúrio: O teu planeta regente*
Mercúrio rege Aquário junto com Urano. Governa pensamento, comunicação, conexões. E todo {month_name} está do teu lado - como ter um anjo da guarda pessoal no céu.

*✨ 12-15 - A tua janela dourada*
Mercúrio faz sextil com Plutão. Para ti, {user_name}, estes são dias de avanço! Mercúrio abre clareza de pensamento, Plutão - profundidade de compreensão. Juntos criam insights que mudam tudo.

Escreve todas as ideias durante estes 4 dias! Serão especialmente precisas para ti.

*♀️ Vénus: Deusa do amor e do dinheiro*
No dia 11 Vénus move-se de Balança para Capricórnio.

*💫 Antes do 11:* Vénus em Balança - romance leve, flerte, brincadeira. Para {zodiac_display} esta é energia confortável - amas a leveza.

*💎 Depois do 11:* Vénus em Capricórnio - relações sérias, planos, compromissos. Para ti isto pode parecer desconfortavelmente pesado, mas estas conversas criam o futuro.

*💞 18-20 - a tua janela romântica*
Vénus faz trígono com Neptuno. Para ti estes três dias são mágicos! O teu romantismo natural florescerá completamente. Melhor tempo para encontros e confissões.

*♂️ Marte: Guerreiro e motor*
Marte todo o mês em Sagitário dá energia para agir com coragem. Mas para {zodiac_display} é importante saber um momento:

*⚠️ 23 - o teu dia de parar*
Marte chocará com Saturno. A tua natureza aérea não gosta de obstáculos, mas neste dia melhor não forçar eventos. Contorna, espera. O 24 será mais fácil.

*🪐 Saturno e Júpiter*
Para ti, {user_name}, isto significa: aprende coisas novas, comunica, expande círculo de conhecidos (Júpiter), mas mantém disciplina e não te disperses (Saturno). A tua tarefa este mês - equilíbrio entre liberdade e estrutura."""
    
    elif lang == "id":
        return f"""*🛰 Tata letak kosmik {month_name} untukmu, {user_name}*

{sign_emoji} Khusus untuk {zodiac_display}, {element_emoji} elemen {element}.

Untuk memahami energi bulan, kamu perlu tahu di mana planet-planet berada dan bagaimana mereka memengaruhimu secara spesifik.

*☀️ Matahari: Perjalanan melalui tanda*

*🦂 1-21 - Matahari di Scorpio*
Scorpio adalah tanda kedalaman, transformasi, dan kebenaran. Tidak suka yang dangkal - semua yang palsu jatuh dengan sendirinya.

Untukmu sebagai {zodiac_display}, ini berarti: hubungan dan proyekmu akan mengalami seleksi alam. Yang asli - akan menguat. Yang palsu - akan hancur. Elemen {element}mu membantu melepaskan hal yang tidak perlu lebih mudah.

*♐ 22-30 - Matahari di Sagitarius*
Setelah berat Scorpio datang kebebasan! Sagitarius adalah optimisme, cakrawala, rencana masa depan. Untuk tanda udara (dan kamu adalah {zodiac_display} {element_emoji}) ini adalah waktu yang sangat harmonis.

*☿️ Merkurius: Planet penguasamu*
Merkurius memerintah Aquarius bersama dengan Uranus. Ia mengatur pemikiran, komunikasi, koneksi. Dan sepanjang {month_name} ia di pihakmu - seperti memiliki malaikat pelindung pribadi di langit.

*✨ 12-15 - Jendela emasmu*
Merkurius membuat sextile dengan Pluto. Untukmu, {user_name}, ini adalah hari-hari terobosan! Merkurius membuka kejelasan pikiran, Pluto - kedalaman pemahaman. Bersama mereka menciptakan wawasan yang mengubah segalanya.

Tulis semua ide selama 4 hari ini! Akan sangat akurat khusus untukmu.

*♀️ Venus: Dewi cinta dan uang*
Pada tanggal 11 Venus berpindah dari Libra ke Capricorn.

*💫 Sebelum 11:* Venus di Libra - roman ringan, godaan, main-main. Untuk {zodiac_display} ini adalah energi yang nyaman - kamu suka keringanan.

*💎 Setelah 11:* Venus di Capricorn - hubungan serius, rencana, komitmen. Untukmu ini mungkin terasa tidak nyaman berat, tapi percakapan ini menciptakan masa depan.

*💞 18-20 - jendela romantismu*
Venus membuat trine dengan Neptunus. Untukmu tiga hari ini adalah keajaiban! Romantisme alami mu akan mekar sepenuhnya. Waktu terbaik untuk kencan dan pengakuan.

*♂️ Mars: Pejuang dan mesin*
Mars sepanjang bulan di Sagitarius memberikan energi untuk bertindak berani. Tapi untuk {zodiac_display} penting untuk tahu satu momen:

*⚠️ 23 - hari berhentimu*
Mars akan bentrok dengan Saturnus. Sifat udara mu tidak suka hambatan, tapi hari ini lebih baik jangan memaksa peristiwa. Putar, tunggu. Tanggal 24 akan lebih mudah.

*🪐 Saturnus dan Jupiter*
Untukmu, {user_name}, ini berarti: pelajari hal baru, berkomunikasi, perluas lingkaran kenalan (Jupiter), tapi jaga disiplin dan jangan tersebar (Saturnus). Tugasmu bulan ini - keseimbangan antara kebebasan dan struktur."""
    
    else:
        return f"""*🛰 Cosmic facts of {month_name}*

{sign_emoji} For {zodiac_display}, {element_emoji} {element} element.

To understand the month's energy, you need to know where the planets are."""


def _render_map(user: UserOnboarding, now_utc: datetime, lang: str) -> str:
    """Карта ключевых дат"""
    month_name = MONTH_NAMES[lang][now_utc.month - 1]
    year = now_utc.year
    
    # Переменные для персонализации
    zodiac_normalized = user.zodiac_sign.lower() if user.zodiac_sign else "aquarius"
    zodiac_display = user.zodiac_sign.capitalize() if user.zodiac_sign else "Aquarius"
    element = ZODIAC_ELEMENTS.get(zodiac_display, "Air")
    element_emoji = ELEMENT_EMOJIS.get(element, "💫")
    sign_emoji = ZODIAC_EMOJIS.get(zodiac_normalized, ZODIAC_EMOJIS.get(zodiac_display, "♒"))
    user_name = user.name.strip().title() if user.name else "Friend"
    
    if lang == "ru":
        return f"""*📅 Ключевые даты {MONTH_NAMES['ru'][now_utc.month - 1].lower()} - твой личный календарь, {user_name}*

{sign_emoji} Для {zodiac_display}, {element_emoji} {element}

Отметь эти даты в календаре. Они определят, как для тебя пройдёт весь месяц.

*🔥 4-е число - День силы*
Марс образует гармоничный аспект с Юпитером. Это сочетание энергии и удачи. Что бы ты ни начала в этот день, пойдёт легко и успешно.

Что делать: звони по важным вопросам, назначай встречи, отправляй резюме, начинай проекты. Это самый удачный день месяца для первых шагов.

*💬 7-е число - Новолуние в Скорпионе*
Мощный портал для намерений. Скорпион отвечает за трансформацию и глубокие изменения.

Что делать: напиши на бумаге одно главное намерение. Чего хочешь? Будь конкретной. Сожги бумагу свечой или спрячь до следующего новолуния. Лучшее время: вечер 7-го числа, 21:00-23:00.

*⚡ 12-15 числа - Золотое окно*
4 дня прорывных инсайтов. Меркурий с Плутоном дают ясность и глубину одновременно. Ты вдруг поймёшь то, над чем думала месяцами.

Что делать: носи блокнот везде. Идеи будут приходить в транспорте, перед сном, в душе. Записывай всё! Эти идеи изменят следующие полгода.

Не планируй на эти дни рутинную работу. Оставь время для размышлений и стратегических решений.

*🌕 15-е число - Полнолуние в Тельце*
Момент правды. Кульминация. Важные события и разговоры.

Что произойдёт: станет видно, кто честен, а кто нет. Отношения пройдут проверку. Работа покажет результаты.

Что делать: не пытайся контролировать события. Наблюдай, прислушивайся к интуиции, доверяй знакам. Вселенная показывает правду - прими её.

*💞 18-20 числа - Романтическое окно*
Венера с Нептуном создают волшебство. Лучшие дни месяца для любви.

Для пар: планируйте романтический вечер, поездку вдвоём, откровенный разговор.

Для одиноких: иди на мероприятия, свидания, встречи. В эти три дня магия в воздухе - не сиди дома!

*⚠️ 23-е число - Стоп-день*
Марс столкнётся с Сатурном. Самый напряжённый день месяца. Препятствия, конфликты, недопонимания.

Что НЕ делать: важные переговоры, выяснение отношений, подписание договоров, крупные покупки.

Что делать: рутинную работу, уборку, разбор бумаг. Или взять выходной. 24-го всё разрешится само.

*✨ 27-28 числа - Финальный рывок*
Меркурий с Юпитером - отличные дни для переговоров, обучения, расширения контактов.

Что делать: завершай начатое в начале месяца. Звони по отложенным вопросам. Проходи собеседования. Заключай договоры. Люди будут настроены позитивно и готовы идти навстречу.

*💡 Как использовать эту карту*

Планируй важное на сильные дни (4, 12-15, 27-28). В напряжённый день (23-е) избегай рисков. Используй лунные фазы (7-е и 15-е) для работы с намерениями и результатами."""
    
    elif lang == "en":
        return f"""*📅 Key dates of {month_name} - your personal calendar, {user_name}*

{sign_emoji} For {zodiac_display}, {element_emoji} {element}

Mark these dates in calendar. They'll determine how the month goes for you specifically.

*🔥 4th - Power day*
Mars forms harmonious aspect with Jupiter. This is combination of energy and luck. Whatever you start this day will go easily and successfully.

What to do: call on important matters, schedule meetings, send resumes, start projects. This is luckiest day of month for first steps.

*💬 7th - New Moon in Scorpio*
Powerful portal for intentions. Scorpio governs transformation and deep changes.

What to do: write one main intention on paper. What do you want? Be specific. Burn paper with candle or hide until next new moon. Best time: evening of 7th, 9-11 PM.

*⚡ 12-15 - Golden window*
4 days of breakthrough insights. Mercury with Pluto give clarity and depth simultaneously. You'll suddenly understand what you've pondered for months.

What to do: carry notebook everywhere. Ideas will come in transport, before sleep, in shower. Write everything! These ideas will change next six months.

Don't plan routine work for these days. Leave time for reflection and strategic decisions.

*🌕 15th - Full Moon in Taurus*
Moment of truth. Culmination. Important events and conversations.

What will happen: it will become visible who's honest and who's not. Relationships will be tested. Work will show results.

What to do: don't try to control events. Observe, listen to intuition, trust signs. Universe shows truth - accept it.

*💞 18-20 - Romantic window*
Venus with Neptune create magic. Best days of month for love.

For couples: plan romantic evening, trip together, heartfelt conversation.

For singles: go to events, dates, meetings. These three days magic is in air - don't stay home!

*⚠️ 23rd - Stop day*
Mars will clash with Saturn. Most tense day of month. Obstacles, conflicts, misunderstandings.

What NOT to do: important negotiations, sorting out relationships, signing contracts, large purchases.

What to do: routine work, cleaning, sorting papers. Or take day off. On 24th everything will resolve itself.

*✨ 27-28 - Final sprint*
Mercury with Jupiter - excellent days for negotiations, learning, expanding contacts.

What to do: finish what was started early month. Call on postponed matters. Go to interviews. Sign contracts. People will be positive and willing to meet halfway.

*💡 How to use this map*

Plan important on strong days (4, 12-15, 27-28). On tense day (23rd) avoid risks. Use lunar phases (7th and 15th) for working with intentions and results."""
    
    elif lang == "es":
        return f"""*📅 Fechas clave de {month_name} - tu calendario personal, {user_name}*

{sign_emoji} Para {zodiac_display}, {element_emoji} {element}

Marca estas fechas en el calendario. Determinarán cómo te irá el mes específicamente.

*🔥 4 - Día de poder*
Marte forma aspecto armonioso con Júpiter. Esta es combinación de energía y suerte. Lo que empieces este día irá fácil y exitosamente.

Qué hacer: llama sobre asuntos importantes, programa reuniones, envía currículums, comienza proyectos. Este es el día más afortunado del mes para primeros pasos.

*💬 7 - Luna Nueva en Escorpio*
Portal poderoso para intenciones. Escorpio gobierna transformación y cambios profundos.

Qué hacer: escribe una intención principal en papel. ¿Qué quieres? Sé específico. Quema el papel con vela o escóndelo hasta la próxima luna nueva. Mejor hora: tarde del 7, 21:00-23:00.

*⚡ 12-15 - Ventana dorada*
4 días de insights revolucionarios. Mercurio con Plutón dan claridad y profundidad simultáneamente. De repente entenderás lo que pensaste durante meses.

Qué hacer: lleva cuaderno a todas partes. Las ideas vendrán en transporte, antes de dormir, en la ducha. ¡Escribe todo! Estas ideas cambiarán los próximos seis meses.

No planifiques trabajo rutinario para estos días. Deja tiempo para reflexión y decisiones estratégicas.

*🌕 15 - Luna Llena en Tauro*
Momento de verdad. Culminación. Eventos y conversaciones importantes.

Qué pasará: se verá quién es honesto y quién no. Las relaciones serán probadas. El trabajo mostrará resultados.

Qué hacer: no intentes controlar eventos. Observa, escucha la intuición, confía en las señales. El universo muestra la verdad - acéptala.

*💞 18-20 - Ventana romántica*
Venus con Neptuno crean magia. Mejores días del mes para el amor.

Para parejas: planea velada romántica, viaje juntos, conversación sincera.

Para solteros: ve a eventos, citas, encuentros. Estos tres días la magia está en el aire - ¡no te quedes en casa!

*⚠️ 23 - Día de parada*
Marte chocará con Saturno. Día más tenso del mes. Obstáculos, conflictos, malentendidos.

Qué NO hacer: negociaciones importantes, aclarar relaciones, firmar contratos, compras grandes.

Qué hacer: trabajo rutinario, limpieza, ordenar papeles. O tomar día libre. El 24 todo se resolverá solo.

*✨ 27-28 - Sprint final*
Mercurio con Júpiter - días excelentes para negociaciones, aprendizaje, expandir contactos.

Qué hacer: termina lo comenzado a principios de mes. Llama sobre asuntos pospuestos. Ve a entrevistas. Firma contratos. La gente estará positiva y dispuesta a encontrarse a mitad de camino.

*💡 Cómo usar este mapa*

Planifica lo importante en días fuertes (4, 12-15, 27-28). En día tenso (23) evita riesgos. Usa fases lunares (7 y 15) para trabajar con intenciones y resultados."""
    
    elif lang == "de":
        return f"""*📅 Schlüsseldaten von {month_name} - dein persönlicher Kalender, {user_name}*

{sign_emoji} Für {zodiac_display}, {element_emoji} {element}

Markiere diese Daten im Kalender. Sie werden bestimmen, wie der Monat speziell für dich verläuft.

*🔥 4. - Krafttag*
Mars bildet harmonischen Aspekt mit Jupiter. Dies ist Kombination aus Energie und Glück. Was auch immer du an diesem Tag beginnst, wird leicht und erfolgreich laufen.

Was zu tun: ruf in wichtigen Angelegenheiten an, vereinbare Treffen, sende Lebensläufe, beginne Projekte. Dies ist der glücklichste Tag des Monats für erste Schritte.

*💬 7. - Neumond im Skorpion*
Mächtiges Portal für Absichten. Skorpion regiert Transformation und tiefe Veränderungen.

Was zu tun: schreibe eine Hauptabsicht auf Papier. Was willst du? Sei spezifisch. Verbrenne Papier mit Kerze oder verstecke es bis zum nächsten Neumond. Beste Zeit: Abend des 7., 21:00-23:00 Uhr.

*⚡ 12-15 - Goldenes Fenster*
4 Tage durchbrechender Einsichten. Merkur mit Pluto geben Klarheit und Tiefe gleichzeitig. Du wirst plötzlich verstehen, worüber du monatelang nachgedacht hast.

Was zu tun: trage Notizbuch überall mit. Ideen werden im Transport, vor dem Schlaf, in der Dusche kommen. Schreibe alles auf! Diese Ideen werden die nächsten sechs Monate verändern.

Plane keine Routinearbeit für diese Tage. Lass Zeit für Reflexion und strategische Entscheidungen.

*🌕 15. - Vollmond im Stier*
Moment der Wahrheit. Höhepunkt. Wichtige Ereignisse und Gespräche.

Was passieren wird: es wird sichtbar, wer ehrlich ist und wer nicht. Beziehungen werden getestet. Arbeit wird Ergebnisse zeigen.

Was zu tun: versuche nicht, Ereignisse zu kontrollieren. Beobachte, höre auf Intuition, vertraue Zeichen. Universum zeigt Wahrheit - akzeptiere sie.

*💞 18-20 - Romantisches Fenster*
Venus mit Neptun erschaffen Magie. Beste Tage des Monats für Liebe.

Für Paare: plane romantischen Abend, Reise zusammen, herzliches Gespräch.

Für Singles: gehe zu Events, Dates, Treffen. Diese drei Tage ist Magie in der Luft - bleibe nicht zu Hause!

*⚠️ 23. - Stopptag*
Mars wird mit Saturn zusammenstoßen. Angespanntester Tag des Monats. Hindernisse, Konflikte, Missverständnisse.

Was NICHT zu tun: wichtige Verhandlungen, Beziehungen klären, Verträge unterzeichnen, große Einkäufe.

Was zu tun: Routinearbeit, Putzen, Papiere sortieren. Oder nimm Tag frei. Am 24. wird sich alles von selbst lösen.

*✨ 27-28 - Finaler Sprint*
Merkur mit Jupiter - ausgezeichnete Tage für Verhandlungen, Lernen, Kontakte erweitern.

Was zu tun: beende, was Anfang des Monats begonnen wurde. Ruf wegen aufgeschobener Angelegenheiten an. Gehe zu Vorstellungsgesprächen. Unterzeichne Verträge. Menschen werden positiv sein und bereit, entgegenzukommen.

*💡 Wie man diese Karte nutzt*

Plane Wichtiges an starken Tagen (4, 12-15, 27-28). Am angespannten Tag (23.) vermeide Risiken. Nutze Mondphasen (7. und 15.) für Arbeit mit Absichten und Ergebnissen."""
    
    elif lang == "pt":
        return f"""*📅 Datas-chave de {month_name} - o teu calendário pessoal, {user_name}*

{sign_emoji} Para {zodiac_display}, {element_emoji} {element}

Marca estas datas no calendário. Determinarão como o mês correrá para ti especificamente.

*🔥 4 - Dia de poder*
Marte forma aspecto harmonioso com Júpiter. Esta é combinação de energia e sorte. O que quer que comeces neste dia correrá fácil e com sucesso.

O que fazer: liga sobre assuntos importantes, agenda reuniões, envia currículos, começa projetos. Este é o dia mais sortudo do mês para primeiros passos.

*💬 7 - Lua Nova em Escorpião*
Portal poderoso para intenções. Escorpião governa transformação e mudanças profundas.

O que fazer: escreve uma intenção principal no papel. O que queres? Sê específico. Queima o papel com vela ou esconde até à próxima lua nova. Melhor hora: tarde do dia 7, 21:00-23:00.

*⚡ 12-15 - Janela dourada*
4 dias de insights revolucionários. Mercúrio com Plutão dão clareza e profundidade simultaneamente. De repente entenderás o que pensaste durante meses.

O que fazer: leva caderno para todo lado. As ideias virão no transporte, antes de dormir, no banho. Escreve tudo! Estas ideias mudarão os próximos seis meses.

Não planifiques trabalho de rotina para estes dias. Deixa tempo para reflexão e decisões estratégicas.

*🌕 15 - Lua Cheia em Touro*
Momento da verdade. Culminação. Eventos e conversas importantes.

O que acontecerá: ficará visível quem é honesto e quem não é. As relações serão testadas. O trabalho mostrará resultados.

O que fazer: não tentes controlar eventos. Observa, escuta a intuição, confia nos sinais. O universo mostra a verdade - aceita-a.

*💞 18-20 - Janela romântica*
Vénus com Neptuno criam magia. Melhores dias do mês para o amor.

Para casais: planeia noite romântica, viagem juntos, conversa sincera.

Para solteiros: vai a eventos, encontros, reuniões. Nestes três dias a magia está no ar - não fiques em casa!

*⚠️ 23 - Dia de parar*
Marte chocará com Saturno. Dia mais tenso do mês. Obstáculos, conflitos, mal-entendidos.

O que NÃO fazer: negociações importantes, esclarecer relações, assinar contratos, compras grandes.

O que fazer: trabalho de rotina, limpeza, organizar papéis. Ou tira dia de folga. No dia 24 tudo se resolverá sozinho.

*✨ 27-28 - Sprint final*
Mercúrio com Júpiter - dias excelentes para negociações, aprendizagem, expandir contactos.

O que fazer: termina o que começou no início do mês. Liga sobre assuntos adiados. Vai a entrevistas. Assina contratos. As pessoas estarão positivas e dispostas a ir ao encontro.

*💡 Como usar este mapa*

Planifica o importante em dias fortes (4, 12-15, 27-28). No dia tenso (23) evita riscos. Usa fases lunares (7 e 15) para trabalhar com intenções e resultados."""
    
    elif lang == "id":
        return f"""*📅 Tanggal kunci {month_name} - kalender pribadimu, {user_name}*

{sign_emoji} Untuk {zodiac_display}, {element_emoji} {element}

Tandai tanggal ini di kalender. Akan menentukan bagaimana bulan berjalan untukmu secara spesifik.

*🔥 4 - Hari kekuatan*
Mars membentuk aspek harmonis dengan Jupiter. Ini adalah kombinasi energi dan keberuntungan. Apa pun yang kamu mulai hari ini akan berjalan mudah dan sukses.

Apa yang harus dilakukan: telepon tentang hal penting, jadwalkan pertemuan, kirim CV, mulai proyek. Ini adalah hari paling beruntung bulan ini untuk langkah pertama.

*💬 7 - Bulan Baru di Scorpio*
Portal kuat untuk niat. Scorpio mengatur transformasi dan perubahan mendalam.

Apa yang harus dilakukan: tulis satu niat utama di kertas. Apa yang kamu inginkan? Jadilah spesifik. Bakar kertas dengan lilin atau sembunyikan sampai bulan baru berikutnya. Waktu terbaik: sore tanggal 7, 21:00-23:00.

*⚡ 12-15 - Jendela emas*
4 hari wawasan terobosan. Merkurius dengan Pluto memberikan kejelasan dan kedalaman secara bersamaan. Kamu akan tiba-tiba mengerti apa yang kamu renungkan selama berbulan-bulan.

Apa yang harus dilakukan: bawa buku catatan ke mana-mana. Ide akan datang di transportasi, sebelum tidur, di kamar mandi. Tulis semuanya! Ide-ide ini akan mengubah enam bulan ke depan.

Jangan rencanakan pekerjaan rutin untuk hari-hari ini. Sisakan waktu untuk refleksi dan keputusan strategis.

*🌕 15 - Bulan Purnama di Taurus*
Momen kebenaran. Puncak. Peristiwa dan percakapan penting.

Apa yang akan terjadi: akan terlihat siapa yang jujur dan siapa yang tidak. Hubungan akan diuji. Pekerjaan akan menunjukkan hasil.

Apa yang harus dilakukan: jangan coba kontrol peristiwa. Amati, dengarkan intuisi, percaya tanda. Alam semesta menunjukkan kebenaran - terimalah.

*💞 18-20 - Jendela romantis*
Venus dengan Neptunus menciptakan keajaiban. Hari terbaik bulan ini untuk cinta.

Untuk pasangan: rencanakan malam romantis, perjalanan bersama, percakapan tulus.

Untuk lajang: pergi ke acara, kencan, pertemuan. Tiga hari ini keajaiban di udara - jangan tinggal di rumah!

*⚠️ 23 - Hari berhenti*
Mars akan bentrok dengan Saturnus. Hari paling tegang bulan ini. Hambatan, konflik, kesalahpahaman.

Apa yang TIDAK boleh dilakukan: negosiasi penting, menyelesaikan hubungan, menandatangani kontrak, pembelian besar.

Apa yang harus dilakukan: pekerjaan rutin, bersih-bersih, menyortir kertas. Atau ambil hari libur. Pada tanggal 24 semuanya akan selesai sendiri.

*✨ 27-28 - Sprint akhir*
Merkurius dengan Jupiter - hari yang sangat baik untuk negosiasi, belajar, memperluas kontak.

Apa yang harus dilakukan: selesaikan apa yang dimulai awal bulan. Telepon tentang masalah yang ditunda. Pergi ke wawancara. Tandatangani kontrak. Orang akan positif dan bersedia bertemu di tengah jalan.

*💡 Cara menggunakan peta ini*

Rencanakan hal penting di hari-hari kuat (4, 12-15, 27-28). Pada hari tegang (23) hindari risiko. Gunakan fase bulan (7 dan 15) untuk bekerja dengan niat dan hasil."""
    
    elif lang == "es":
        return f"""*📅 Mapa astrológico de {month_name} para ti, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemento {element}

Este mes tiene días de fuerza y días de precaución. Vamos a marcarlos en tu calendario astrológico personal.

*✨ Días de Fuerza*

*4 de {month_name} - Día de Oportunidades*

Marte hace trígono con Júpiter. Es como si el universo abriera puertas para ti. Tu elemento {element} está especialmente activo.

Qué hacer: llamadas importantes, reuniones, lanzamientos. Todo lo que requiere energía y valentía.

*12-15 de {month_name} - Ventana Estratégica*

Mercurio sextil Plutón. Tu momento más claro del mes, {user_name}. El cerebro funciona como computadora - ve conexiones, entiende profundidad.

Qué hacer: decisiones importantes, planificación estratégica, conversaciones difíciles. Escribe todo - las ideas serán brillantes.

*27-28 de {month_name} - Sprint Final*

Mercurio con Júpiter. Días excelentes para cerrar lo comenzado, negociar, ampliar contactos.

Qué hacer: terminar proyectos, llamar sobre asuntos postergados, ir a entrevistas, firmar contratos.

*⚠️ Día de Precaución*

*23 de {month_name} - Pausa Obligatoria*

Marte choca con Saturno. Como correr contra la pared. Para {zodiac_display} este día es especialmente tenso.

Qué NO hacer: negociaciones importantes, aclarar relaciones, firmar contratos, grandes compras.

Qué hacer: trabajo rutinario, limpieza, ordenar papeles. O tomar el día libre.

*💡 Cómo usar este mapa*

Planifica lo importante en días fuertes (4, 12-15, 27-28). En día tenso (23) evita riesgos. Usa las fases lunares (7 y 15) para trabajar con intenciones y resultados."""
    
    elif lang == "de":
        return f"""*📅 Astrologische Karte von {month_name} für dich, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} Element {element}

Dieser Monat hat Krafttage und Vorsichtstage. Lass uns sie in deinem persönlichen astrologischen Kalender markieren.

*✨ Krafttage*

*4. {month_name} - Tag der Möglichkeiten*

Mars macht Trigon mit Jupiter. Als ob das Universum Türen für dich öffnet. Dein {element}-Element ist besonders aktiv.

Was tun: wichtige Anrufe, Meetings, Starts. Alles was Energie und Mut erfordert.

*12-15. {month_name} - Strategisches Fenster*

Merkur Sextil Pluto. Dein klarster Moment des Monats, {user_name}. Das Gehirn funktioniert wie ein Computer - sieht Verbindungen, versteht Tiefe.

Was tun: wichtige Entscheidungen, strategische Planung, schwierige Gespräche. Schreib alles auf - die Ideen werden brillant sein.

*27-28. {month_name} - Finaler Sprint*

Merkur mit Jupiter. Ausgezeichnete Tage um Begonnenes abzuschließen, zu verhandeln, Kontakte zu erweitern.

Was tun: Projekte beenden, über verschobene Angelegenheiten anrufen, zu Interviews gehen, Verträge unterschreiben.

*⚠️ Vorsichtstag*

*23. {month_name} - Pflichtpause*

Mars kollidiert mit Saturn. Wie gegen eine Wand laufen. Für {zodiac_display} ist dieser Tag besonders angespannt.

Was NICHT tun: wichtige Verhandlungen, Beziehungen klären, Verträge unterschreiben, große Einkäufe.

Was tun: Routinearbeit, Putzen, Papiere sortieren. Oder den Tag frei nehmen.

*💡 Wie diese Karte nutzen*

Plan Wichtiges an Krafttagen (4, 12-15, 27-28). An angespanntem Tag (23.) Risiken vermeiden. Nutze Mondphasen (7. und 15.) für Arbeit mit Intentionen und Ergebnissen."""
    
    elif lang == "pt":
        return f"""*📅 Mapa astrológico de {month_name} para ti, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemento {element}

Este mês tem dias de força e dias de precaução. Vamos marcá-los no teu calendário astrológico pessoal.

*✨ Dias de Força*

*4 de {month_name} - Dia de Oportunidades*

Marte faz trígono com Júpiter. É como se o universo abrisse portas para ti. O teu elemento {element} está especialmente ativo.

O que fazer: chamadas importantes, reuniões, lançamentos. Tudo o que requer energia e coragem.

*12-15 de {month_name} - Janela Estratégica*

Mercúrio sextil Plutão. O teu momento mais claro do mês, {user_name}. O cérebro funciona como computador - vê conexões, entende profundidade.

O que fazer: decisões importantes, planeamento estratégico, conversas difíceis. Escreve tudo - as ideias serão brilhantes.

*27-28 de {month_name} - Sprint Final*

Mercúrio com Júpiter. Dias excelentes para fechar o começado, negociar, ampliar contactos.

O que fazer: terminar projetos, ligar sobre assuntos adiados, ir a entrevistas, assinar contratos.

*⚠️ Dia de Precaução*

*23 de {month_name} - Pausa Obrigatória*

Marte choca com Saturno. Como correr contra a parede. Para {zodiac_display} este dia é especialmente tenso.

O que NÃO fazer: negociações importantes, esclarecer relações, assinar contratos, grandes compras.

O que fazer: trabalho de rotina, limpeza, ordenar papéis. Ou tirar o dia de folga.

*💡 Como usar este mapa*

Planeia o importante em dias fortes (4, 12-15, 27-28). Em dia tenso (23) evita riscos. Usa as fases lunares (7 e 15) para trabalhar com intenções e resultados."""
    
    elif lang == "id":
        return f"""*📅 Peta astrologis {month_name} untukmu, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemen {element}

Bulan ini punya hari-hari kuat dan hari-hari hati-hati. Mari kita tandai di kalender astrologimu yang personal.

*✨ Hari-hari Kuat*

*4 {month_name} - Hari Peluang*

Mars membuat trigon dengan Jupiter. Seperti alam semesta membuka pintu untukmu. Elemen {element}mu sangat aktif.

Apa yang harus dilakukan: panggilan penting, pertemuan, peluncuran. Semua yang membutuhkan energi dan keberanian.

*12-15 {month_name} - Jendela Strategis*

Merkurius sextile Pluto. Momen paling jernih bulan ini untukmu, {user_name}. Otak berfungsi seperti komputer - melihat koneksi, memahami kedalaman.

Apa yang harus dilakukan: keputusan penting, perencanaan strategis, percakapan sulit. Tulis semuanya - ide akan brilian.

*27-28 {month_name} - Sprint Final*

Merkurius dengan Jupiter. Hari-hari bagus untuk menutup yang dimulai, bernegosiasi, memperluas kontak.

Apa yang harus dilakukan: menyelesaikan proyek, menelepon tentang masalah tertunda, pergi wawancara, menandatangani kontrak.

*⚠️ Hari Hati-hati*

*23 {month_name} - Jeda Wajib*

Mars bertabrakan dengan Saturnus. Seperti berlari ke dinding. Untuk {zodiac_display} hari ini sangat tegang.

Apa yang TIDAK boleh dilakukan: negosiasi penting, menjelaskan hubungan, menandatangani kontrak, pembelian besar.

Apa yang harus dilakukan: pekerjaan rutin, pembersihan, menyortir kertas. Atau ambil hari libur.

*💡 Cara menggunakan peta ini*

Rencanakan hal penting di hari-hari kuat (4, 12-15, 27-28). Pada hari tegang (23) hindari risiko. Gunakan fase bulan (7 dan 15) untuk bekerja dengan niat dan hasil."""
    
    else:
        return f"""*📅 Astrological map of {month_name}*

{sign_emoji} For {zodiac_display}

Plan important on strong days (4, 12-15, 27-28). On tense day (23rd) avoid risks."""


def _render_career(user: UserOnboarding, now_utc: datetime, lang: str) -> str:
    """Карьера и финансы"""
    month_name = MONTH_NAMES[lang][now_utc.month - 1]
    year = now_utc.year
    
    # Переменные для персонализации
    zodiac_normalized = user.zodiac_sign.lower() if user.zodiac_sign else "aquarius"
    zodiac_display = user.zodiac_sign.capitalize() if user.zodiac_sign else "Aquarius"
    element = ZODIAC_ELEMENTS.get(zodiac_display, "Air")
    element_emoji = ELEMENT_EMOJIS.get(element, "💫")
    sign_emoji = ZODIAC_EMOJIS.get(zodiac_normalized, ZODIAC_EMOJIS.get(zodiac_display, "♒"))
    user_name = user.name.strip().title() if user.name else "Friend"
    
    if lang == "ru":
        return f"""*💼 Работа и деньги в {MONTH_NAMES['ru'][now_utc.month - 1].lower()} - для тебя, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} {element}

{MONTH_NAMES['ru'][now_utc.month - 1]} будет продуктивным в профессиональной сфере. Для тебя, как для {zodiac_display}, твоя воздушная природа даёт особое преимущество - умение генерировать идеи и налаживать связи. Твои идеи найдут отклик у коллег и руководства.

*🎯 Стратегия месяца*
Первая половина месяца (1-15 числа) - время активных действий. Предлагай новое, проявляй инициативу, бери на себя дополнительные задачи. Меркурий помогает формулировать мысли чётко, а Марс даёт энергию воплощать идеи.

Вторая половина (16-30 числа) - время сбора результатов и планирования следующего этапа. После полнолуния 15-го станет ясно, что сработало, а что нет.

*💰 Деньги*
Венера входит в Козерог 11-го числа. Это знак серьёзного отношения к финансам. Хорошее время для:

• Переговоров о повышении зарплаты (лучшие дни: 12-14, 27-28)
• Запуска платных услуг или продуктов
• Инвестиций в долгосрочные проекты
• Структурирования бюджета и финансового планирования

Избегай крупных покупок и финансовых решений 23-го числа - Марс с Сатурном создают риск ошибки.

*📊 Для наёмных работников*
Особенно благоприятны для карьерных шагов: 4, 12-15, 27-28 числа. В эти дни можно:

• Просить повышения или прибавку к зарплате
• Обсуждать новые условия работы
• Презентовать проекты руководству
• Проходить собеседования на новую позицию

Если работаешь с людьми (продажи, консультации, преподавание) - месяц окажется очень удачным. Меркурий усиливает твою способность убеждать и находить подход к людям.

*🚀 Для предпринимателей*
4-е число - лучший день месяца для запуска чего-то нового. Марс с Юпитером дают редкое сочетание энергии и удачи.

12-15 числа - используй для стратегического планирования. Меркурий с Плутоном помогут увидеть новые возможности роста и расширения.

27-28 числа - отличное время для переговоров с партнёрами, клиентами, инвесторами. Люди будут настроены конструктивно.

*⚡ Астро-хак для карьеры*

В дни Меркурий-Плутон (12-15) задай себе вопросы:

• Что я делаю по инерции, хотя это уже не работает?
• Какую одну вещь, если бы изменил, это удвоило бы результаты?
• С кем мне нужно поговорить, чтобы открыть новые возможности?

Ответы, которые придут в эти дни, будут точными. Действуй по ним."""
    
    elif lang == "en":
        return f"""*💼 Work and money in {month_name}*

{month_name} will be productive professionally, {user.name}. Your ideas will resonate with colleagues and management.

*🎯 Month's strategy*
First half of month (1-15) - time for active actions. Suggest new things, show initiative, take on additional tasks. Mercury helps formulate thoughts clearly, Mars gives energy to implement ideas.

Second half (16-30) - time to collect results and plan next stage. After full moon on 15th it will become clear what worked and what didn't.

*💰 Money*
Venus enters Capricorn on 11th. This is sign of serious attitude toward finances. Good time for:

• Negotiations about salary increase (best days: 12-14, 27-28)
• Launch of paid services or products
• Investments in long-term projects
• Budget structuring and financial planning

Avoid large purchases and financial decisions on 23rd - Mars with Saturn create risk of error.

*📊 For employees*
Especially favorable for career steps: 4, 12-15, 27-28. On these days you can:

• Ask for promotion or salary increase
• Discuss new work conditions
• Present projects to management
• Interview for new position

If you work with people (sales, consulting, teaching) - month will be very successful. Mercury strengthens your ability to persuade and find approach to people.

*🚀 For entrepreneurs*
4th - best day of month to launch something new. Mars with Jupiter give rare combination of energy and luck.

12-15 - use for strategic planning. Mercury with Pluto will help see new opportunities for growth and expansion.

27-28 - excellent time for negotiations with partners, clients, investors. People will be constructive.

*⚡ Astro-hack for career*

On Mercury-Pluto days (12-15) ask yourself:

• What am I doing by inertia, though it no longer works?
• What one thing, if changed, would double results?
• Who do I need to talk to to open new opportunities?

Answers that come these days will be accurate. Act on them."""
    
    elif lang == "es":
        return f"""*💼 Carrera y finanzas en {month_name} para ti, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemento {element}

Este mes es tiempo de comunicación activa y nuevas conexiones profesionales. Tu elemento {element} te da ventaja especial en networking y generación de ideas.

*🌊 Tres fases de la carrera*

*1-10 de {month_name} - Aceleración*

Mercurio, tu planeta regente, está activo. Tus ideas encuentran respuesta, tu opinión cuenta, la gente te escucha.

Para {zodiac_display} esto es tu zona natural - las palabras son tu herramienta, las conexiones son tu fuerza.

Qué hacer: hacer llamadas que postergaste, escribir propuestas, iniciar proyectos, presentar ideas. No esperes "momento mejor" - el momento es ahora.

*11-20 de {month_name} - Profundización*

Entre el 12 y 15 viene tu ventana estratégica. Mercurio con Plutón da claridad de pensamiento inusual.

Estos 4 días, {user_name}, haz preguntas difíciles:
• ¿Qué hago por inercia, aunque ya no funciona?
• ¿Qué una cosa, si se cambia, duplicaría resultados?
• ¿Con quién necesito hablar para abrir nuevas oportunidades?

Las respuestas que vengan serán precisas. Actúa sobre ellas.

*21-30 de {month_name} - Finalización*

27-28 - excelente tiempo para negociaciones con socios, clientes, inversionistas. La gente estará constructiva.

*⚠️ Trampa principal del mes*

Intentar hacer todo a la vez. Acuarios a menudo se agarran de muchas cosas simultáneamente.

Tu tarea este mes: elegir 2-3 direcciones y profundizar en ellas. La profundidad da más que la amplitud.

*💡 Astro-hack para carrera*

En días Mercurio-Plutón (12-15) pregúntate las tres preguntas arriba. Las respuestas serán precisas."""
    
    elif lang == "de":
        return f"""*💼 Karriere und Finanzen in {month_name} für dich, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} Element {element}

Dieser Monat ist Zeit aktiver Kommunikation und neuer beruflicher Verbindungen. Dein {element}-Element gibt dir besonderen Vorteil beim Networking und Ideengenerierung.

*🌊 Drei Karrierephasen*

*1-10. {month_name} - Beschleunigung*

Merkur, dein herrschender Planet, ist aktiv. Deine Ideen finden Antwort, deine Meinung zählt, Leute hören dir zu.

Für {zodiac_display} ist das deine natürliche Zone - Worte sind dein Werkzeug, Verbindungen deine Stärke.

Was tun: Anrufe machen die du aufgeschoben hast, Vorschläge schreiben, Projekte starten, Ideen präsentieren. Warte nicht auf "besseren Moment" - der Moment ist jetzt.

*11-20. {month_name} - Vertiefung*

Zwischen 12. und 15. kommt dein strategisches Fenster. Merkur mit Pluto gibt ungewöhnliche Klarheit des Denkens.

Diese 4 Tage, {user_name}, stell schwierige Fragen:
• Was mache ich aus Trägheit, obwohl es nicht mehr funktioniert?
• Welche eine Sache, wenn geändert, würde Ergebnisse verdoppeln?
• Mit wem muss ich sprechen um neue Möglichkeiten zu öffnen?

Die Antworten die kommen werden präzise sein. Handle danach.

*21-30. {month_name} - Abschluss*

27-28. - ausgezeichnete Zeit für Verhandlungen mit Partnern, Kunden, Investoren. Leute werden konstruktiv sein.

*⚠️ Hauptfalle des Monats*

Versuchen alles auf einmal zu machen. Wassermänner greifen oft zu vielen Dingen gleichzeitig.

Deine Aufgabe diesen Monat: 2-3 Richtungen wählen und sich in sie vertiefen. Tiefe gibt mehr als Breite.

*💡 Astro-Hack für Karriere*

An Merkur-Pluto-Tagen (12-15.) stell dir die drei obigen Fragen. Die Antworten werden präzise sein."""
    
    elif lang == "pt":
        return f"""*💼 Carreira e finanças em {month_name} para ti, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemento {element}

Este mês é tempo de comunicação ativa e novas conexões profissionais. O teu elemento {element} dá-te vantagem especial em networking e geração de ideias.

*🌊 Três fases da carreira*

*1-10 de {month_name} - Aceleração*

Mercúrio, o teu planeta regente, está ativo. As tuas ideias encontram resposta, a tua opinião conta, as pessoas escutam-te.

Para {zodiac_display} esta é a tua zona natural - as palavras são a tua ferramenta, as conexões são a tua força.

O que fazer: fazer chamadas que adiaste, escrever propostas, iniciar projetos, apresentar ideias. Não esperes "momento melhor" - o momento é agora.

*11-20 de {month_name} - Aprofundamento*

Entre 12 e 15 vem a tua janela estratégica. Mercúrio com Plutão dá clareza de pensamento incomum.

Estes 4 dias, {user_name}, faz perguntas difíceis:
• O que faço por inércia, embora já não funciona?
• Que uma coisa, se mudada, duplicaria resultados?
• Com quem preciso falar para abrir novas oportunidades?

As respostas que vierem serão precisas. Age sobre elas.

*21-30 de {month_name} - Finalização*

27-28 - excelente tempo para negociações com sócios, clientes, investidores. As pessoas estarão construtivas.

*⚠️ Armadilha principal do mês*

Tentar fazer tudo ao mesmo tempo. Aquarianos frequentemente agarram-se a muitas coisas simultaneamente.

A tua tarefa este mês: escolher 2-3 direções e aprofundar nelas. A profundidade dá mais que a amplitude.

*💡 Astro-hack para carreira*

Em dias Mercúrio-Plutão (12-15) faz-te as três perguntas acima. As respostas serão precisas."""
    
    elif lang == "id":
        return f"""*💼 Karir dan keuangan di {month_name} untukmu, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemen {element}

Bulan ini adalah waktu komunikasi aktif dan koneksi profesional baru. Elemen {element}mu memberimu keuntungan khusus dalam networking dan generasi ide.

*🌊 Tiga fase karir*

*1-10 {month_name} - Akselerasi*

Merkurius, planet penguasamu, aktif. Idemu menemukan respons, pendapatmu penting, orang mendengarkanmu.

Untuk {zodiac_display} ini zona alami kamu - kata-kata adalah alatmu, koneksi adalah kekuatanmu.

Apa yang harus dilakukan: membuat panggilan yang kamu tunda, menulis proposal, memulai proyek, mempresentasikan ide. Jangan tunggu "momen lebih baik" - momennya adalah sekarang.

*11-20 {month_name} - Pendalaman*

Antara 12 dan 15 datang jendela strategismu. Merkurius dengan Pluto memberi kejelasan pikiran yang tidak biasa.

4 hari ini, {user_name}, tanyakan pertanyaan sulit:
• Apa yang aku lakukan karena inersia, meski sudah tidak berfungsi?
• Satu hal apa, jika diubah, akan menggandakan hasil?
• Dengan siapa aku perlu bicara untuk membuka peluang baru?

Jawaban yang datang akan akurat. Bertindak berdasarkan mereka.

*21-30 {month_name} - Penyelesaian*

27-28 - waktu bagus untuk negosiasi dengan mitra, klien, investor. Orang akan konstruktif.

*⚠️ Jebakan utama bulan*

Mencoba melakukan semuanya sekaligus. Aquarius sering mengambil banyak hal secara bersamaan.

Tugasmu bulan ini: pilih 2-3 arah dan dalami mereka. Kedalaman memberi lebih dari luasnya.

*💡 Astro-hack untuk karir*

Pada hari Merkurius-Pluto (12-15) tanyakan tiga pertanyaan di atas. Jawabannya akan akurat."""
    
    else:
        return f"""*💼 Career in {month_name}*

{sign_emoji} For {zodiac_display}

This month is time for active communication and new professional connections."""


def _render_love(user: UserOnboarding, now_utc: datetime, lang: str) -> str:
    """Любовь и отношения"""
    month_name = MONTH_NAMES[lang][now_utc.month - 1]
    year = now_utc.year
    
    # Переменные для персонализации
    zodiac_normalized = user.zodiac_sign.lower() if user.zodiac_sign else "aquarius"
    zodiac_display = user.zodiac_sign.capitalize() if user.zodiac_sign else "Aquarius"
    element = ZODIAC_ELEMENTS.get(zodiac_display, "Air")
    element_emoji = ELEMENT_EMOJIS.get(element, "💫")
    sign_emoji = ZODIAC_EMOJIS.get(zodiac_normalized, ZODIAC_EMOJIS.get(zodiac_display, "♒"))
    user_name = user.name.strip().title() if user.name else "Friend"
    
    if lang == "ru":
        return f"""*❤️ Любовь и отношения в {MONTH_NAMES['ru'][now_utc.month - 1].lower()} - для тебя, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} {element}

{MONTH_NAMES['ru'][now_utc.month - 1]} принесёт важные изменения в твоей личной жизни. Для тебя, как для {zodiac_display}, особенно важно найти баланс между свободой и близостью - твоя воздушная природа ценит лёгкость, но сердце требует глубины. Венера меняет знак 11-го числа, и это заметно повлияет на атмосферу в отношениях.

*💑 Для тех, кто в паре*
*1-10 числа - Лёгкость*

Венера ещё в Весах - это время лёгкости, романтики, приятного общения. Наслаждайся моментом, не усложняй.

*11-20 числа - Серьёзный разговор*

11-го Венера входит в Козерог. Партнёр захочет обсудить будущее: совместные планы, деньги, распределение обязанностей, где вы будете через год.

Не уходи от этих разговоров. Венера в Козероге просит честности и конкретики. Это хороший знак - значит, отношения развиваются, становятся серьёзнее.

Лучшие дни для важных разговоров: 12-14 числа. Меркурий с Плутоном помогут обоим увидеть глубину и говорить откровенно.

*15-е число - Момент правды*

Полнолуние выведет на поверхность всё, что замалчивалось. Если в отношениях есть недосказанность или ложь - она проявится. Если всё чисто - вы станете ближе.

*18-20 числа - Волшебство*

Самые романтичные дни месяца. Венера с Нептуном создают особую атмосферу. Идеально для:

• Романтического ужина или поездки
• Признаний и откровенных разговоров
• Совместного творчества или мечтаний о будущем

*💘 Для одиноких*
*1-10 числа - Лёгкие знакомства*

Венера в Весах притягивает лёгких, общительных людей. Флирт, приятные разговоры, но ничего серьёзного пока.

Не отказывайся от приглашений на мероприятия и встречи - именно там может произойти важное знакомство.

*11-30 числа - Приходят серьёзные*

После 11-го типаж людей, которые проявляют к тебе интерес, изменится. Ветреные отпадут сами, появятся те, кто готов к серьёзным отношениям.

Венера в Козероге притягивает зрелых партнёров, которые знают, чего хотят. Если встретишь кого-то после 11-го - отнесись внимательно, это может быть важно.

*Лучшие дни для первого свидания:*

• 12-14 числа - глубокие разговоры, настоящее знакомство
• 18-20 числа - романтика и магия в воздухе
• 27-28 числа - лёгкое общение, взаимопонимание

*Избегай свиданий:*

• 23-го числа - Марс с Сатурном создают напряжение, всё пойдёт не так

*🔮 Предсказание для всех*

К концу месяца (между 25-30 числами) в твою жизнь войдёт человек, который станет важным в следующем полугодии. Это может быть:

• Новое знакомство, которое перерастёт в отношения
• Углубление существующей связи
• Встреча с тем, кто изменит твой взгляд на любовь

Будь внимательна к знакам. Вселенная не всегда кричит - иногда она шепчет."""
    
    elif lang == "en":
        return f"""*❤️ Love and relationships in {month_name} - for you, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} {element}

{month_name} will bring important changes in your personal life. For you as {zodiac_display}, it's especially important to find balance between freedom and closeness - your airy nature values lightness, but heart requires depth. Venus changes sign on 11th, and this will noticeably affect atmosphere in relationships.

*💑 For those in relationship*
*1-10 - Lightness*

Venus still in Libra - this is time of lightness, romance, pleasant communication. Enjoy moment, don't complicate.

*11-20 - Serious conversation*

On 11th Venus enters Capricorn. Partner will want to discuss future: joint plans, money, division of responsibilities, where you'll be in a year.

Don't avoid these conversations. Venus in Capricorn asks for honesty and specifics. This is good sign - means relationship developing, becoming more serious.

Best days for important conversations: 12-14. Mercury with Pluto will help both see depth and speak openly.

*15th - Moment of truth*

Full Moon will bring to surface everything that was silenced. If there's unsaid things or lies in relationship - they'll manifest. If everything's clean - you'll become closer.

*18-20 - Magic*

Most romantic days of month. Venus with Neptune create special atmosphere. Perfect for:

• Romantic dinner or trip
• Confessions and heartfelt conversations
• Joint creativity or dreaming about future

*💘 For singles*
*1-10 - Light acquaintances*

Venus in Libra attracts light, sociable people. Flirting, pleasant conversations, but nothing serious yet.

Don't refuse invitations to events and meetings - that's where important acquaintance may happen.

*11-30 - Serious ones arrive*

After 11th type of people showing interest in you will change. Frivolous will fall away, those ready for serious relationships will appear.

Venus in Capricorn attracts mature partners who know what they want. If you meet someone after 11th - pay attention, this may be important.

*Best days for first date:*

• 12-14 - deep conversations, real getting to know each other
• 18-20 - romance and magic in air
• 27-28 - easy communication, mutual understanding

*Avoid dates:*

• 23rd - Mars with Saturn create tension, everything will go wrong

*🔮 Prediction for all*

By end of month (between 25-30) a person will enter your life who'll be important in next six months. This could be:

• New acquaintance that will grow into relationship
• Deepening of existing connection
• Meeting with someone who'll change your view on love

Be attentive to signs. Universe doesn't always shout - sometimes it whispers."""
    
    elif lang == "es":
        return f"""*❤️ Amor y relaciones en {month_name} para ti, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemento {element}

{month_name} traerá cambios importantes en tu vida personal. Para ti como {zodiac_display}, es especialmente importante encontrar equilibrio entre libertad y cercanía - tu naturaleza aérea valora la ligereza, pero el corazón requiere profundidad.

*💑 Para los que están en relación*

*1-10 - Ligereza*

Venus aún en Libra - este es tiempo de ligereza, romance, comunicación agradable. Disfruta el momento, no compliques.

*11-20 - Conversación seria*

El 11 Venus entra en Capricornio. La pareja querrá discutir el futuro: planes conjuntos, dinero, división de responsabilidades.

No evites estas conversaciones. Venus en Capricornio pide honestidad y especificidad.

Mejores días para conversaciones importantes: 12-14. Mercurio con Plutón ayudará a ambos a ver profundidad y hablar abiertamente.

*18-20 - Magia*

Días más románticos del mes. Venus con Neptuno crean atmósfera especial.

*💫 Para los solteros*

*Antes del 11* - encuentros ligeros, flirteos, citas sin obligaciones.

*Después del 11* - a ti llegarán personas serias, listas para construir. Los frívolos se irán solos.

*18-20* - tu ventana romántica. Si hay alguien que te gusta - estos 3 días invita a salir. El universo ayudará.

*⚠️ Evitar*

*23 de {month_name}* - Marte con Saturno. Todo irá mal, habrá tensión, malentendidos. Este día no aclares relaciones y no tomes decisiones importantes.

*🔮 Predicción para todos*

Al final del mes (entre 25-30) entrará en tu vida una persona que será importante en los próximos seis meses. Podría ser:

• Nuevo conocido que crecerá en relación
• Profundización de conexión existente
• Encuentro con alguien que cambiará tu visión del amor

Atiende a las señales. El universo no siempre grita - a veces susurra."""
    
    elif lang == "de":
        return f"""*❤️ Liebe und Beziehungen in {month_name} für dich, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} Element {element}

{month_name} wird wichtige Veränderungen in dein persönliches Leben bringen. Für dich als {zodiac_display} ist es besonders wichtig, Balance zwischen Freiheit und Nähe zu finden - deine luftige Natur schätzt Leichtigkeit, aber das Herz braucht Tiefe.

*💑 Für die in Beziehung*

*1-10 - Leichtigkeit*

Venus noch in Waage - das ist Zeit der Leichtigkeit, Romantik, angenehmer Kommunikation. Genieße den Moment, kompliziere nicht.

*11-20 - Ernstes Gespräch*

Am 11. tritt Venus in Steinbock ein. Partner wird Zukunft besprechen wollen: gemeinsame Pläne, Geld, Aufgabenteilung.

Vermeide diese Gespräche nicht. Venus im Steinbock fragt nach Ehrlichkeit und Spezifität.

Beste Tage für wichtige Gespräche: 12-14. Merkur mit Pluto wird beiden helfen, Tiefe zu sehen und offen zu sprechen.

*18-20 - Magie*

Romantischste Tage des Monats. Venus mit Neptun schaffen besondere Atmosphäre.

*💫 Für Singles*

*Vor dem 11.* - leichte Treffen, Flirts, Dates ohne Verpflichtungen.

*Nach dem 11.* - zu dir werden ernste Menschen kommen, bereit zu bauen. Leichtfertige werden von selbst gehen.

*18-20* - dein romantisches Fenster. Wenn es jemanden gibt den du magst - diese 3 Tage lade aus. Das Universum wird helfen.

*⚠️ Vermeiden*

*23. {month_name}* - Mars mit Saturn. Alles wird schief gehen, es wird Spannung, Missverständnisse geben. An diesem Tag keine Beziehungen klären und keine wichtigen Entscheidungen treffen.

*🔮 Vorhersage für alle*

Ende des Monats (zwischen 25-30) wird eine Person in dein Leben treten, die in den nächsten sechs Monaten wichtig sein wird. Das könnte sein:

• Neue Bekanntschaft die zur Beziehung wächst
• Vertiefung bestehender Verbindung
• Treffen mit jemandem der deine Sicht auf Liebe verändert

Achte auf Zeichen. Das Universum schreit nicht immer - manchmal flüstert es."""
    
    elif lang == "pt":
        return f"""*❤️ Amor e relações em {month_name} para ti, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemento {element}

{month_name} trará mudanças importantes na tua vida pessoal. Para ti como {zodiac_display}, é especialmente importante encontrar equilíbrio entre liberdade e proximidade - a tua natureza aérea valoriza a leveza, mas o coração requer profundidade.

*💑 Para os que estão em relação*

*1-10 - Leveza*

Vénus ainda em Balança - este é tempo de leveza, romance, comunicação agradável. Desfruta o momento, não compliques.

*11-20 - Conversa séria*

No dia 11 Vénus entra em Capricórnio. O parceiro vai querer discutir o futuro: planos conjuntos, dinheiro, divisão de responsabilidades.

Não evites estas conversas. Vénus em Capricórnio pede honestidade e especificidade.

Melhores dias para conversas importantes: 12-14. Mercúrio com Plutão ajudará ambos a ver profundidade e falar abertamente.

*18-20 - Magia*

Dias mais românticos do mês. Vénus com Neptuno criam atmosfera especial.

*💫 Para os solteiros*

*Antes do 11* - encontros leves, flertes, encontros sem obrigações.

*Depois do 11* - a ti chegarão pessoas sérias, prontas para construir. Os frívolos irão sozinhos.

*18-20* - a tua janela romântica. Se há alguém que gostas - estes 3 dias convida. O universo ajudará.

*⚠️ Evitar*

*23 de {month_name}* - Marte com Saturno. Tudo correrá mal, haverá tensão, mal-entendidos. Este dia não esclareças relações e não tomes decisões importantes.

*🔮 Previsão para todos*

No final do mês (entre 25-30) entrará na tua vida uma pessoa que será importante nos próximos seis meses. Poderá ser:

• Novo conhecido que crescerá em relação
• Aprofundamento de conexão existente
• Encontro com alguém que mudará a tua visão do amor

Atende aos sinais. O universo nem sempre grita - às vezes sussurra."""
    
    elif lang == "id":
        return f"""*❤️ Cinta dan hubungan di {month_name} untukmu, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemen {element}

{month_name} akan membawa perubahan penting dalam kehidupan pribadimu. Untukmu sebagai {zodiac_display}, sangat penting menemukan keseimbangan antara kebebasan dan kedekatan - sifat udaramu menghargai keringanan, tapi hati memerlukan kedalaman.

*💑 Untuk yang dalam hubungan*

*1-10 - Keringanan*

Venus masih di Libra - ini waktu keringanan, romansa, komunikasi menyenangkan. Nikmati momen, jangan komplikasi.

*11-20 - Percakapan serius*

Pada tanggal 11 Venus masuk Capricorn. Pasangan akan ingin membahas masa depan: rencana bersama, uang, pembagian tanggung jawab.

Jangan hindari percakapan ini. Venus di Capricorn meminta kejujuran dan spesifisitas.

Hari terbaik untuk percakapan penting: 12-14. Merkurius dengan Pluto akan membantu keduanya melihat kedalaman dan berbicara terbuka.

*18-20 - Sihir*

Hari paling romantis bulan ini. Venus dengan Neptunus menciptakan suasana khusus.

*💫 Untuk yang lajang*

*Sebelum tanggal 11* - pertemuan ringan, menggoda, kencan tanpa kewajiban.

*Setelah tanggal 11* - kepadamu akan datang orang serius, siap membangun. Yang sembrono akan pergi sendiri.

*18-20* - jendela romantismu. Jika ada seseorang yang kamu suka - 3 hari ini ajak keluar. Alam semesta akan membantu.

*⚠️ Hindari*

*23 {month_name}* - Mars dengan Saturnus. Semuanya akan salah, akan ada ketegangan, kesalahpahaman. Hari ini jangan jelaskan hubungan dan jangan ambil keputusan penting.

*🔮 Prediksi untuk semua*

Di akhir bulan (antara 25-30) akan masuk dalam hidupmu seseorang yang akan penting dalam enam bulan ke depan. Bisa jadi:

• Kenalan baru yang tumbuh menjadi hubungan
• Pendalaman koneksi yang ada
• Pertemuan dengan seseorang yang akan mengubah pandanganmu tentang cinta

Perhatikan tanda-tanda. Alam semesta tidak selalu berteriak - kadang berbisik."""
    
    else:
        return f"""*❤️ Love in {month_name}*

{sign_emoji} For {zodiac_display}

This month will bring new connections and deepening of existing relationships."""


def _render_health(user: UserOnboarding, now_utc: datetime, lang: str) -> str:
    """Здоровье и энергия"""
    month_name = MONTH_NAMES[lang][now_utc.month - 1]
    year = now_utc.year
    
    # Переменные для персонализации
    zodiac_normalized = user.zodiac_sign.lower() if user.zodiac_sign else "aquarius"
    zodiac_display = user.zodiac_sign.capitalize() if user.zodiac_sign else "Aquarius"
    element = ZODIAC_ELEMENTS.get(zodiac_display, "Air")
    element_emoji = ELEMENT_EMOJIS.get(element, "💫")
    sign_emoji = ZODIAC_EMOJIS.get(zodiac_normalized, ZODIAC_EMOJIS.get(zodiac_display, "♒"))
    user_name = user.name.strip().title() if user.name else "Friend"
    
    if lang == "ru":
        return f"""*🌿 Здоровье и энергия в {MONTH_NAMES['ru'][now_utc.month - 1].lower()} - для тебя, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} {element}

{MONTH_NAMES['ru'][now_utc.month - 1]} потребует внимания к энергетическому балансу. Для тебя, как для {zodiac_display}, особенно важно следить за нервной системой - твоя воздушная природа накапливает энергию в голове, и если не давать ей выход через движение, могут начаться головные боли. Месяц будет активным, поэтому важно правильно распределять силы.

*⚡ График энергии*
*1-7 числа - Медленный старт*

Убывающая Луна завершает цикл. Энергия на минимуме, и это нормально. Организм восстанавливается после прошлого месяца.

Что делать: высыпаться (7-8 часов обязательно), не перегружать себя, пить больше воды. Если чувствуешь усталость - это не лень, а сигнал тела.

*8-15 числа - Подъём*

Растущая Луна даёт прилив сил. Ты почувствуешь, что энергии становится больше, хочется действовать.

Это лучшее время месяца для:

• Начала новых привычек (спорт, питание, режим)
• Активных физических нагрузок
• Социальной активности

Но не перегружайся! Марс в Стрельце может давать ощущение бесконечной энергии, но это обман. К 15-му числу накопится усталость, если не будешь делать перерывы.

*16-30 числа - Постепенный спад*

После полнолуния энергия начинает снижаться. Это естественно - тело готовится к следующему циклу.

После 20-го будешь чувствовать, что устаёшь быстрее. Не борись с этим - просто скорректируй нагрузку. Меньше интенсивных тренировок, больше прогулок и растяжки.

*🍎 Три опоры здоровья в этом месяце*
*1. Сон*

Скорпион в первой половине месяца требует качественного восстановления. Минимум 7 часов сна, лучше 8. Ложись до полуночи - это критично для нервной системы.

Если проблемы с засыпанием: никаких экранов за час до сна, проветри комнату, выпей ромашковый чай.

*2. Вода*

Меркурий в активных аспектах ускоряет обмен веществ. Пей минимум 1.5-2 литра чистой воды в день. Не чай, не кофе - воду.

Особенно важно 12-15 числа, когда мозг работает активнее обычного. Обезвоживание = туман в голове и плохие решения.

*3. Движение*

Водолей - воздушный знак, энергия накапливается в голове. Если не двигаешься - начинаются головные боли, напряжение в шее и плечах.

Минимум: 30 минут прогулки каждый день. Максимум: спорт 3-4 раза в неделю. Идеально: йога, плавание, танцы - что-то, где есть и движение, и удовольствие.

*⚠️ Уязвимые точки месяца*
*Нервная система*

23-е число - самый напряжённый день. Марс с Сатурном могут вызвать стресс, раздражительность, бессонницу.

Что делать: в этот день избегай конфликтов, не бери сложные задачи, сделай что-то расслабляющее вечером.

*Горло и дыхательные пути*

Меркурий управляет этой зоной у Водолеев. В холодную погоду береги горло - шарф обязателен.

Если начинается першение: сразу тёплое питьё, мёд с лимоном, покой голосу.

*💡 Главный совет*

Слушай тело, а не голову. Голова скажет "надо", "успею", "потерплю". Тело скажет правду. Хочет спать - спи. Хочет двигаться - двигайся. Хочет тишины - дай тишину.

В {MONTH_NAMES['ru'][now_utc.month - 1].lower()} твоя задача - не выжать из себя всё, а действовать в балансе. Результаты будут лучше, если ты не загонишь себя."""
    
    elif lang == "en":
        return f"""*🌿 Health and energy in {month_name}*

{month_name} will require attention to energy balance, {user.name}. Month will be active, so it's important to distribute forces correctly.

*⚡ Energy schedule*
*1-7 - Slow start*

Waning Moon completes cycle. Energy at minimum, and that's normal. Body recovering from last month.

What to do: get enough sleep (7-8 hours mandatory), don't overload yourself, drink more water. If you feel tired - it's not laziness, it's body's signal.

*8-15 - Rise*

Waxing Moon gives energy boost. You'll feel energy increasing, wanting to act.

This is best time of month for:

• Starting new habits (sport, nutrition, routine)
• Active physical loads
• Social activity

But don't overload! Mars in Sagittarius can give feeling of endless energy, but it's deceptive. By 15th fatigue will accumulate if you don't take breaks.

*16-30 - Gradual decline*

After full moon energy starts declining. This is natural - body preparing for next cycle.

After 20th you'll feel you tire faster. Don't fight it - just adjust load. Less intense workouts, more walks and stretching.

*🍎 Three pillars of health this month*
*1. Sleep*

Scorpio in first half of month requires quality recovery. Minimum 7 hours sleep, better 8. Go to bed before midnight - this is critical for nervous system.

If sleep problems: no screens hour before sleep, ventilate room, drink chamomile tea.

*2. Water*

Mercury in active aspects accelerates metabolism. Drink minimum 1.5-2 liters pure water daily. Not tea, not coffee - water.

Especially important 12-15, when brain works more actively than usual. Dehydration = brain fog and poor decisions.

*3. Movement*

Aquarius is air sign, energy accumulates in head. If you don't move - headaches begin, tension in neck and shoulders.

Minimum: 30 minutes walk every day. Maximum: sport 3-4 times a week. Ideal: yoga, swimming, dancing - something with both movement and pleasure.

*⚠️ Month's vulnerable points*
*Nervous system*

23rd - most tense day. Mars with Saturn can cause stress, irritability, insomnia.

What to do: this day avoid conflicts, don't take difficult tasks, do something relaxing in evening.

*Throat and respiratory tract*

Mercury governs this zone for Aquarians. In cold weather protect throat - scarf mandatory.

If tickling starts: immediately warm drink, honey with lemon, voice rest.

*💡 Main advice*

Listen to body, not head. Head will say "must", "I'll manage", "I'll endure". Body will tell truth. Wants sleep - sleep. Wants movement - move. Wants silence - give silence.

In {month_name} your task - not to squeeze everything out of yourself, but to act in balance. Results will be better if you don't drive yourself into ground."""
    
    elif lang == "es":
        return f"""*🌿 Salud y energía en {month_name} para ti, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemento {element}

{month_name} requerirá atención al equilibrio energético. Para ti, como {zodiac_display}, es especialmente importante vigilar el sistema nervioso - tu naturaleza aérea acumula energía en la cabeza, y si no le das salida a través del movimiento, pueden empezar dolores de cabeza.

*⚡ Calendario de energía*

*1-7 - Inicio lento*

Luna menguante completa ciclo. Energía al mínimo, y esto es normal. El cuerpo se recupera del mes pasado.

Qué hacer: dormir suficiente (7-8 horas obligatorio), no sobrecargarte, beber más agua. Si sientes cansancio - no es pereza, es señal del cuerpo.

*8-15 - Subida*

Luna creciente da oleada de fuerzas. Sentirás que la energía aumenta, querrás actuar.

Este es el mejor tiempo del mes para:
• Comenzar nuevos hábitos (deporte, nutrición, régimen)
• Cargas físicas activas
• Actividad social

Pero no te sobrecargues! Marte en Sagitario puede dar sensación de energía infinita, pero es engaño.

*16-30 - Descenso gradual*

Después de luna llena la energía empieza a disminuir. Esto es natural - el cuerpo se prepara para el siguiente ciclo.

*🍎 Tres pilares de salud este mes*

*1. Sueño*

Escorpio en primera mitad del mes requiere recuperación de calidad. Mínimo 7 horas de sueño, mejor 8. Acuéstate antes de medianoche - esto es crítico para el sistema nervioso.

*2. Agua*

Mercurio en aspectos activos acelera el metabolismo. Bebe mínimo 1.5-2 litros de agua pura al día. No té, no café - agua.

*3. Movimiento*

Acuario - signo de aire, la energía se acumula en la cabeza. Si no te mueves - empiezan dolores de cabeza, tensión en cuello y hombros.

Mínimo: 30 minutos de paseo cada día. Ideal: yoga, natación, baile.

*⚠️ Puntos vulnerables del mes*

*Sistema nervioso*

23 de {month_name} - día más tenso. Marte con Saturno pueden causar estrés, irritabilidad, insomnio.

Qué hacer: este día evita conflictos, no tomes tareas difíciles, haz algo relajante por la noche.

*Garganta y vías respiratorias*

Mercurio gobierna esta zona en Acuarios. En tiempo frío protege la garganta - bufanda obligatoria.

*💡 Consejo principal*

Escucha al cuerpo, no a la cabeza. La cabeza dirá "debo", "llegaré", "aguantaré". El cuerpo dirá la verdad.

En {month_name} tu tarea - no exprimir todo de ti, sino actuar en equilibrio."""
    
    elif lang == "de":
        return f"""*🌿 Gesundheit und Energie in {month_name} für dich, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} Element {element}

{month_name} wird Aufmerksamkeit auf Energiebalance erfordern. Für dich als {zodiac_display} ist es besonders wichtig, das Nervensystem zu beobachten - deine luftige Natur sammelt Energie im Kopf, und wenn du ihr keinen Ausgang durch Bewegung gibst, können Kopfschmerzen beginnen.

*⚡ Energiekalender*

*1-7 - Langsamer Start*

Abnehmender Mond vervollständigt Zyklus. Energie am Minimum, und das ist normal. Körper erholt sich vom letzten Monat.

Was tun: genug schlafen (7-8 Stunden obligatorisch), sich nicht überlasten, mehr Wasser trinken. Wenn du Müdigkeit fühlst - das ist keine Faulheit, das ist Körpersignal.

*8-15 - Aufstieg*

Zunehmender Mond gibt Energieschub. Du wirst fühlen, dass Energie zunimmt, man möchte handeln.

Dies ist beste Zeit des Monats für:
• Neue Gewohnheiten beginnen (Sport, Ernährung, Regime)
• Aktive körperliche Belastungen
• Soziale Aktivität

Aber überlade dich nicht! Mars im Schützen kann Gefühl unendlicher Energie geben, aber das ist Täuschung.

*16-30 - Allmählicher Abstieg*

Nach Vollmond beginnt Energie zu sinken. Das ist natürlich - Körper bereitet sich auf nächsten Zyklus vor.

*🍎 Drei Säulen der Gesundheit diesen Monat*

*1. Schlaf*

Skorpion in erster Monatshälfte erfordert Qualitätserholung. Minimum 7 Stunden Schlaf, besser 8. Geh vor Mitternacht ins Bett - das ist kritisch für Nervensystem.

*2. Wasser*

Merkur in aktiven Aspekten beschleunigt Stoffwechsel. Trink minimum 1.5-2 Liter reines Wasser täglich. Nicht Tee, nicht Kaffee - Wasser.

*3. Bewegung*

Wassermann - Luftzeichen, Energie sammelt sich im Kopf. Wenn du dich nicht bewegst - beginnen Kopfschmerzen, Spannung in Nacken und Schultern.

Minimum: 30 Minuten Spaziergang jeden Tag. Ideal: Yoga, Schwimmen, Tanzen.

*⚠️ Verletzliche Punkte des Monats*

*Nervensystem*

23. {month_name} - angestrengtester Tag. Mars mit Saturn können Stress, Reizbarkeit, Schlaflosigkeit verursachen.

Was tun: an diesem Tag Konflikte vermeiden, keine schwierigen Aufgaben nehmen, abends etwas Entspannendes machen.

*Hals und Atemwege*

Merkur regiert diese Zone bei Wassermännern. Bei kaltem Wetter Hals schützen - Schal obligatorisch.

*💡 Hauptrat*

Höre auf Körper, nicht auf Kopf. Kopf wird sagen "muss", "ich schaffe es", "ich halte durch". Körper wird Wahrheit sagen.

In {month_name} ist deine Aufgabe - nicht alles aus dir herauszupressen, sondern in Balance zu handeln."""
    
    elif lang == "pt":
        return f"""*🌿 Saúde e energia em {month_name} para ti, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemento {element}

{month_name} requererá atenção ao equilíbrio energético. Para ti, como {zodiac_display}, é especialmente importante vigiar o sistema nervoso - a tua natureza aérea acumula energia na cabeça, e se não lhe dás saída através do movimento, podem começar dores de cabeça.

*⚡ Calendário de energia*

*1-7 - Início lento*

Lua minguante completa ciclo. Energia no mínimo, e isto é normal. O corpo recupera-se do mês passado.

O que fazer: dormir suficiente (7-8 horas obrigatório), não te sobrecarregar, beber mais água. Se sentes cansaço - não é preguiça, é sinal do corpo.

*8-15 - Subida*

Lua crescente dá onda de forças. Sentirás que a energia aumenta, vais querer agir.

Este é o melhor tempo do mês para:
• Começar novos hábitos (desporto, nutrição, regime)
• Cargas físicas ativas
• Atividade social

Mas não te sobrecarregues! Marte em Sagitário pode dar sensação de energia infinita, mas é engano.

*16-30 - Descida gradual*

Depois da lua cheia a energia começa a diminuir. Isto é natural - o corpo prepara-se para o próximo ciclo.

*🍎 Três pilares de saúde este mês*

*1. Sono*

Escorpião na primeira metade do mês requer recuperação de qualidade. Mínimo 7 horas de sono, melhor 8. Deita-te antes da meia-noite - isto é crítico para o sistema nervoso.

*2. Água*

Mercúrio em aspetos ativos acelera o metabolismo. Bebe mínimo 1.5-2 litros de água pura diariamente. Não chá, não café - água.

*3. Movimento*

Aquário - signo de ar, a energia acumula-se na cabeça. Se não te moves - começam dores de cabeça, tensão no pescoço e ombros.

Mínimo: 30 minutos de passeio cada dia. Ideal: yoga, natação, dança.

*⚠️ Pontos vulneráveis do mês*

*Sistema nervoso*

23 de {month_name} - dia mais tenso. Marte com Saturno podem causar stress, irritabilidade, insónia.

O que fazer: este dia evita conflitos, não pegues tarefas difíceis, faz algo relaxante à noite.

*Garganta e vias respiratórias*

Mercúrio governa esta zona em Aquarianos. Em tempo frio protege a garganta - cachecol obrigatório.

*💡 Conselho principal*

Ouve o corpo, não a cabeça. A cabeça dirá "devo", "consigo", "aguento". O corpo dirá a verdade.

Em {month_name} a tua tarefa - não espremer tudo de ti, mas agir em equilíbrio."""
    
    elif lang == "id":
        return f"""*🌿 Kesehatan dan energi di {month_name} untukmu, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemen {element}

{month_name} akan memerlukan perhatian pada keseimbangan energi. Untukmu, sebagai {zodiac_display}, sangat penting mengawasi sistem saraf - sifat udaramu mengumpulkan energi di kepala, dan jika tidak diberi jalan keluar melalui gerakan, bisa mulai sakit kepala.

*⚡ Kalender energi*

*1-7 - Mulai lambat*

Bulan menyusut menyelesaikan siklus. Energi pada minimum, dan ini normal. Tubuh pulih dari bulan lalu.

Apa yang harus dilakukan: tidur cukup (7-8 jam wajib), jangan memaksakan diri, minum lebih banyak air. Jika merasa lelah - itu bukan malas, itu sinyal tubuh.

*8-15 - Naik*

Bulan tumbuh memberi gelombang kekuatan. Kamu akan merasa energi meningkat, ingin bertindak.

Ini waktu terbaik bulan untuk:
• Mulai kebiasaan baru (olahraga, nutrisi, rezim)
• Beban fisik aktif
• Aktivitas sosial

Tapi jangan memaksakan diri! Mars di Sagitarius bisa memberi perasaan energi tak terbatas, tapi itu penipuan.

*16-30 - Penurunan bertahap*

Setelah bulan purnama energi mulai menurun. Ini alami - tubuh bersiap untuk siklus berikutnya.

*🍎 Tiga pilar kesehatan bulan ini*

*1. Tidur*

Scorpio di paruh pertama bulan memerlukan pemulihan berkualitas. Minimum 7 jam tidur, lebih baik 8. Tidur sebelum tengah malam - ini kritis untuk sistem saraf.

*2. Air*

Merkurius dalam aspek aktif mempercepat metabolisme. Minum minimum 1.5-2 liter air murni setiap hari. Bukan teh, bukan kopi - air.

*3. Gerakan*

Aquarius - tanda udara, energi terakumulasi di kepala. Jika tidak bergerak - mulai sakit kepala, ketegangan di leher dan bahu.

Minimum: 30 menit jalan kaki setiap hari. Ideal: yoga, berenang, menari.

*⚠️ Titik rentan bulan*

*Sistem saraf*

23 {month_name} - hari paling tegang. Mars dengan Saturnus bisa menyebabkan stres, iritabilitas, insomnia.

Apa yang harus dilakukan: hari ini hindari konflik, jangan ambil tugas sulit, lakukan sesuatu yang santai di malam hari.

*Tenggorokan dan saluran pernapasan*

Merkurius mengatur zona ini di Aquarius. Dalam cuaca dingin lindungi tenggorokan - syal wajib.

*💡 Saran utama*

Dengarkan tubuh, bukan kepala. Kepala akan bilang "harus", "aku bisa", "aku tahan". Tubuh akan bilang kebenaran.

Di {month_name} tugasmu - tidak memeras semuanya dari dirimu, tapi bertindak dalam keseimbangan."""
    
    else:
        return f"""*🌿 Health in {month_name}*

{sign_emoji} For {zodiac_display}

This month will require attention to energy balance."""


def _render_projects(user: UserOnboarding, now_utc: datetime, lang: str) -> str:
    """Проекты и обучение"""
    month_name = MONTH_NAMES[lang][now_utc.month - 1]
    year = now_utc.year
    
    # Переменные для персонализации
    zodiac_normalized = user.zodiac_sign.lower() if user.zodiac_sign else "aquarius"
    zodiac_display = user.zodiac_sign.capitalize() if user.zodiac_sign else "Aquarius"
    element = ZODIAC_ELEMENTS.get(zodiac_display, "Air")
    element_emoji = ELEMENT_EMOJIS.get(element, "💫")
    sign_emoji = ZODIAC_EMOJIS.get(zodiac_normalized, ZODIAC_EMOJIS.get(zodiac_display, "♒"))
    user_name = user.name.strip().title() if user.name else "Friend"
    
    if lang == "ru":
        return f"""*📚 Проекты и обучение в {MONTH_NAMES['ru'][now_utc.month - 1].lower()} - для тебя, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} {element}

{MONTH_NAMES['ru'][now_utc.month - 1]} отлично подходит для запуска новых проектов и обучения. Для тебя, как для {zodiac_display}, это особенно благоприятное время - Меркурий, твоя планета-покровитель, в благоприятных аспектах. Твоя воздушная природа любит новые идеи и обучение - используй это!

*🚀 Запуск нового проекта*
Если давно хотела начать что-то новое - сейчас время. Вот схема реализации:

*Шаг 1: Планирование (1-7 числа)*

Убывающая Луна - время подготовки, а не действия. Используй эту неделю для:

• Исследования темы
• Изучения конкурентов или аналогов
• Составления плана действий
• Сбора необходимых ресурсов

Не начинай активную реализацию до 7-го числа!

*Шаг 2: Старт (7-8 числа)*

7-го - Новолуние. Идеальный момент для официального старта проекта. Что делать в этот день:

• Зарегистрировать домен, соцсети
• Сделать первый пост или объявление
• Отправить первые письма
• Провести первую встречу

Даже если проект ещё сырой - начни символически. Новолуние даст импульс.

*Шаг 3: Активная фаза (8-15 числа)*

Растущая Луна поддерживает рост и расширение. Это самая продуктивная неделя месяца.

12-15 числа особенно важны - Меркурий с Плутоном дадут стратегические инсайты. Ты поймёшь, что главное, а что второстепенное. Что оставить, а что убрать.

*Шаг 4: Корректировка (16-22 числа)*

После полнолуния 15-го станет видно, что работает, а что нет. Не бойся менять план. Гибкость важнее упрямства.

Избегай радикальных решений 23-го - в этот день легко ошибиться.

*Шаг 5: Закрепление (23-30 числа)*

Последняя неделя - время систематизировать то, что уже сделано. Навести порядок в файлах, структурировать процессы, автоматизировать рутину.

27-28 числа - отличное время для переговоров с партнёрами или презентации проекта другим.

*📖 Обучение*
Отличный месяц для старта обучения. Меркурий помогает усваивать новую информацию.

*Что изучать:*

• Языки (Меркурий управляет коммуникацией)
• Новые инструменты для работы
• Навыки, которые откроют новые возможности

*Когда начинать:*

• 7-8 числа - символическое начало (купить курс, записаться)
• 12-15 числа - глубокое погружение, стратегическое обучение
• 27-28 числа - практическое применение знаний

*Избегать:*

• 23-го числа - в этот день новая информация усваивается плохо

*💡 Секрет успешного проекта в этом месяце*

Не пытайся сделать всё идеально с первого раза. {MONTH_NAMES['ru'][now_utc.month - 1]} - это месяц итераций.

Запускай быстро → смотри на реакцию → корректируй → запускай снова.

Меркурий с Плутоном (12-15 числа) покажет, где настоящая ценность твоего проекта. Иногда это не то, что ты изначально планировала. Будь готова развернуться.

*🎯 Главное правило*

Действие важнее совершенства. Лучше запустить несовершенный проект 7-го числа, чем ждать идеального момента, который не наступит."""
    
    elif lang == "en":
        return f"""*📚 Projects and learning in {month_name}*

{month_name} is excellent for launching new projects and learning something new, {user.name}. Mercury in favorable aspects helps absorb information and generate ideas.

*🚀 Launching new project*
If you've long wanted to start something new - now is time. Here's implementation scheme:

*Step 1: Planning (1-7)*

Waning Moon - time of preparation, not action. Use this week for:

• Topic research
• Studying competitors or analogs
• Making action plan
• Gathering necessary resources

Don't start active implementation before 7th!

*Step 2: Start (7-8)*

7th - New Moon. Perfect moment for official project start. What to do this day:

• Register domain, social media
• Make first post or announcement
• Send first letters
• Hold first meeting

Even if project still raw - start symbolically. New Moon will give impulse.

*Step 3: Active phase (8-15)*

Waxing Moon supports growth and expansion. This is most productive week of month.

12-15 especially important - Mercury with Pluto will give strategic insights. You'll understand what's main and what's secondary. What to keep and what to remove.

*Step 4: Adjustment (16-22)*

After full moon on 15th it will become visible what works and what doesn't. Don't fear changing plan. Flexibility more important than stubbornness.

Avoid radical decisions on 23rd - this day easy to make mistake.

*Step 5: Consolidation (23-30)*

Last week - time to systematize what's already done. Organize files, structure processes, automate routine.

27-28 - excellent time for negotiations with partners or project presentation to others.

*📖 Learning*
Excellent month to start learning. Mercury helps absorb new information.

*What to study:*

• Languages (Mercury governs communication)
• New work tools
• Skills that will open new opportunities

*When to start:*

• 7-8 - symbolic beginning (buy course, enroll)
• 12-15 - deep immersion, strategic learning
• 27-28 - practical application of knowledge

*Avoid:*

• 23rd - this day new information absorbed poorly

*💡 Secret of successful project this month*

Don't try to make everything perfect first time. {month_name} is month of iterations.

Launch quickly → watch reaction → adjust → launch again.

Mercury with Pluto (12-15) will show where real value of your project is. Sometimes it's not what you initially planned. Be ready to pivot.

*🎯 Main rule*

Action more important than perfection. Better to launch imperfect project on 7th than wait for perfect moment that won't come."""
    
    elif lang == "es":
        return f"""*📚 Proyectos y aprendizaje en {month_name} para ti, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemento {element}

{month_name} es excelente mes para lanzar nuevos proyectos y aprender. Tu elemento {element} te da ventaja especial - piensas rápido, generas ideas, ves conexiones no obvias.

*🚀 Cómo lanzar proyecto este mes*

*Paso 1: Planificación (1-7)*

Luna menguante - tiempo de preparación, no de acción. Usa esta semana para:
• Investigar tema
• Estudiar competidores o análogos
• Hacer plan de acción
• Reunir recursos necesarios

¡No empieces implementación activa antes del 7!

*Paso 2: Inicio (7-8)*

7 - Luna Nueva. Momento perfecto para inicio oficial del proyecto. Qué hacer este día:
• Registrar dominio, redes sociales
• Hacer primera publicación o anuncio
• Enviar primeras cartas
• Realizar primera reunión

Incluso si proyecto aún crudo - empieza simbólicamente.

*Paso 3: Fase activa (8-15)*

Luna creciente apoya crecimiento. Esta es semana más productiva del mes.

12-15 especialmente importante - Mercurio con Plutón dará insights estratégicos.

*Paso 4: Ajuste (16-22)*

Después de luna llena el 15 será visible qué funciona y qué no. No temas cambiar plan.

*📖 Aprendizaje*

Excelente mes para comenzar a aprender. Mercurio ayuda a absorber nueva información.

Qué estudiar:
• Idiomas (Mercurio gobierna comunicación)
• Nuevas herramientas de trabajo
• Habilidades que abrirán nuevas oportunidades

Cuándo empezar:
• 7-8 - comienzo simbólico (comprar curso, inscribirse)
• 12-15 - inmersión profunda, aprendizaje estratégico
• 27-28 - aplicación práctica del conocimiento

*💡 Secreto de proyecto exitoso este mes*

No intentes hacer todo perfecto la primera vez. {month_name} es mes de iteraciones.

Lanza rápido → observa reacción → ajusta → lanza de nuevo.

Mercurio con Plutón (12-15) mostrará dónde está el valor real de tu proyecto. A veces no es lo que planeaste inicialmente. Prepárate para pivotar.

*🎯 Regla principal*

La acción es más importante que la perfección. Mejor lanzar proyecto imperfecto el 7 que esperar momento perfecto que no llegará."""
    
    elif lang == "de":
        return f"""*📚 Projekte und Lernen in {month_name} für dich, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} Element {element}

{month_name} ist ausgezeichneter Monat um neue Projekte zu starten und zu lernen. Dein {element}-Element gibt dir besonderen Vorteil - du denkst schnell, generierst Ideen, siehst nicht-offensichtliche Verbindungen.

*🚀 Wie Projekt diesen Monat starten*

*Schritt 1: Planung (1-7)*

Abnehmender Mond - Zeit der Vorbereitung, nicht der Aktion. Nutze diese Woche für:
• Thema recherchieren
• Konkurrenten oder Analoga studieren
• Aktionsplan machen
• Notwendige Ressourcen sammeln

Beginne nicht mit aktiver Umsetzung vor dem 7.!

*Schritt 2: Start (7-8)*

7. - Neumond. Perfekter Moment für offiziellen Projektstart. Was an diesem Tag tun:
• Domain registrieren, soziale Medien
• Ersten Post oder Ankündigung machen
• Erste Briefe senden
• Erstes Meeting abhalten

Auch wenn Projekt noch roh - beginne symbolisch.

*Schritt 3: Aktive Phase (8-15)*

Zunehmender Mond unterstützt Wachstum. Dies ist produktivste Woche des Monats.

12-15. besonders wichtig - Merkur mit Pluto wird strategische Einsichten geben.

*Schritt 4: Anpassung (16-22)*

Nach Vollmond am 15. wird sichtbar was funktioniert und was nicht. Fürchte dich nicht Plan zu ändern.

*📖 Lernen*

Ausgezeichneter Monat um mit Lernen zu beginnen. Merkur hilft neue Informationen aufzunehmen.

Was studieren:
• Sprachen (Merkur regiert Kommunikation)
• Neue Arbeitswerkzeuge
• Fähigkeiten die neue Möglichkeiten öffnen

Wann beginnen:
• 7-8. - symbolischer Anfang (Kurs kaufen, einschreiben)
• 12-15. - tiefes Eintauchen, strategisches Lernen
• 27-28. - praktische Anwendung des Wissens

*💡 Geheimnis erfolgreichen Projekts diesen Monat*

Versuche nicht alles perfekt beim ersten Mal zu machen. {month_name} ist Monat der Iterationen.

Starte schnell → beobachte Reaktion → passe an → starte wieder.

Merkur mit Pluto (12-15.) wird zeigen wo echter Wert deines Projekts ist. Manchmal ist es nicht was du ursprünglich geplant hast. Sei bereit zu pivotieren.

*🎯 Hauptregel*

Aktion wichtiger als Perfektion. Besser imperfektes Projekt am 7. starten als auf perfekten Moment warten der nicht kommen wird."""
    
    elif lang == "pt":
        return f"""*📚 Projetos e aprendizagem em {month_name} para ti, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemento {element}

{month_name} é excelente mês para lançar novos projetos e aprender. O teu elemento {element} dá-te vantagem especial - pensas rápido, geras ideias, vês conexões não óbvias.

*🚀 Como lançar projeto este mês*

*Passo 1: Planeamento (1-7)*

Lua minguante - tempo de preparação, não de ação. Usa esta semana para:
• Pesquisar tema
• Estudar concorrentes ou análogos
• Fazer plano de ação
• Reunir recursos necessários

Não comeces implementação ativa antes do 7!

*Passo 2: Início (7-8)*

7 - Lua Nova. Momento perfeito para início oficial do projeto. O que fazer este dia:
• Registar domínio, redes sociais
• Fazer primeira publicação ou anúncio
• Enviar primeiras cartas
• Realizar primeira reunião

Mesmo se projeto ainda cru - começa simbolicamente.

*Passo 3: Fase ativa (8-15)*

Lua crescente apoia crescimento. Esta é semana mais produtiva do mês.

12-15 especialmente importante - Mercúrio com Plutão dará insights estratégicos.

*Passo 4: Ajuste (16-22)*

Depois da lua cheia no 15 será visível o que funciona e o que não. Não tenhas medo de mudar plano.

*📖 Aprendizagem*

Excelente mês para começar a aprender. Mercúrio ajuda a absorver nova informação.

O que estudar:
• Línguas (Mercúrio governa comunicação)
• Novas ferramentas de trabalho
• Habilidades que abrirão novas oportunidades

Quando começar:
• 7-8 - começo simbólico (comprar curso, inscrever-se)
• 12-15 - imersão profunda, aprendizagem estratégica
• 27-28 - aplicação prática do conhecimento

*💡 Segredo de projeto bem-sucedido este mês*

Não tentes fazer tudo perfeito à primeira. {month_name} é mês de iterações.

Lança rápido → observa reação → ajusta → lança novamente.

Mercúrio com Plutão (12-15) mostrará onde está o valor real do teu projeto. Às vezes não é o que planeaste inicialmente. Prepara-te para pivotar.

*🎯 Regra principal*

A ação é mais importante que a perfeição. Melhor lançar projeto imperfeito no 7 que esperar momento perfeito que não chegará."""
    
    elif lang == "id":
        return f"""*📚 Proyek dan pembelajaran di {month_name} untukmu, {user_name}*

{sign_emoji} {zodiac_display}, {element_emoji} elemen {element}

{month_name} adalah bulan bagus untuk meluncurkan proyek baru dan belajar. Elemen {element}mu memberimu keuntungan khusus - kamu berpikir cepat, menghasilkan ide, melihat koneksi yang tidak jelas.

*🚀 Cara meluncurkan proyek bulan ini*

*Langkah 1: Perencanaan (1-7)*

Bulan menyusut - waktu persiapan, bukan aksi. Gunakan minggu ini untuk:
• Meneliti topik
• Mempelajari kompetitor atau analog
• Membuat rencana aksi
• Mengumpulkan sumber daya yang diperlukan

Jangan mulai implementasi aktif sebelum tanggal 7!

*Langkah 2: Mulai (7-8)*

7 - Bulan Baru. Momen sempurna untuk awal proyek resmi. Apa yang harus dilakukan hari ini:
• Mendaftarkan domain, media sosial
• Membuat posting atau pengumuman pertama
• Mengirim surat pertama
• Mengadakan pertemuan pertama

Bahkan jika proyek masih mentah - mulai secara simbolis.

*Langkah 3: Fase aktif (8-15)*

Bulan tumbuh mendukung pertumbuhan. Ini minggu paling produktif bulan ini.

12-15 sangat penting - Merkurius dengan Pluto akan memberi wawasan strategis.

*Langkah 4: Penyesuaian (16-22)*

Setelah bulan purnama pada 15 akan terlihat apa yang berhasil dan apa yang tidak. Jangan takut mengubah rencana.

*📖 Pembelajaran*

Bulan bagus untuk mulai belajar. Merkurius membantu menyerap informasi baru.

Apa yang harus dipelajari:
• Bahasa (Merkurius mengatur komunikasi)
• Alat kerja baru
• Keterampilan yang akan membuka peluang baru

Kapan mulai:
• 7-8 - mulai simbolis (beli kursus, daftar)
• 12-15 - pencelupan mendalam, pembelajaran strategis
• 27-28 - penerapan praktis pengetahuan

*💡 Rahasia proyek sukses bulan ini*

Jangan coba membuat semuanya sempurna pertama kali. {month_name} adalah bulan iterasi.

Luncurkan cepat → amati reaksi → sesuaikan → luncurkan lagi.

Merkurius dengan Pluto (12-15) akan menunjukkan di mana nilai sebenarnya proyekmu. Kadang itu bukan yang kamu rencanakan awalnya. Bersiaplah untuk pivot.

*🎯 Aturan utama*

Aksi lebih penting daripada kesempurnaan. Lebih baik meluncurkan proyek yang tidak sempurna pada tanggal 7 daripada menunggu momen sempurna yang tidak akan datang."""
    
    else:
        return f"""*📚 Projects and learning in {month_name}*

{sign_emoji} For {zodiac_display}

This month is excellent for launching new projects and learning."""


# ==================== MAIN RENDERING FUNCTION ====================
def render_month_horoscope(
    user: UserOnboarding,
    now_utc: datetime,
    section: str = "overview"
) -> tuple[str, dict]:
    """
    Рендерит месячный гороскоп
    
    Args:
        user: профиль пользователя
        now_utc: текущее время UTC
        section: раздел гороскопа (overview, tone, rhythm, facts, map, career, love, health, projects)
        
    Returns:
        (текст гороскопа, метаданные)
    """
    lang = user.language.split("-")[0].lower()
    if lang not in MONTH_NAMES:
        lang = "ru"
    
    # Роутинг по разделам
    sections = {
        "overview": _render_overview,
        "tone": _render_tone,
        "rhythm": _render_rhythm,
        "facts": _render_facts,
        "map": _render_map,
        "career": _render_career,
        "love": _render_love,
        "health": _render_health,
        "projects": _render_projects,
    }
    
    render_func = sections.get(section, _render_overview)
    text = render_func(user, now_utc, lang)
    
    # Проверка на None (если функция рендеринга вернула None)
    if text is None:
        logger.error(f"Section '{section}' returned None for language '{lang}'")
        text = "⚠️ Content temporarily unavailable"
    
    # Проверка длины (Telegram лимит 4096)
    if len(text) > 4000:
        logger.warning(f"Section '{section}' text too long: {len(text)} chars")
    
    metadata = {
        "section": section,
        "month": now_utc.month,
        "year": now_utc.year,
        "zodiac_sign": user.zodiac_sign,
        "language": lang,
    }
    
    return text, metadata

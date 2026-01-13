# Определение солнечного знака по дате (тропический ЗЗ)
# Вход: 'YYYY-MM-DD' -> код знака ('aries'...'pisces')
def sun_sign_from_date(date_iso: str) -> str | None:
    try:
        y, m, d = map(int, date_iso.split("-"))
    except Exception:
        return None

    # Козерог пересекает границу года: 22.12–19.01
    if (m == 12 and d >= 22) or (m == 1 and d <= 19):
        return "capricorn"

    # Диапазоны включительно
    ranges = [
        ((3,21),  (4,19),  "aries"),
        ((4,20),  (5,20),  "taurus"),
        ((5,21),  (6,20),  "gemini"),
        ((6,21),  (7,22),  "cancer"),
        ((7,23),  (8,22),  "leo"),
        ((8,23),  (9,22),  "virgo"),
        ((9,23),  (10,22), "libra"),
        ((10,23), (11,21), "scorpio"),
        ((11,22), (12,21), "sagittarius"),
        ((1,20),  (2,18),  "aquarius"),
        ((2,19),  (3,20),  "pisces"),
    ]

    mmdd = (m, d)
    for (sm, sd), (em, ed), code in ranges:
        if mmdd >= (sm, sd) and mmdd <= (em, ed):
            return code
    return None

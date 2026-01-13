from dataclasses import dataclass
from typing import Optional, Tuple
from datetime import datetime
from zoneinfo import ZoneInfo

import aiohttp
import swisseph as swe

SIGNS = [
    "aries","taurus","gemini","cancer","leo","virgo",
    "libra","scorpio","sagittarius","capricorn","aquarius","pisces"
]

def sign_from_longitude(lon: float) -> str:
    lon = lon % 360.0
    return SIGNS[int(lon // 30)]

@dataclass
class BirthData:
    date_iso: str          # YYYY-MM-DD
    time_hhmm: str         # HH:MM local time
    city: str              # free text
    lat: Optional[float] = None
    lon: Optional[float] = None
    tzname: Optional[str] = None

@dataclass
class ChartBrief:
    sun_sign: Optional[str]
    moon_sign: Optional[str]
    asc_sign: Optional[str]
    venus_sign: Optional[str]
    venus_strong: Optional[bool]

async def _fetch_json(url: str, params: dict) -> Optional[dict]:
    headers = {"User-Agent": "true-astro-bot/1.0"}
    try:
        async with aiohttp.ClientSession(headers=headers) as s:
            async with s.get(url, params=params, timeout=12) as r:
                if r.status != 200:
                    return None
                return await r.json()
    except Exception:
        return None

async def geocode_city(city_query: str) -> Tuple[Optional[float], Optional[float], Optional[str]]:
    """Geo: Nominatim -> (lat, lon) and Timezone via timeapi.io"""
    if not city_query:
        return None, None, None
    j = await _fetch_json(
        "https://nominatim.openstreetmap.org/search",
        {"format":"json","q":city_query,"limit":1}
    )
    if not j:
        return None, None, None
    lat = float(j[0]["lat"]); lon = float(j[0]["lon"])

    tzname = None
    tzj = await _fetch_json(
        "https://timeapi.io/api/TimeZone/coordinate",
        {"latitude":lat, "longitude":lon}
    )
    if tzj and isinstance(tzj, dict):
        tzname = tzj.get("timeZone")

    return lat, lon, tzname

def _to_jdut1(date_iso: str, hhmm: str, tzname: Optional[str]) -> float:
    y, m, d = map(int, date_iso.split("-"))
    hh, mm = map(int, (hhmm or "12:00").split(":"))
    # локальное -> UTC
    if tzname:
        dt_local = datetime(y, m, d, hh, mm, tzinfo=ZoneInfo(tzname))
        dt_utc = dt_local.astimezone(ZoneInfo("UTC"))
    else:
        dt_utc = datetime(y, m, d, hh, mm)  # трактуем как уже UTC (хуже, чем с TZ)
    return swe.julday(dt_utc.year, dt_utc.month, dt_utc.day, dt_utc.hour + dt_utc.minute/60)

def _venus_dignity(sign: Optional[str]) -> Optional[bool]:
    return sign in ("taurus","libra","pisces") if sign else None

async def build_chart(b: BirthData) -> Optional[ChartBrief]:
    # дополним гео/таймзону при необходимости
    lat, lon, tz = b.lat, b.lon, b.tzname
    if lat is None or lon is None or not tz:
        lat2, lon2, tz2 = await geocode_city(b.city)
        lat = lat if lat is not None else lat2
        lon = lon if lon is not None else lon2
        tz = tz or tz2

    if not b.date_iso:
        return None

    try:
        jdut1 = _to_jdut1(b.date_iso, b.time_hhmm or "12:00", tz)

        # Планеты
        sun_lon  = swe.calc_ut(jdut1, swe.SUN)[0][0]
        moon_lon = swe.calc_ut(jdut1, swe.MOON)[0][0]
        ven_lon  = swe.calc_ut(jdut1, swe.VENUS)[0][0]

        sun_sign   = sign_from_longitude(sun_lon)
        moon_sign  = sign_from_longitude(moon_lon)
        venus_sign = sign_from_longitude(ven_lon)

        # Асцендент (нужны широта/долгота + время)
        if lat is not None and lon is not None and b.time_hhmm:
            _, ascmc = swe.houses(jdut1, lat, lon)
            asc_lon = ascmc[0]
            asc_sign = sign_from_longitude(asc_lon)
        else:
            asc_sign = None

        return ChartBrief(
            sun_sign=sun_sign,
            moon_sign=moon_sign,
            asc_sign=asc_sign,
            venus_sign=venus_sign,
            venus_strong=_venus_dignity(venus_sign)
        )
    except Exception:
        return None

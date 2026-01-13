import logging
from zoneinfo import ZoneInfo
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from .db import get_user, get_users_with_delivery
from .astro_profile import build_cosmic_portrait
from .astro_calc import BirthData, build_chart
from .horo_engine import render_daily

log = logging.getLogger(__name__)
_scheduler = None
_bot = None

def _parse_hhmm(s: str):
    try:
        hh, mm = s.split(":")
        return max(0, min(23, int(hh))), max(0, min(59, int(mm)))
    except Exception:
        return 9, 0  # 09:00 по умолчанию

async def _deliver_one(user_id: int):
    user = await get_user(user_id)
    if not user:
        return
    lang = user.get("language") or "ru"

    b = BirthData(
        date_iso=user.get("birth_date") or "",
        time_hhmm=user.get("birth_time_exact") or "",
        city=user.get("birth_city") or "",
        lat=user.get("birth_lat"),
        lon=user.get("birth_lon"),
        tzname=user.get("birth_tz"),
    )
    chart = None
    try:
        chart = await build_chart(b)
    except Exception as e:
        log.warning("build_chart failed for %s: %s", user_id, e)

    text = render_daily(user, lang, chart)
    try:
        await _bot.send_message(user_id, text)
    except Exception as e:
        log.warning("send_message failed to %s: %s", user_id, e)

def _user_tzinfo(user: dict):
    tz = user.get("user_tz") or user.get("birth_tz") or "UTC"
    try:
        return ZoneInfo(tz)
    except Exception:
        return ZoneInfo("UTC")

def _job_id(user_id: int) -> str:
    return f"daily::{user_id}"

def init_scheduler(bot):
    global _scheduler, _bot
    _bot = bot
    if _scheduler is None:
        _scheduler = AsyncIOScheduler(timezone=ZoneInfo("UTC"))
        _scheduler.start()
    return _scheduler

async def schedule_for_user(user_id: int):
    if _scheduler is None:
        return
    user = await get_user(user_id)
    jobid = _job_id(user_id)

    if not user or not user.get("delivery_time"):
        job = _scheduler.get_job(jobid)
        if job:
            job.remove()
        return

    hh, mm = _parse_hhmm(user["delivery_time"])
    tzinfo = _user_tzinfo(user)
    trigger = CronTrigger(hour=hh, minute=mm, timezone=tzinfo)

    if _scheduler.get_job(jobid):
        _scheduler.reschedule_job(jobid, trigger=trigger)
        _scheduler.modify_job(jobid, func=_deliver_one, args=[user_id])
    else:
        _scheduler.add_job(_deliver_one, trigger=trigger, args=[user_id], id=jobid, replace_existing=True)

async def schedule_all_users():
    if _scheduler is None:
        return
    rows = await get_users_with_delivery()
    for r in rows:
        try:
            await schedule_for_user(r["tg_user_id"])
        except Exception as e:
            log.warning("schedule_for_user failed %s: %s", r["tg_user_id"], e)

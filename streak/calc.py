"""Calendar-day streak maths. No Streamlit import, no network, no clock access (callers pass 'today' and instants)."""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone, tzinfo

try:  # zoneinfo needs system tz data; if missing we fall back to a fixed IST offset
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None  # type: ignore[assignment]

FALLBACK_TZ_NAME = "Asia/Kolkata"
MAX_DAYS = 400                       # most recent active dates kept (browser storage and session)
WEEKDAY_LABELS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")   # fixed English labels; Monday starts the week

COMPLETED, TODAY_ACTIVE, TODAY_INACTIVE, MISSED, FUTURE = "completed", "today_active", "today_inactive", "missed", "future"
STATUS_LABELS = {COMPLETED: "Active day", TODAY_ACTIVE: "Today: done", TODAY_INACTIVE: "Today: not yet",
                 MISSED: "Missed", FUTURE: "Upcoming"}

_TZ_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_+\-]*(?:/[A-Za-z0-9_+\-]+){0,2}$")
_ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _fallback_tz() -> tzinfo:
    if ZoneInfo is not None:
        try:
            return ZoneInfo(FALLBACK_TZ_NAME)
        except Exception:  # noqa: BLE001 - tz database missing
            pass
    return timezone(timedelta(hours=5, minutes=30), "IST")    # India has no daylight saving time


# Some browsers (Chromium reports 'Asia/Calcutta') use legacy names for zones that servers often only know by the current
# name, and minimal tz databases may lack the old alias. Mapping them keeps the browser's real timezone instead of
# silently falling back to IST.
LEGACY_TZ_ALIASES = {
    "Asia/Calcutta": "Asia/Kolkata", "Asia/Katmandu": "Asia/Kathmandu", "Asia/Saigon": "Asia/Ho_Chi_Minh",
    "Asia/Rangoon": "Asia/Yangon", "Asia/Dacca": "Asia/Dhaka", "Asia/Thimbu": "Asia/Thimphu",
    "Asia/Macao": "Asia/Macau", "Asia/Ujung_Pandang": "Asia/Makassar", "Asia/Ulan_Bator": "Asia/Ulaanbaatar",
    "Europe/Kiev": "Europe/Kyiv", "Atlantic/Faeroe": "Atlantic/Faroe", "Pacific/Truk": "Pacific/Chuuk",
    "Pacific/Ponape": "Pacific/Pohnpei", "America/Buenos_Aires": "America/Argentina/Buenos_Aires",
    "America/Indianapolis": "America/Indiana/Indianapolis", "America/Louisville": "America/Kentucky/Louisville",
    "America/Godthab": "America/Nuuk", "Antarctica/South_Pole": "Antarctica/McMurdo",
}


def normalize_tz_name(name) -> str | None:
    """A timezone name this server can load (a legacy alias is mapped to its current name), or None. Never raises."""
    if not isinstance(name, str) or len(name) > 64 or not _TZ_NAME_RE.match(name) or ZoneInfo is None:
        return None
    for candidate in (name, LEGACY_TZ_ALIASES.get(name)):
        if candidate:
            try:
                ZoneInfo(candidate)
                return candidate
            except Exception:  # noqa: BLE001
                continue
    return None


def valid_tz_name(name) -> bool:
    return normalize_tz_name(name) is not None


def resolve_tz(name) -> tuple[tzinfo, str, str]:
    """(tzinfo, name, source). A usable browser timezone wins ('browser'); anything else gives IST ('fallback')."""
    usable = normalize_tz_name(name)
    if usable:
        return ZoneInfo(usable), usable, "browser"
    return _fallback_tz(), FALLBACK_TZ_NAME, "fallback"


def local_date(instant: datetime, tz: tzinfo) -> date:
    """Calendar date of a moment in the given timezone. A naive datetime is taken as UTC."""
    if instant.tzinfo is None:
        instant = instant.replace(tzinfo=timezone.utc)
    return instant.astimezone(tz).date()


def parse_iso_day(value) -> date | None:
    """Strict YYYY-MM-DD only; anything else (wrong type, wrong shape, impossible date) is None."""
    if not isinstance(value, str) or not _ISO_RE.match(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def parse_days(values, today: date | None = None) -> set[date]:
    """Validate untrusted dates (they come from the browser). Invalid entries and, when `today` is given, future dates are
    dropped; at most MAX_DAYS of the most recent dates are kept."""
    if not isinstance(values, (list, tuple, set, frozenset)):
        return set()
    days = set()
    for v in values:
        d = parse_iso_day(v)
        if d is not None and (today is None or d <= today):
            days.add(d)
    return set(sorted(days)[-MAX_DAYS:])


def serialize_days(days) -> list[str]:
    return [d.isoformat() for d in sorted(days)[-MAX_DAYS:]]


def current_streak(days: set[date], today: date) -> int:
    """Consecutive active days ending today. If today has no activity yet but yesterday does, the streak is still alive and
    counts up to yesterday; it only reaches 0 once a whole calendar day has been missed. Future dates are ignored."""
    days = {d for d in days if d <= today}
    if today in days:
        cursor = today
    elif today - timedelta(days=1) in days:
        cursor = today - timedelta(days=1)
    else:
        return 0
    count = 0
    while cursor in days:
        count += 1
        cursor -= timedelta(days=1)
    return count


def week_status(days: set[date], today: date) -> list[dict]:
    """The Monday-to-Sunday week that contains `today`."""
    monday = today - timedelta(days=today.weekday())
    week = []
    for i in range(7):
        d = monday + timedelta(days=i)
        if d > today:
            status = FUTURE
        elif d == today:
            status = TODAY_ACTIVE if d in days else TODAY_INACTIVE
        else:
            status = COMPLETED if d in days else MISSED
        week.append({"label": WEEKDAY_LABELS[i], "date": d.isoformat(), "status": status})
    return week


def message(streak: int, active_today: bool) -> str:
    if streak == 0:
        return "Start your streak today: ask the Companion a question, or run a scan or analysis."
    if not active_today:
        return "Keep it going: do one learning activity today to extend your streak."
    if streak < 3:
        return "Nice start. Keep it going!"
    if streak < 7:
        return "Great consistency!"
    return "You're on fire! Amazing streak!"

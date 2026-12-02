"""Session-state logic for the Cyber Learning Streak. No Streamlit import: functions take any dict-like session state.

What counts: only the four QUALIFYING activities below, recorded by the page that completed them. Opening pages,
refreshing, the drawer, or an unsuccessful/blocked/empty attempt never record anything.

Where data lives:
  * The browser's localStorage (key "cybershield_streak_v1") holds ONLY a list of YYYY-MM-DD dates: the dates you were
    active. No message text, URLs, file names, hashes or identifiers. The page reaches it through a small component
    (components/streak_bridge) which reports {days, tz, storage} to Python and writes days when Python asks.
  * The session (st.session_state) holds the instants of this session's activities, the dates last reported by the
    browser, and the browser's timezone. Dates are always derived from instants with the CURRENT timezone, so a
    timezone learned a moment after load re-derives them consistently.
  * Nothing is sent to any server or third party. The streak is therefore per browser and device, not synchronised, not
    verified by a server, and a person can edit their own browser storage.
"""

from __future__ import annotations

import hashlib
import json
from datetime import date, datetime, timezone

from streak import calc

QUALIFYING = {
    "companion": "A Companion question that received a successful AI answer",
    "url_scan": "A completed URL security scan",
    "file_hash": "A completed file hash analysis",
    "qr_analysis": "A completed QR code analysis",
}

STORED_KEY = "streak_stored"         # dates last reported by (or written to) browser storage, ISO strings
INSTANTS_KEY = "streak_instants"     # UTC instants of this session's qualifying activities
TZ_KEY = "streak_tz"                 # browser-reported timezone name (validated) or None
STORAGE_KEY = "streak_storage"       # "unknown" | "available" | "unavailable" | "error"
REPORTED_KEY = "streak_reported"     # True once the browser bridge has reported at least once
LAST_REPORT_KEY = "streak_last_report"
SEEN_KEY = "streak_seen"             # tokens already counted (e.g. one uploaded QR image) so reruns do not re-record
GUARD_KEY = "streak_rerun_guard"

MAX_INSTANTS = 200
MAX_SEEN = 200
STORAGE_STATES = ("available", "unavailable", "error")


def ensure(state) -> None:
    if not isinstance(state.get(STORED_KEY), list):
        state[STORED_KEY] = []
    if not isinstance(state.get(INSTANTS_KEY), list):
        state[INSTANTS_KEY] = []
    if not isinstance(state.get(SEEN_KEY), list):
        state[SEEN_KEY] = []
    state.setdefault(TZ_KEY, None)
    state.setdefault(STORAGE_KEY, "unknown")
    state.setdefault(REPORTED_KEY, False)
    state.setdefault(LAST_REPORT_KEY, None)
    state.setdefault(GUARD_KEY, None)


def _now(now: datetime | None) -> datetime:
    now = now or datetime.now(timezone.utc)
    return now if now.tzinfo else now.replace(tzinfo=timezone.utc)


def record(state, kind: str, token=None, now: datetime | None = None) -> bool:
    """Record one qualifying activity. Returns True if it was recorded. Unknown kinds are ignored. With a token, the same
    (kind, token) is only recorded once per session."""
    if kind not in QUALIFYING:
        return False
    ensure(state)
    if token is not None:
        # Hashed so that no file name, size or id is kept in a streak key; only 'this exact item was already counted'.
        seen_key = f"{kind}:{hashlib.sha256(repr(token).encode('utf-8')).hexdigest()[:16]}"
        if seen_key in state[SEEN_KEY]:
            return False
        state[SEEN_KEY] = (state[SEEN_KEY] + [seen_key])[-MAX_SEEN:]
    state[INSTANTS_KEY] = (state[INSTANTS_KEY] + [_now(now).isoformat(timespec="seconds")])[-MAX_INSTANTS:]
    return True


def _normalise_report(value) -> dict | None:
    if not isinstance(value, dict):
        return None
    tz = calc.normalize_tz_name(value.get("tz"))
    storage = value.get("storage") if value.get("storage") in STORAGE_STATES else "error"
    days = value.get("days")
    return {"tz": tz, "storage": storage, "days": days if isinstance(days, list) else []}


def apply_report(state, value, now: datetime | None = None) -> bool:
    """Take in what the browser bridge reported. A report identical to the one already applied is ignored (Streamlit hands
    back the last reported value on every run). Returns True if anything changed."""
    ensure(state)
    report = _normalise_report(value)
    if report is None:
        return False
    fingerprint = json.dumps(report, sort_keys=True, default=str)
    if fingerprint == state[LAST_REPORT_KEY]:
        return False
    state[LAST_REPORT_KEY] = fingerprint
    tz, _, _ = calc.resolve_tz(report["tz"])
    today = calc.local_date(_now(now), tz)
    state[TZ_KEY] = report["tz"]
    state[STORAGE_KEY] = report["storage"]
    state[REPORTED_KEY] = True
    state[STORED_KEY] = calc.serialize_days(calc.parse_days(report["days"], today))
    return True


def resolved(state, now: datetime | None = None):
    """(tzinfo, tz_name, tz_source, today) using the browser timezone when known, otherwise Asia/Kolkata."""
    ensure(state)
    tz, name, source = calc.resolve_tz(state[TZ_KEY])
    return tz, name, source, calc.local_date(_now(now), tz)


def active_days(state, now: datetime | None = None) -> set[date]:
    """Stored dates plus this session's activity dates, all in the resolved timezone, never in the future."""
    ensure(state)
    tz, _, _, today = resolved(state, now)
    days = calc.parse_days(state[STORED_KEY], today)
    for iso in state[INSTANTS_KEY]:
        try:
            d = calc.local_date(datetime.fromisoformat(iso), tz)
        except (TypeError, ValueError):
            continue
        if d <= today:
            days.add(d)
    return set(sorted(days)[-calc.MAX_DAYS:])


def pending_write(state, now: datetime | None = None) -> list[str] | None:
    """Dates to write to browser storage, or None when nothing needs writing. Writes only happen once the browser has
    reported (so its timezone is known) and reported that storage works; duplicates are impossible because dates are a set."""
    ensure(state)
    if not state[REPORTED_KEY] or state[STORAGE_KEY] != "available":
        return None
    days = active_days(state, now)
    stored = calc.parse_days(state[STORED_KEY])
    if days <= stored:
        return None
    return calc.serialize_days(days | stored)


def mark_written(state, written: list[str]) -> None:
    """After asking the browser to write `written`, assume it worked. If it did not, the bridge reports an error, which
    apply_report() turns back into the truth."""
    ensure(state)
    state[STORED_KEY] = list(written)


def snapshot(state, now: datetime | None = None) -> dict:
    ensure(state)
    _, tz_name, tz_source, today = resolved(state, now)
    days = active_days(state, now)
    streak = calc.current_streak(days, today)
    return {
        "current_streak": streak,
        "active_today": today in days,
        "week_days": calc.week_status(days, today),
        "today": today.isoformat(),
        "tz_name": tz_name,
        "tz_source": tz_source,
        "storage": state[STORAGE_KEY],
        "reported": state[REPORTED_KEY],
        "message": calc.message(streak, today in days),
    }

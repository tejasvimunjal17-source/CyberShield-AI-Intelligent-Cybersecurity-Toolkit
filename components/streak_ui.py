"""🔥 Cyber Learning Streak: the compact top-right indicator, its popup, the browser-storage bridge and the recording hook.

Logic is in streak/ (no Streamlit there). This module only renders and wires.

* render_streak() is called once per run from streamlit_app.main(), AFTER the page has run, so an activity recorded by the
  page during this run is already counted and written. Only the in-app view calls it (not the landing page).
* record_activity() is what the four qualifying actions call. It never raises: a streak problem must never break a tool.
* The indicator is a fixed-position keyed container at the top-right (same technique as the shield button at the
  top-left and the CyberGuide panel at the bottom-right); the popup is st.dialog. No sidebar entry, no navigation change.
* Browser storage is reached through components/streak_bridge/index.html, a static custom component (no pip dependency).
"""

from __future__ import annotations

from datetime import datetime, timezone
from html import escape
from pathlib import Path

import streamlit as st

from backend.logging_config import get_logger
from components.compat import BUTTON_STRETCH
from components.theme import COLORS
from streak import calc, service

logger = get_logger(__name__)

TITLE = "🔥 Cyber Learning Streak"
BRIDGE_DIR = Path(__file__).resolve().parent / "streak_bridge"
K_INDICATOR, K_BUTTON, K_BRIDGE_BOX, K_BRIDGE, K_CLOSE = (
    "cs_streak", "cs_streak_btn", "cs_streak_bridge", "cs_streak_bridge_component", "cs_streak_close")

_CSS = f"""<style>
.st-key-{K_INDICATOR} {{ position: fixed !important; top: calc(10px + env(safe-area-inset-top, 0px));
  right: calc(12px + env(safe-area-inset-right, 0px)); z-index: 999990; width: auto !important; }}
.st-key-{K_BUTTON} button {{ min-height: 34px; padding: 2px 14px; border-radius: 999px; font-weight: 700;
  color: {COLORS['text']}; border: 1px solid {COLORS['cyan']}66;
  background: linear-gradient(90deg, {COLORS['panel']}, #164E63); }}
.st-key-{K_BUTTON} button:hover {{ border-color: {COLORS['cyan']}; }}
.st-key-{K_BRIDGE_BOX} {{ position: fixed !important; left: 0; bottom: 0; width: 1px; height: 1px; overflow: hidden;
  opacity: 0; pointer-events: none; z-index: -1; }}
.cs-streak-hero {{ text-align: center; padding: 4px 0 8px; }}
.cs-streak-count {{ font-size: 3.2rem; font-weight: 800; line-height: 1.1; color: {COLORS['cyan']}; }}
.cs-streak-count-label {{ color: {COLORS['muted']}; font-size: .9rem; }}
.cs-streak-divider {{ border: 0; border-top: 1px solid {COLORS['border']}; margin: 10px 0 14px; }}
.cs-streak-week {{ display: flex; gap: 6px; justify-content: space-between; margin-bottom: 6px; }}
.cs-streak-day {{ flex: 1 1 0; min-width: 0; text-align: center; }}
.cs-streak-dot {{ width: 30px; height: 30px; border-radius: 50%; margin: 0 auto 4px; box-sizing: border-box;
  display: flex; align-items: center; justify-content: center; font-size: .8rem; font-weight: 700; }}
.cs-streak-day-label {{ font-size: .72rem; color: {COLORS['muted']}; }}
.cs-streak-day.is-today_active .cs-streak-day-label, .cs-streak-day.is-today_inactive .cs-streak-day-label
  {{ color: {COLORS['text']}; font-weight: 700; }}
.is-completed .cs-streak-dot {{ background: linear-gradient(135deg, {COLORS['cyan']}, {COLORS['teal']}); color: #06202B; }}
.is-today_active .cs-streak-dot {{ background: linear-gradient(135deg, {COLORS['cyan']}, {COLORS['teal']}); color: #06202B;
  box-shadow: 0 0 0 3px {COLORS['bg']}, 0 0 0 5px {COLORS['cyan']}; }}
.is-today_inactive .cs-streak-dot {{ border: 2px solid {COLORS['cyan']}; background: transparent; }}
.is-missed .cs-streak-dot {{ border: 1px solid {COLORS['border']}; background: transparent; color: {COLORS['muted']}; opacity: .8; }}
.is-future .cs-streak-dot {{ border: 1px dashed {COLORS['border']}; background: transparent; opacity: .55; }}
@media (max-width: 380px) {{ .cs-streak-dot {{ width: 26px; height: 26px; }} .cs-streak-week {{ gap: 3px; }} }}
</style>"""

_MARKS = {calc.COMPLETED: "✓", calc.TODAY_ACTIVE: "✓", calc.MISSED: "–"}
LEGEND = "Filled = active day · Ring = today · Dim = missed · Dashed = upcoming"


def hero_html(snap: dict) -> str:
    return ('<div class="cs-streak-hero">'
            f'<div class="cs-streak-count">{int(snap["current_streak"])}</div>'
            '<div class="cs-streak-count-label">🔥 Current streak</div></div><hr class="cs-streak-divider">')


def week_html(week: list[dict]) -> str:
    cells = []
    for day in week:
        status = day["status"] if day["status"] in calc.STATUS_LABELS else calc.FUTURE
        label, text = escape(day["label"]), calc.STATUS_LABELS[status]
        cells.append(f'<div class="cs-streak-day is-{status}" title="{label}: {text}" aria-label="{label}: {text}">'
                     f'<div class="cs-streak-dot">{_MARKS.get(status, "")}</div>'
                     f'<div class="cs-streak-day-label">{label}</div></div>')
    return '<div class="cs-streak-week">' + "".join(cells) + "</div>"


def storage_note(snap: dict) -> str:
    if snap["storage"] == "available":
        return ("Saved in this browser on this device only. It does not sync to other devices, "
                "and clearing browser data resets it.")
    if snap["storage"] in ("unavailable", "error"):
        return ("Browser storage is unavailable here (private mode or blocked), so this streak only counts "
                "this session and will not be remembered.")
    return "Checking browser storage… until it answers, only this session's activity is counted."


def timezone_note(snap: dict) -> str:
    if snap["tz_source"] == "browser":
        return f"Days follow your browser's timezone ({snap['tz_name']})."
    return (f"Days follow India Standard Time ({snap['tz_name']}) because your browser's timezone could not be read.")


def _dialog_body(snap: dict) -> None:
    st.markdown(hero_html(snap) + week_html(snap["week_days"]), unsafe_allow_html=True)
    st.caption(LEGEND)
    st.caption(snap["message"])
    with st.expander("How this streak works"):
        st.markdown("**Counts as an active day** (one per calendar day, however many you do):\n"
                    + "\n".join(f"- {text}" for text in service.QUALIFYING.values())
                    + "\n\nOpening pages, refreshing, failed or blocked attempts do not count.")
        st.caption(storage_note(snap))
        st.caption(timezone_note(snap))
        st.caption("Kept in your own browser and not verified by a server; it is a personal motivation aid, not a record.")
    if st.button("Close", key=K_CLOSE, **BUTTON_STRETCH):
        st.rerun()


def _inline_fallback(snap: dict) -> None:
    """Only used if this Streamlit has no st.dialog: show the same content in an expander instead of a popup."""
    with st.expander(TITLE, expanded=True):
        _dialog_body(snap)


_dialog = st.dialog(TITLE)(_dialog_body) if hasattr(st, "dialog") else _inline_fallback


def _bridge():
    """The storage bridge component, or None if this Streamlit cannot load it (the streak then counts this session only)."""
    try:
        return st.components.v1.declare_component("cybershield_streak_bridge", path=str(BRIDGE_DIR))
    except Exception as exc:  # noqa: BLE001
        logger.warning("Streak bridge unavailable (%s)", type(exc).__name__)
        return None


_bridge_component = _bridge()


def record_activity(kind: str, token=None) -> None:
    """Called by a page after a qualifying action SUCCEEDED. Never raises."""
    try:
        service.record(st.session_state, kind, token)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Streak record failed (%s)", type(exc).__name__)


def _sync_with_browser(state, now: datetime) -> None:
    write = service.pending_write(state, now)
    if _bridge_component is None:
        state[service.STORAGE_KEY] = "unavailable"
        return
    with st.container(key=K_BRIDGE_BOX):
        value = _bridge_component(write=write, key=K_BRIDGE, default=None)
    service.apply_report(state, value, now)
    if write is not None and state[service.STORAGE_KEY] == "available":
        service.mark_written(state, write)
    # An activity recorded before the browser had reported cannot be written in this run; ask for exactly one more run.
    after = service.pending_write(state, now)
    if write is None and after is not None and state.get(service.GUARD_KEY) != after:
        state[service.GUARD_KEY] = after
        st.rerun()


def render_streak() -> None:
    state = st.session_state
    service.ensure(state)
    now = datetime.now(timezone.utc)
    _sync_with_browser(state, now)
    snap = service.snapshot(state, now)
    st.markdown(_CSS, unsafe_allow_html=True)
    with st.container(key=K_INDICATOR):
        if st.button(f"🔥 {snap['current_streak']}", key=K_BUTTON, help="Open your Cyber Learning Streak"):
            _dialog(snap)

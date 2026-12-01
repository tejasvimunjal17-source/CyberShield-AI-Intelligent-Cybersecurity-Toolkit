"""Session-only conversation state for CyberShield Companion. No Streamlit import: functions take any dict-like
session state, so the logic is unit-testable.

Everything lives in st.session_state under companion_* keys, so it is private to one browser session and is gone on
refresh. Nothing is written to a database or file. These functions touch ONLY the companion_* keys: never the current
page, CyberGuide AI's guide_* keys, or any tool result.
"""

from __future__ import annotations

from collections.abc import MutableMapping

from companion.prompt import DEFAULT_LANGUAGE, LANGUAGES

HISTORY_KEY = "companion_history"        # list of {"role", "content", ...} for the active conversation
ARCHIVE_KEY = "companion_archive"        # recent conversations in this session, newest first
LANGUAGE_KEY = "companion_language"
CONFIRM_KEY = "companion_confirm"        # None | "current" | "all"
BUSY_KEY = "companion_busy"              # True while a reply is being generated

MAX_ARCHIVE = 5
MAX_TURNS = 40
TITLE_CHARS = 48
CONFIRM_CURRENT, CONFIRM_ALL = "current", "all"


def ensure(state: MutableMapping) -> None:
    if not isinstance(state.get(HISTORY_KEY), list):
        state[HISTORY_KEY] = []
    if not isinstance(state.get(ARCHIVE_KEY), list):
        state[ARCHIVE_KEY] = []
    if state.get(LANGUAGE_KEY) not in LANGUAGES:
        state[LANGUAGE_KEY] = DEFAULT_LANGUAGE
    state.setdefault(CONFIRM_KEY, None)
    state.setdefault(BUSY_KEY, False)


def title_of(history: list[dict]) -> str:
    for turn in history:
        if turn.get("role") == "user" and str(turn.get("content", "")).strip():
            text = " ".join(str(turn["content"]).split())
            return text if len(text) <= TITLE_CHARS else text[:TITLE_CHARS - 1].rstrip() + "…"
    return "Conversation"


def _archive_current(state: MutableMapping) -> None:
    history = state[HISTORY_KEY]
    if history:
        state[ARCHIVE_KEY] = ([{"title": title_of(history), "messages": list(history)}] + state[ARCHIVE_KEY])[:MAX_ARCHIVE]


def new_conversation(state: MutableMapping) -> None:
    """Start fresh. A non-empty current conversation moves to Recent."""
    ensure(state)
    _archive_current(state)
    state[HISTORY_KEY] = []
    state[CONFIRM_KEY] = None


def open_archived(state: MutableMapping, index: int) -> bool:
    """Reopen a recent conversation (the current one, if any, takes its place in Recent)."""
    ensure(state)
    archive = state[ARCHIVE_KEY]
    if not 0 <= index < len(archive):
        return False
    chosen = archive.pop(index)
    _archive_current(state)
    state[HISTORY_KEY] = list(chosen["messages"])
    state[CONFIRM_KEY] = None
    return True


def request_confirm(state: MutableMapping, what: str) -> None:
    ensure(state)
    state[CONFIRM_KEY] = what if what in (CONFIRM_CURRENT, CONFIRM_ALL) else None


def cancel_confirm(state: MutableMapping) -> None:
    ensure(state)
    state[CONFIRM_KEY] = None


def clear_current(state: MutableMapping) -> None:
    """Delete the active conversation (not archived ones). Only after the user confirmed."""
    ensure(state)
    state[HISTORY_KEY] = []
    state[CONFIRM_KEY] = None


def clear_all(state: MutableMapping) -> None:
    """Delete the active conversation and every recent one. Only after the user confirmed."""
    ensure(state)
    state[HISTORY_KEY] = []
    state[ARCHIVE_KEY] = []
    state[CONFIRM_KEY] = None


def append_turn(state: MutableMapping, turn: dict) -> None:
    ensure(state)
    state[HISTORY_KEY].append(turn)
    if len(state[HISTORY_KEY]) > MAX_TURNS:
        state[HISTORY_KEY] = state[HISTORY_KEY][-MAX_TURNS:]

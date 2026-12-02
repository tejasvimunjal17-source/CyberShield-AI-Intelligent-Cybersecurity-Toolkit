"""CyberShield AI entry point.

Run locally:  streamlit run streamlit_app.py
"""

from __future__ import annotations

import streamlit as st

import app_registry as reg
from backend.logging_config import get_logger
from components.app_state import VIEW_LANDING, get_view
from components.cyberguide_chat import render_cyberguide
from components.landing import render_landing
from components.shield_nav import render_shield_nav
from components.sidebar import current_page, render_sidebar
from components.streak_ui import render_streak
from components.theme import inject_chrome_css, inject_css
from config import APP_NAME, SHOW_DEFAULT_SIDEBAR, get_app_env
from views import (about, companion, courses, cyber_hygiene, dashboard, explore, file_analyzer, internships, learning_center,
                   qr_analyzer, qr_generator, roadmap, settings, url_scanner, websites)

logger = get_logger(__name__)

st.set_page_config(page_title=f"{APP_NAME}", page_icon="🛡️", layout="wide",
                   initial_sidebar_state="expanded" if SHOW_DEFAULT_SIDEBAR else "collapsed")

PAGES = {
    "dashboard": dashboard.render,
    "companion": companion.render,
    "url_scanner": url_scanner.render,
    "file_analyzer": file_analyzer.render,
    "qr_generator": qr_generator.render,
    "qr_analyzer": qr_analyzer.render,
    "cyber_hygiene": cyber_hygiene.render,
    "learning_center": learning_center.render,
    "courses": courses.render,
    "roadmap": roadmap.render,
    "internships": internships.render,
    "websites": websites.render,
    "explore": explore.render,
    "settings": settings.render,
    "about": about.render,
}
# Navigation and routing must never drift apart.
assert set(PAGES) == set(reg.implemented_keys()), "app_registry and PAGES are out of sync"


def main() -> None:
    inject_css()
    inject_chrome_css()
    if get_view(st.session_state) == VIEW_LANDING:
        # Landing state: no shield navigation, no sidebar, no CyberGuide widget.
        render_landing()
        return
    if SHOW_DEFAULT_SIDEBAR:
        page = render_sidebar()
    else:
        # Nothing is written to st.sidebar, so Streamlit renders no sidebar.
        page = current_page()
        render_shield_nav(page)
    try:
        PAGES[page]()
    except Exception as exc:  # noqa: BLE001 - last-resort safety net
        logger.exception("Unhandled error on page %s", page)
        st.error("Something went wrong on this page. Reload and try again.")
        if get_app_env() != "production":
            st.caption(f"Developer detail: {type(exc).__name__}: {exc}")
    try:
        render_streak()          # top-right Cyber Learning Streak; never lets a streak problem break the app
    except Exception:  # noqa: BLE001
        logger.exception("Cyber Learning Streak failed to render")
    render_cyberguide()


main()

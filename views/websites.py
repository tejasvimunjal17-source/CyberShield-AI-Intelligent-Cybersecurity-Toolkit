"""Websites: a curated directory of cybersecurity websites, with honest verification and access labels.

Data and filtering live in content/websites.py (no Streamlit there). This module only renders. Nothing is fetched
from the network and no link is tested. Every dataset string is HTML-escaped before it reaches unsafe HTML, and
'$' is neutralised so Markdown never reads it as math. Widget state lives under the `websites_*` session keys.
Streamlit columns stack on narrow screens.
"""

from __future__ import annotations

from html import escape

import streamlit as st

import app_registry as reg
from components.cards import badge
from components.compat import BUTTON_STRETCH
from components.header import page_header
from components.sidebar import go_to
from content.websites import (ACCESS_LIMITED, ALL, AWARENESS_NOTE, CATEGORY_TITLES, INTRO, K_ADVISORY, K_AWARE,
                              K_GOV, K_REPORTING, KINDS, LAST_VERIFIED, LEGEND, RECOMMENDATION_NOTE,
                              RECOMMENDATION_STEPS, SAFETY_WARNING, SITES, STATUSES, VERIFIED, Site,
                              filter_sites, sites_by_category)

K_QUERY = "websites_query"
K_CATEGORY = "websites_category"
K_KIND = "websites_kind"
K_STATUS = "websites_status"
FILTER_KEYS = (K_QUERY, K_CATEGORY, K_KIND, K_STATUS)

NOTICE = (f"Details were checked against official or reliable sources on {LAST_VERIFIED}. Pages were not opened in a browser and "
          "links were not live-tested, so a link may have moved. Anything not confirmed is marked Not stated or Not verified.")


def _h(text: str) -> str:
    """Escape for HTML; '$' is neutralised so Markdown never treats it as math."""
    return escape(text).replace("$", "&#36;")


def _md(text: str) -> str:
    return text.replace("$", "\\$")


def _choice(value, options) -> str:
    return value if isinstance(value, str) and value in options else ALL


def _reset() -> None:
    """on_click callback: clear every Websites filter (touches only the websites_* keys)."""
    st.session_state[K_QUERY] = ""
    for key in FILTER_KEYS[1:]:
        st.session_state[key] = ALL


def _status_tone(status: str) -> str:
    return "ok" if status == VERIFIED else "warn" if status == ACCESS_LIMITED or status == "Partially Verified" else "neutral"


def _kind_tone(kind: str) -> str:
    return "ok" if kind in (K_ADVISORY, K_REPORTING, K_GOV, K_AWARE) else "neutral"


def _card(s: Site) -> None:
    badges = [badge(s.status, _status_tone(s.status)), badge(s.kind, _kind_tone(s.kind))]
    if s.commercial:
        badges.append(badge("Commercial service", "warn"))
    caution = f'<div class="cs-muted"><strong>Caution:</strong> {_h(s.caution)}</div>' if s.caution else ""
    st.markdown(
        f'<div class="cs-card"><h4>{_h(s.name)}</h4>'
        f'<div class="cs-muted">Run by: {_h(s.owner)}</div>'
        f'<div>{" ".join(badges)}</div>'
        f'<div class="cs-muted">{_h(s.description)}</div>'
        f'<div class="cs-muted"><strong>Main purpose:</strong> {_h(s.purpose)}<br>'
        f'<strong>Audience and beginner suitability:</strong> {_h(s.audience)}<br>'
        f'<strong>Access:</strong> {_h(s.access)}<br>'
        f'<strong>Account:</strong> {_h(s.account)}<br>'
        f'<strong>Hands-on labs:</strong> {_h(s.hands_on)}<br>'
        f'<strong>Certificates or badges:</strong> {_h(s.credentials)}</div>'
        f'{caution}'
        f'<div class="cs-muted">Last verified {_h(s.last_verified)}. Evidence: {_h(s.evidence)}. '
        f'<a href="{escape(s.source_url, quote=True)}" target="_blank" rel="noopener noreferrer">Source</a></div></div>',
        unsafe_allow_html=True,
    )
    if s.limits:
        with st.expander("Limitations and notes"):
            st.markdown("\n".join(f"- {_md(x)}" for x in s.limits))
    st.link_button(f"{s.button_label} → {s.name}", s.official_url)


def _filters() -> tuple[str, str, str, str]:
    query = st.text_input("Search by name or keyword", key=K_QUERY, placeholder="For example: labs, advisory, UPI, CVE")
    a, b, c = st.columns(3)
    with a:
        category = st.selectbox("Category", [ALL, *CATEGORY_TITLES], key=K_CATEGORY)
    with b:
        kind = st.selectbox("Type of website", [ALL, *KINDS], key=K_KIND)
    with c:
        status = st.selectbox("Verification status", [ALL, *STATUSES], key=K_STATUS)
    st.button("Reset filters", key="websites_reset", on_click=_reset)
    # Unexpected values (a tampered session, or a test double) fall back to "no filter".
    return (query if isinstance(query, str) else "", _choice(category, CATEGORY_TITLES), _choice(kind, KINDS),
            _choice(status, STATUSES))


def _quick_links() -> None:
    for col, key in zip(st.columns(3), ("courses", "roadmap", "internships")):
        with col:
            st.button(f"Open {reg.get_module(key).title}", key=f"websites_top_{key}",
                      on_click=go_to, args=(key,), **BUTTON_STRETCH)


def _recommendations() -> None:
    st.subheader("Safe Usage and Learning Recommendations")
    st.warning(SAFETY_WARNING)
    st.markdown("**A suggested learning sequence**")
    st.markdown("\n".join(f"{n}. {_md(step)}" for n, step in enumerate(RECOMMENDATION_STEPS, 1)))
    st.caption(RECOMMENDATION_NOTE)


def render() -> None:
    page_header("Websites", "A curated directory of cybersecurity websites, with honest access and verification labels.")
    st.warning(SAFETY_WARNING)
    st.write(INTRO)
    st.info(NOTICE)
    with st.expander("How to read this page"):
        st.markdown("\n".join(f"- {_md(x)}" for x in LEGEND))
    _quick_links()
    query, category, kind, status = _filters()
    matches = filter_sites(SITES, query, category, kind, status)
    st.caption(f"Showing {len(matches)} of {len(SITES)} websites.")
    if not matches:
        st.info("No websites match your search and filters. Try a different search or press Reset filters.")
    for key, title, note, sites in sites_by_category(matches):
        st.subheader(title)
        st.caption(note)
        if key == "india":
            st.info(AWARENESS_NOTE)
        for start in range(0, len(sites), 2):
            for col, site in zip(st.columns(2), sites[start:start + 2]):
                with col:
                    _card(site)
    _recommendations()

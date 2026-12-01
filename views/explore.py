"""Explore: a small showcase of three other projects, each opening in a new browser tab.

Data lives in content/explore_projects.py (no Streamlit there). This module only renders. Nothing is fetched from the
network: the supplied photographs are read from assets/projects/ and embedded as data URIs, so the page works the
same locally and when deployed. Every string is HTML-escaped. The cards sit in a CSS grid (three columns on wide
screens, two on tablets, one on phones), and each button is a plain link with target="_blank" and
rel="noopener noreferrer", so no session state is read or written and the CyberShield AI tab stays open.
"""

from __future__ import annotations

import base64
from functools import lru_cache
from html import escape
from pathlib import Path

import streamlit as st

from components.header import page_header
from components.theme import COLORS
from content.explore_projects import BUTTON_LABEL, IMAGE_DIR, NOTE, PROJECTS, SUBTITLE, TITLE, Project

ROOT = Path(__file__).resolve().parent.parent

_CSS = f"""<style>
.cs-explore-grid {{ display:grid; grid-template-columns:repeat(3, minmax(0, 1fr)); gap:16px; margin:12px 0 8px 0; }}
@media (max-width: 960px) {{ .cs-explore-grid {{ grid-template-columns:repeat(2, minmax(0, 1fr)); }} }}
@media (max-width: 640px) {{ .cs-explore-grid {{ grid-template-columns:minmax(0, 1fr); }} }}
.cs-explore-card {{ display:flex; flex-direction:column; margin:0; padding:0; overflow:hidden; }}
.cs-explore-img {{ display:block; width:100%; aspect-ratio:16 / 9; object-fit:cover; object-position:center top;
  background:{COLORS['bg']}; border-bottom:1px solid {COLORS['border']}; }}
.cs-explore-body {{ display:flex; flex-direction:column; flex:1; padding:16px; }}
.cs-explore-body h3 {{ margin:0 0 8px 0; font-size:1.1rem; line-height:1.3; overflow-wrap:anywhere; }}
.cs-explore-body p {{ margin:0 0 16px 0; color:{COLORS['muted']}; font-size:0.92rem; line-height:1.55; flex:1; }}
.cs-explore-btn {{ display:block; text-align:center; padding:10px 14px; min-height:44px; box-sizing:border-box;
  border-radius:10px; font-weight:600; text-decoration:none !important; color:#06202B !important;
  background:linear-gradient(90deg, {COLORS['cyan']}, {COLORS['teal']}); }}
.cs-explore-btn:hover {{ filter:brightness(1.08); }}
</style>"""


@lru_cache(maxsize=None)
def _image_uri(file_name: str) -> str:
    """Embed a project photograph as a data URI. Returns '' if the file is missing (the card still renders)."""
    path = ROOT / IMAGE_DIR / file_name
    try:
        data = path.read_bytes()
    except OSError:
        return ""
    return "data:image/jpeg;base64," + base64.b64encode(data).decode("ascii")


def _card_html(project: Project) -> str:
    uri = _image_uri(project.image)
    image = (f'<img class="cs-explore-img" src="{uri}" alt="{escape(project.image_alt)}" loading="lazy">'
             if uri else "")
    return (
        '<div class="cs-card cs-explore-card">'
        f"{image}"
        '<div class="cs-explore-body">'
        f"<h3>{escape(project.name)}</h3>"
        f"<p>{escape(project.description)}</p>"
        f'<a class="cs-explore-btn" href="{escape(project.url, quote=True)}" target="_blank" '
        f'rel="noopener noreferrer">{escape(BUTTON_LABEL)}</a>'
        "</div></div>"
    )


def render() -> None:
    page_header(f"🔍 {TITLE}", SUBTITLE)
    st.caption(NOTE)
    st.markdown(_CSS + '<div class="cs-explore-grid">' + "".join(_card_html(p) for p in PROJECTS) + "</div>",
                unsafe_allow_html=True)

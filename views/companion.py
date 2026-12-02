"""CyberShield Companion: the full-page cybersecurity learning assistant.

Logic lives in companion/ (prompt, safety, service, session state; no Streamlit there). This module only renders.
Conversations are session-only (companion_* keys in st.session_state): nothing is stored on a server, and a refresh
starts clean. CyberGuide AI (the floating quick-help guide, guide_* keys) is a separate assistant and is untouched.

The message box is a form rather than st.chat_input, because CyberGuide AI's fixed-position panel sits in the
bottom-right corner and would cover a pinned input. A bottom spacer keeps the last message clear of that panel.
"""

from __future__ import annotations

import streamlit as st

import app_registry as reg
from components.cards import badge
from components.compat import BUTTON_STRETCH
from components.header import page_header
from components.sidebar import go_to
from components.streak_ui import record_activity
from backend.security_utils import MAX_CHAT_INPUT_CHARS, clip_text
from companion import prompt, service, state as cs
from config import service_status

K_FORM = "companion_form"
K_INPUT = "companion_input"

KIND_CAPTIONS = {
    service.KIND_AI: "AI-generated explanation, not a scan result.",
    service.KIND_BLOCKED: "Safety guidance: this request was not sent to the AI.",
    service.KIND_UNAVAILABLE: "The AI could not answer this one.",
    service.KIND_FALLBACK: "A safety check replaced the AI's answer.",
}


def _md(text: str) -> str:
    """Stop Markdown reading '$' as math in what the user typed."""
    return text.replace("$", "\\$")


def _send(text: str) -> None:
    """Add the user's message, get a reply, add it. Ignored while a reply is already being generated."""
    ss = st.session_state
    cs.ensure(ss)
    text = clip_text(text, MAX_CHAT_INPUT_CHARS)
    if not text or ss[cs.BUSY_KEY]:
        return
    ss[cs.BUSY_KEY] = True
    try:
        earlier = list(ss[cs.HISTORY_KEY])
        cs.append_turn(ss, {"role": "user", "content": text})
        with st.spinner("CyberShield Companion is thinking..."):
            reply = service.generate_reply(text, earlier, ss[cs.LANGUAGE_KEY])
        cs.append_turn(ss, {"role": "assistant", "content": reply.text, "kind": reply.kind,
                            "notice": reply.notice, "pages": reply.pages})
        if reply.kind == service.KIND_AI:
            record_activity("companion")      # only a successful AI answer counts
    finally:
        ss[cs.BUSY_KEY] = False


def _render_turn(i: int, turn: dict) -> None:
    role = turn.get("role") if turn.get("role") in ("user", "assistant") else "assistant"
    with st.chat_message(role):
        if role == "user":
            st.markdown(_md(str(turn.get("content", ""))))
            return
        st.markdown(str(turn.get("content", "")))
        st.caption(KIND_CAPTIONS.get(turn.get("kind"), KIND_CAPTIONS[service.KIND_AI]))
        if turn.get("notice"):
            st.caption(turn["notice"])
        for page in turn.get("pages", []):
            module = reg.get_module(page)
            if module and module.status == "implemented":
                st.button(f"Open {module.title}", key=f"companion_open_{i}_{page}", on_click=go_to, args=(page,))


def _render_confirmation() -> None:
    ss = st.session_state
    what = ss.get(cs.CONFIRM_KEY)
    if what not in (cs.CONFIRM_CURRENT, cs.CONFIRM_ALL):
        return
    st.warning("Delete this conversation? This can't be undone." if what == cs.CONFIRM_CURRENT
               else "Delete this conversation and all recent conversations? This can't be undone.")
    left, right = st.columns(2)
    with left:
        st.button("Yes, delete", key="companion_confirm_yes", **BUTTON_STRETCH,
                  on_click=cs.clear_current if what == cs.CONFIRM_CURRENT else cs.clear_all, args=(ss,))
    with right:
        st.button("Cancel", key="companion_confirm_no", **BUTTON_STRETCH, on_click=cs.cancel_confirm, args=(ss,))


def _render_recent() -> None:
    ss = st.session_state
    archive = ss[cs.ARCHIVE_KEY]
    with st.expander(f"Recent conversations ({len(archive)})", expanded=False):
        st.caption("Kept only in this browser session. They disappear when you refresh or close the page.")
        if not archive:
            st.caption("No recent conversations yet. When you start a new conversation, the current one is listed here.")
            return
        for i, convo in enumerate(archive):
            st.button(f"💬 {convo['title']}", key=f"companion_recent_{i}", **BUTTON_STRETCH,
                      on_click=cs.open_archived, args=(ss, i))
        st.button("Delete all conversations", key="companion_clear_all", on_click=cs.request_confirm,
                  args=(ss, cs.CONFIRM_ALL))


def render() -> None:
    ss = st.session_state
    cs.ensure(ss)

    page_header(f"💬 {prompt.NAME}", prompt.TAGLINE)
    st.caption(prompt.SUBTITLE)
    left, right = st.columns([3, 1])
    with left:
        st.caption(prompt.DISCLAIMER)
    with right:
        st.selectbox("Language", prompt.LANGUAGES, key=cs.LANGUAGE_KEY)

    if not service_status().get("openrouter"):
        st.info("The AI service is not connected here (OPENROUTER_API_KEY is not set), so the Companion cannot answer yet. "
                "Add the key in Streamlit secrets or your environment; see Settings. The tools and Learning Center still work.")

    history = ss[cs.HISTORY_KEY]
    if not history:
        st.markdown(f'<div class="cs-card"><h4>{badge("New")} Start a conversation</h4>'
                    f'<div class="cs-muted">{prompt.EMPTY_STATE}</div></div>', unsafe_allow_html=True)
        cols = st.columns(2)
        for i, suggestion in enumerate(prompt.SUGGESTIONS):
            with cols[i % 2]:
                if st.button(suggestion, key=f"companion_sug_{i}", **BUTTON_STRETCH):
                    _send(suggestion)
                    st.rerun()
    else:
        for i, turn in enumerate(history):
            _render_turn(i, turn)

    with st.form(K_FORM, clear_on_submit=True):
        text = st.text_area("Your message", key=K_INPUT, max_chars=MAX_CHAT_INPUT_CHARS, height=90,
                            label_visibility="collapsed",
                            placeholder="Ask a cybersecurity question... (for example: what is two-factor authentication?)")
        submitted = st.form_submit_button("Send", **BUTTON_STRETCH)
    if submitted and text and text.strip():
        _send(text)
        st.rerun()

    _render_confirmation()
    c1, c2 = st.columns(2)
    with c1:
        st.button("New conversation", key="companion_new", **BUTTON_STRETCH, on_click=cs.new_conversation, args=(ss,),
                  disabled=not history)
    with c2:
        st.button("Clear conversation", key="companion_clear", **BUTTON_STRETCH, on_click=cs.request_confirm,
                  args=(ss, cs.CONFIRM_CURRENT), disabled=not history)
    _render_recent()
    st.markdown('<div style="height:96px"></div>', unsafe_allow_html=True)   # keeps content clear of the CyberGuide panel

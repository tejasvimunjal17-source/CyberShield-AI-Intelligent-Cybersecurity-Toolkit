"""CyberShield Companion response service. No Streamlit import.

generate_reply() NEVER raises: every failure (no key, timeout, rate limit, bad response, unexpected error, safety
block) becomes a friendly CompanionReply, so the page can always just show reply.text.

Pipeline: clip + redact secrets -> deterministic input screen (no model call when blocked) -> OpenRouter via the
existing backend.openrouter_client -> deterministic output screen -> reply. It reuses CyberShield AI's one OpenRouter
configuration (same key, base URL and model); it adds no client, key, model or dependency.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import app_registry as reg
from backend import openrouter_client as orc
from backend.logging_config import get_logger
from backend.security_utils import MAX_CHAT_INPUT_CHARS, clip_text, redact_secrets
from companion import prompt, safety
from config import service_status

logger = get_logger(__name__)

MAX_HISTORY_TURNS = 10        # messages sent back to the model as context
MAX_TURN_CHARS = 2000
MAX_TOKENS = 700
TEMPERATURE = 0.4
COMPANION_KEY = "companion"

KIND_AI, KIND_BLOCKED, KIND_UNAVAILABLE, KIND_FALLBACK = "ai", "blocked", "unavailable", "fallback"


@dataclass
class CompanionReply:
    text: str
    kind: str                                   # ai | blocked | unavailable | fallback
    notice: str = ""
    pages: list[str] = field(default_factory=list)   # registry keys of tools the reply names


def tools_text() -> str:
    """The tools the model may mention, straight from the registry (so it cannot drift from the real app)."""
    return "\n".join(f"- {m.title}: {m.summary}" for m in reg.implemented()
                     if m.key not in (COMPANION_KEY, reg.DEFAULT_PAGE))


def related_pages(text: str, limit: int = 3) -> list[str]:
    """Registry keys of implemented pages whose exact title appears in the reply (for 'Open …' buttons)."""
    found = []
    for m in reg.implemented():
        if m.key in (COMPANION_KEY, reg.DEFAULT_PAGE):
            continue
        if re.search(rf"(?<!\w){re.escape(m.title)}(?!\w)", text):
            found.append(m.key)
    return found[:limit]


def model_history(history: list[dict] | None) -> list[dict]:
    """Recent turns safe to send to the model: only answered AI turns; blocked/unavailable/fallback exchanges and
    their questions are left out; secrets redacted; lengths capped."""
    turns = [t for t in (history or []) if isinstance(t, dict) and t.get("role") in ("user", "assistant")
             and isinstance(t.get("content"), str)]
    kept: list[dict] = []
    for i, t in enumerate(turns):
        if t["role"] == "assistant":
            continue
        nxt = turns[i + 1] if i + 1 < len(turns) else None
        if nxt and nxt["role"] == "assistant" and nxt.get("kind", KIND_AI) == KIND_AI:
            kept.append({"role": "user", "content": redact_secrets(clip_text(t["content"], MAX_TURN_CHARS))})
            kept.append({"role": "assistant", "content": redact_secrets(clip_text(nxt["content"], MAX_TURN_CHARS))})
    return kept[-MAX_HISTORY_TURNS:]


def generate_reply(message: str, history: list[dict] | None = None,
                   language: str = prompt.DEFAULT_LANGUAGE) -> CompanionReply:
    try:
        return _generate(message, history, language)
    except Exception as exc:  # noqa: BLE001 - the page must never crash because of the AI layer
        logger.error("Companion: unexpected error (%s)", type(exc).__name__)     # type only: never message text or secrets
        return CompanionReply("Something went wrong while preparing an answer. Please try again.", KIND_UNAVAILABLE)


def _generate(message: str, history: list[dict] | None, language: str) -> CompanionReply:
    cleaned = clip_text(message, MAX_CHAT_INPUT_CHARS)
    redacted = redact_secrets(cleaned)
    notice = ""
    if redacted != cleaned:
        notice = ("Part of your message looked like a secret and was removed before anything was sent. "
                  "Never share API keys, passwords or OTPs in chat; change any you pasted.")
    if not redacted.strip():
        return CompanionReply("Type a cybersecurity question and I'll explain it.", KIND_UNAVAILABLE, notice)

    screen = safety.screen_input(redacted)
    if screen["action"] == safety.BLOCK:
        logger.info("Companion: input blocked (%s)", screen["category"])      # category only, never the message
        return CompanionReply(safety.blocked_response_text(screen["category"]), KIND_BLOCKED, notice)

    messages = [{"role": "system", "content": prompt.get_system_prompt(language, tools_text(), service_status())}]
    messages += model_history(history)
    messages.append({"role": "user", "content": redacted})

    try:
        text = orc.chat_completion(messages, temperature=TEMPERATURE, max_tokens=MAX_TOKENS)
    except orc.OpenRouterNotConfiguredError:
        return CompanionReply("The AI service is not connected in this environment (OPENROUTER_API_KEY is not set), "
                              "so I can't answer right now. The tools and the Learning Center still work.",
                              KIND_UNAVAILABLE, notice)
    except orc.OpenRouterError as exc:                                         # messages are user-safe by design
        return CompanionReply(f"{exc} Please try again in a moment.", KIND_UNAVAILABLE, notice)

    out = safety.screen_output(text)
    if out["action"] == safety.BLOCK:
        logger.info("Companion: output replaced (%s)", out["category"])
        return CompanionReply(safety.safe_fallback_text(), KIND_FALLBACK, notice)
    return CompanionReply(text, KIND_AI, notice, related_pages(text))

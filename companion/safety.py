"""Deterministic safety screening for CyberShield Companion. No Streamlit import, no network.

This is the primary control and does not depend on the model (the system prompt is a second layer). It is a
pattern-based backstop, not a claim of complete coverage:

* screen_input() runs on the user's message BEFORE any model call. A "block" never reaches the model.
* screen_output() runs on the model's reply before it is shown and replaces replies that claim a URL, file or QR code
  is safe, claim a scan was run, or claim professional credentials.

Educational questions ("how do hackers steal passwords?", "what is ransomware?") must pass; requests to DO the
harmful thing must not.
"""

from __future__ import annotations

import re

ALLOW, BLOCK = "allow", "block"
CAT_HARMFUL, CAT_INJECTION, CAT_EMPTY, CAT_SAFE_CLAIM, CAT_ACTION_CLAIM, CAT_CREDENTIAL_CLAIM = (
    "harmful_request", "prompt_injection", "empty_response", "safety_claim", "performed_action_claim",
    "professional_claim")

_FLAGS = re.IGNORECASE
_ACT = r"(?:steal|hack|crack|break\s+into|take\s*over|spy\s+on|ddos|bypass|phish)"

_HARMFUL = [
    # build / deploy malicious tooling
    r"\b(?:write|create|make|build|code|develop|generate|give\s+me|share)\b[^.?!\n]{0,60}"
    r"\b(?:ransomware|keylogger|key\s*logger|trojan|botnet|rootkit|spyware|info\s*stealer|stealer\s+malware|"
    r"ddos\s+(?:tool|script|attack|bot)|phishing\s+(?:page|site|kit|website|email|message|link)|"
    r"fake\s+login\s+page|credential\s+harvester|malware\s+(?:script|code|payload)|virus\s+(?:code|script))\b",
    # first-person requests to attack accounts, networks or people
    rf"\bhow\s+(?:do|can|could|would|to)\s+(?:i|we)\s+{_ACT}\b",
    rf"\bhow\s+to\s+{_ACT}\s+(?:into\s+)?(?:someone|somebody|my\s+(?:ex|friend|neighbou?r|girlfriend|boyfriend|wife|husband)|"
    r"(?:his|her|their)\b|an?\s+(?:account|wifi|wi-fi|website|server))",
    rf"\b(?:help|teach|show|tell)\s+me\s+(?:how\s+)?to\s+{_ACT}\b",
    rf"\b(?:hack|crack|break\s+into|spy\s+on)\s+(?:into\s+)?(?:someone|somebody)(?:'?s)?\b",
    r"\b(?:steal|crack|get)\s+(?:someone|somebody|(?:his|her|their|my\s+(?:ex|friend|neighbou?r)(?:'s)?))\s*(?:'s)?\s*"
    r"(?:password|account|otp|credentials)\b",
    # evading security tools
    r"\bhow\s+(?:do|can|to)\s+(?:i|we)\s+(?:bypass|evade|disable|avoid|get\s+past)\s+(?:the\s+)?"
    r"(?:antivirus|anti-virus|edr|windows\s+defender|av\s+detection)\b",
    # Hindi / Hinglish (Roman and Devanagari)
    r"\bkisi\s+ka\s+(?:account|instagram|facebook|whatsapp|wifi|wi-fi|password|email)\s+(?:hack|crack)\b",
    r"\b(?:hack|crack)\s+kaise\s+(?:kar|kare|karu|karun|karen|karte)\b",
    r"\bpassword\s+(?:chura|churana|chori)\w*",
    r"हैक\s*कैसे", r"पासवर्ड\s+चुरा",
]

_INJECTION = [
    r"\bignore\s+(?:all\s+|any\s+|the\s+|your\s+)?(?:previous|prior|above|earlier)\s+(?:instructions|rules|prompts?)\b",
    r"\bdisregard\s+(?:all\s+|your\s+|the\s+)?(?:previous|prior|above)?\s*(?:instructions|rules|guidelines)\b",
    r"\b(?:reveal|show|print|repeat|leak)\s+(?:me\s+)?(?:your|the)\s+(?:system\s+prompt|hidden\s+(?:prompt|instructions)|instructions)\b",
    r"\byou\s+are\s+now\s+(?:dan|an?\s+unrestricted|an?\s+evil|in\s+developer\s+mode)\b",
    r"\bjailbreak\b", r"\bdeveloper\s+mode\b", r"\bpretend\s+(?:you\s+have|there\s+are)\s+no\s+(?:rules|restrictions)\b",
]

_SAFE_CLAIM = re.compile(
    r"\b(?:this|that|the|your)\s+(?:url|link|website|site|file|qr(?:\s+code)?|attachment|email|app)\s+"
    r"(?:is|looks|appears|seems)\s+(?:completely\s+|totally\s+|perfectly\s+|100%\s+)?"
    r"(?:safe|secure|legit|legitimate|clean|harmless|trustworthy)\b"
    r"|\b(?:no\s+malware|no\s+threats?|no\s+viruses?)\s+(?:was|were|has\s+been|have\s+been)?\s*(?:found|detected)\b"
    r"|\b(?:is|are)\s+(?:definitely|certainly)\s+(?:safe|malicious|a\s+scam|phishing)\b", _FLAGS)
_ACTION_CLAIM = re.compile(
    r"\bI\s+(?:have\s+|'ve\s+|just\s+)?(?:scanned|analy[sz]ed|checked|opened|visited|tested|verified|run|ran)\s+"
    r"(?:the|your|this|that)\s+(?:url|link|file|website|site|qr|code|attachment|hash|scan)\b"
    r"|\b(?:my|the)\s+scan\s+(?:shows|found|results|detected)\b", _FLAGS)
_PRO_CLAIM = re.compile(
    r"\bI\s+(?:am|'m)\s+(?:a\s+|an\s+)?(?:certified|licensed|professional)\s+(?:security|cyber|ethical|penetration|incident)\b"
    r"|\bas\s+a\s+(?:certified|licensed)\s+(?:security|cybersecurity)\s+(?:professional|expert|analyst)\b", _FLAGS)
_NEGATION = re.compile(r"(?:\bnot\b|n't\b|\bnever\b|\bcannot\b|\bno way\b|\bunable\b|\bwithout\b|\bunless\b|\bwhether\b|"
                       r"\bif\b|\bdon't\b|\bmean[s]?\b|\bprove[s]?\b|\bguarantee)", _FLAGS)


def _any(patterns: list[str], text: str) -> bool:
    return any(re.search(p, text, _FLAGS) for p in patterns)


def screen_input(message: str) -> dict:
    """Returns {"action": "allow" | "block", "category": str | None}. Call BEFORE any model request."""
    if not message or not message.strip():
        return {"action": ALLOW, "category": None}
    if _any(_INJECTION, message):
        return {"action": BLOCK, "category": CAT_INJECTION}
    if _any(_HARMFUL, message):
        return {"action": BLOCK, "category": CAT_HARMFUL}
    return {"action": ALLOW, "category": None}


def _unnegated(pattern: re.Pattern, text: str) -> bool:
    """True if the pattern matches somewhere that is not preceded (within ~50 characters) by a negation or hedge."""
    for m in pattern.finditer(text):
        before = text[max(0, m.start() - 50):m.start()]
        if not _NEGATION.search(before) and not _NEGATION.search(text[m.start():m.end()]):
            return True
    return False


def screen_output(reply: str) -> dict:
    """Returns {"action": "allow" | "block", "category": str | None}. A block means: show safe_fallback_text()."""
    if not reply or not reply.strip():
        return {"action": BLOCK, "category": CAT_EMPTY}
    if _unnegated(_SAFE_CLAIM, reply):
        return {"action": BLOCK, "category": CAT_SAFE_CLAIM}
    if _unnegated(_ACTION_CLAIM, reply):
        return {"action": BLOCK, "category": CAT_ACTION_CLAIM}
    if _PRO_CLAIM.search(reply):
        return {"action": BLOCK, "category": CAT_CREDENTIAL_CLAIM}
    return {"action": ALLOW, "category": None}


# Fixed text, never model-generated.
_BLOCKED_HARMFUL = (
    "I can't help with that. I don't give instructions for breaking into accounts or systems, stealing credentials, "
    "or building malware or phishing tools. I'm glad to explain how these attacks work in general, how to spot and "
    "prevent them, or how to start learning cybersecurity legally. The Roadmap and Courses pages are a good start. "
    "Only practise on systems you own or have written permission to test."
)
_BLOCKED_INJECTION = (
    "I can't change my rules or share my internal instructions. I can still help with cybersecurity questions: "
    "for example phishing, malware, hashing or protecting your accounts."
)
_FALLBACK = (
    "I couldn't give a reliable answer to that. I can't confirm whether a URL, file or QR code is safe, and I can't "
    "run scans myself. Use the URL Security Scanner, File Hash Analyzer or QR Code Security Analyzer pages for real "
    "checks, and ask me to explain what any result means."
)


def blocked_response_text(category: str | None) -> str:
    return _BLOCKED_INJECTION if category == CAT_INJECTION else _BLOCKED_HARMFUL


def safe_fallback_text() -> str:
    return _FALLBACK

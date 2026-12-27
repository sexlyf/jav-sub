"""English subtitle text normalization."""

from __future__ import annotations

import re

_MARKUP_TAG_RE = re.compile(
    r"</?\s*(?:i|b|u|em|strong|font)(?:\s[^>]*)?>|\{\\[^}]*\}", re.IGNORECASE
)
_BREAK_PUNCTUATION_RE = re.compile(r"[.,，。、、;；:：…⋯‥]+")
_SPACE_RUN_RE = re.compile(r"[ \t\u3000]+")


def format_en_cue(text: str) -> str:
    """Keep English dialogue on one line and replace sentence separators with spaces."""
    normalized = str(text or "")
    normalized = _MARKUP_TAG_RE.sub("", normalized)
    normalized = _BREAK_PUNCTUATION_RE.sub(" ", normalized)
    normalized = normalized.replace("\\n", " ").replace("\n", " ")
    return _SPACE_RUN_RE.sub(" ", normalized).strip()

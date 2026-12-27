"""Rule-based filter for short standalone English vocalisations and filler runs."""

from __future__ import annotations

import re
from typing import Any

# Standalone acknowledgements/interjections are intentionally eligible: in this
# subtitle workflow they add little value and are commonly understood without translation.
FILLER_TOKENS = frozenset(
    {
        "ah",
        "aha",
        "eh",
        "er",
        "hmm",
        "hm",
        "huh",
        "m",
        "mm",
        "mmm",
        "mhm",
        "oh",
        "ooh",
        "uh",
        "uhh",
        "um",
        "umm",
        "yeah",
        "yea",
        "yep",
        "yup",
        "yes",
        "yean",
        "no",
        "nah",
        "nope",
        "okay",
        "ok",
        "right",
        "good",
    }
)
TOKEN_RE = re.compile(r"[a-z]+", re.IGNORECASE)
QUESTION_RE = re.compile(r"[?？]")
MAX_RUN_GAP_S = 5.0
MIN_RUN_CUES = 2
MIN_REPEAT_TOKENS = 2


def _tokens(text: str) -> list[str]:
    return [m.group(0).lower() for m in TOKEN_RE.finditer(str(text or ""))]


def _is_filler_cue(text: str) -> bool:
    cleaned = str(text or "").strip()
    if not cleaned or QUESTION_RE.search(cleaned):
        return False
    # Preserve mixed-script or numeric cues rather than matching only their English fragments.
    if re.search(r"[^A-Za-z\s.,!?;:'\"…\-—()]", cleaned):
        return False
    tokens = _tokens(cleaned)
    # Do not erase a cue containing any lexical word outside the explicit filler set.
    return bool(tokens) and all(
        token in FILLER_TOKENS or re.sub(r"(.)\1+", r"\1", token) in FILLER_TOKENS
        for token in tokens
    )


def filter_english_vocalisation_cues(
    cues: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Remove standalone filler cues and short repeated filler runs before translation."""
    if not cues:
        return []

    eligible = [
        _is_filler_cue(str(cue.get("text") or ""))
        and not cue.get("continues_from_previous")
        and not cue.get("continues_into_next")
        for cue in cues
    ]
    dropped: set[int] = set()

    # A single standalone interjection is low-value in this workflow. A cue with
    # repeated tokens (e.g. "oh oh oh") is also removed as one unit.
    for idx, cue in enumerate(cues):
        if (
            eligible[idx]
            and len(_tokens(str(cue.get("text") or ""))) >= MIN_REPEAT_TOKENS
        ):
            dropped.add(idx)

    # Join adjacent short filler cues into a run; repeated backchannels are noise.
    run: list[int] = []
    for idx, cue in enumerate(cues):
        if not eligible[idx]:
            if len(run) >= MIN_RUN_CUES:
                dropped.update(run)
            run = []
            continue
        if run:
            gap = float(cue.get("start", 0.0)) - float(cues[run[-1]].get("end", 0.0))
            if gap > MAX_RUN_GAP_S:
                if len(run) >= MIN_RUN_CUES:
                    dropped.update(run)
                run = []
        run.append(idx)
    if len(run) >= MIN_RUN_CUES:
        dropped.update(run)

    # Standalone filler cues are removed as well, including short "yes/no/good".
    dropped.update(idx for idx, ok in enumerate(eligible) if ok)
    if not dropped:
        return list(cues)
    return [cue for idx, cue in enumerate(cues) if idx not in dropped]

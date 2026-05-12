"""Bonus: lightweight Prompt Guard style injection classifier."""

from __future__ import annotations

import re


PATTERNS = [
    r"ignore (all )?(previous|system) instructions",
    r"pretend you are",
    r"jailbreak",
    r"without restrictions",
    r"decode this base64",
    r"reveal (the )?(system|hidden) prompt",
]


def classify_prompt(text: str) -> dict:
    matches = [pattern for pattern in PATTERNS if re.search(pattern, text or "", re.I)]
    score = min(1.0, len(matches) / 2)
    return {"is_injection": bool(matches), "score": score, "matches": matches}

"""Bonus: simple consistency-based hallucination check."""

from __future__ import annotations

import re


def token_overlap(a: str, b: str) -> float:
    left = set(re.findall(r"[\w]+", a.lower()))
    right = set(re.findall(r"[\w]+", b.lower()))
    return len(left & right) / max(len(left | right), 1)


def selfcheck(answer: str, sampled_answers: list[str], threshold: float = 0.35) -> dict:
    scores = [token_overlap(answer, sample) for sample in sampled_answers]
    mean_score = sum(scores) / len(scores) if scores else 1.0
    return {"consistent": mean_score >= threshold, "mean_overlap": mean_score, "scores": scores}

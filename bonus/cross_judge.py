"""Bonus: cross-judge aggregation protocol."""

from __future__ import annotations

from collections import Counter


def aggregate_judges(results: list[str]) -> dict:
    normalized = [r if r in {"A", "B", "tie"} else "tie" for r in results]
    counts = Counter(normalized)
    winner, votes = counts.most_common(1)[0]
    confidence = votes / len(normalized) if normalized else 0.0
    return {"winner": winner, "confidence": confidence, "votes": dict(counts)}

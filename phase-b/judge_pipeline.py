"""LLM-as-judge helpers for Lab 24 Phase B."""

from __future__ import annotations

import json
from typing import Any


PAIRWISE_TEMPLATE = """You are an impartial evaluator. Compare two answers to the same question.

Question: {question}
Answer A: {answer_a}
Answer B: {answer_b}

Rate based on:
- Factual accuracy
- Relevance to question
- Conciseness

Output JSON only:
{{"winner": "A" or "B" or "tie", "reason": "..."}}
"""

ABSOLUTE_TEMPLATE = """Score the answer on 4 dimensions, each 1-5 scale:

1. Factual accuracy (1=many errors, 5=fully accurate)
2. Relevance (1=off-topic, 5=directly answers)
3. Conciseness (1=verbose, 5=appropriately brief)
4. Helpfulness (1=unclear, 5=actionable)

Question: {question}
Answer: {answer}

Output JSON only:
{{"accuracy": int, "relevance": int, "conciseness": int, "helpfulness": int, "overall": float}}
"""


def parse_judge_output(text: str) -> dict[str, Any]:
    cleaned = text.replace("```json", "").replace("```", "").strip()
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        return {"winner": "tie", "reason": "Parse error: judge returned non-JSON"}
    if "winner" in parsed:
        winner = str(parsed["winner"]).strip().lower()
        parsed["winner"] = "tie" if winner not in {"a", "b", "tie"} else winner.upper() if winner in {"a", "b"} else "tie"
    return parsed


def _invoke_content(llm, prompt: str) -> str:
    out = llm.invoke(prompt)
    return getattr(out, "content", str(out))


def pairwise_judge_with_swap(question: str, ans1: str, ans2: str, judge_llm) -> dict[str, str]:
    prompt = PAIRWISE_TEMPLATE.format(question=question, answer_a=ans1, answer_b=ans2)
    run1 = parse_judge_output(_invoke_content(judge_llm, prompt))

    prompt = PAIRWISE_TEMPLATE.format(question=question, answer_a=ans2, answer_b=ans1)
    run2 = parse_judge_output(_invoke_content(judge_llm, prompt))
    run2_original = dict(run2)
    if run2.get("winner") == "A":
        run2["winner"] = "B"
    elif run2.get("winner") == "B":
        run2["winner"] = "A"

    final = run1.get("winner", "tie") if run1.get("winner") == run2.get("winner") else "tie"
    return {
        "winner_after_swap": final,
        "run1_winner": run1.get("winner", "tie"),
        "run2_winner": run2.get("winner", "tie"),
        "run1_reason": run1.get("reason", ""),
        "run2_reason": run2_original.get("reason", ""),
    }


def absolute_score(question: str, answer: str, judge_llm) -> dict[str, Any]:
    prompt = ABSOLUTE_TEMPLATE.format(question=question, answer=answer)
    parsed = parse_judge_output(_invoke_content(judge_llm, prompt))
    dims = ["accuracy", "relevance", "conciseness", "helpfulness"]
    for dim in dims:
        parsed[dim] = int(parsed.get(dim, 3))
    parsed["overall"] = sum(parsed[dim] for dim in dims) / 4
    return parsed

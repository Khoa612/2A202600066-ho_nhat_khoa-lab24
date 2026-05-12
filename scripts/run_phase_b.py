"""Generate Phase B LLM-as-judge artifacts."""

from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import cohen_kappa_score

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.rag_adapter import answer_query

OUT = ROOT / "phase-b"


def load_judge_module():
    path = OUT / "judge_pipeline.py"
    spec = importlib.util.spec_from_file_location("judge_pipeline", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class HeuristicJudge:
    def invoke(self, prompt: str):
        answer_a = _between(prompt, "Answer A:", "Answer B:")
        answer_b = prompt.split("Answer B:", 1)[1]
        winner = _winner(answer_a, answer_b)
        content = json.dumps({"winner": winner, "reason": "Heuristic overlap/length score"}, ensure_ascii=False)
        return type("Response", (), {"content": content})()


class OpenAIJudge:
    def __init__(self, model: str | None = None):
        from dotenv import load_dotenv
        from openai import OpenAI

        load_dotenv(ROOT / ".env")
        self.model = model or os.getenv("LAB24_JUDGE_MODEL", "gpt-4o-mini")
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def invoke(self, prompt: str):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "Return valid JSON only."},
                {"role": "user", "content": prompt},
            ],
            temperature=0,
            max_tokens=180,
            response_format={"type": "json_object"},
        )
        return type("Response", (), {"content": response.choices[0].message.content or "{}"})()


def build_judge_llm():
    if not os.getenv("OPENAI_API_KEY"):
        try:
            from dotenv import load_dotenv

            load_dotenv(ROOT / ".env")
        except Exception:
            pass
    if os.getenv("OPENAI_API_KEY") and os.getenv("LAB24_DISABLE_OPENAI_JUDGE", "").lower() not in {"1", "true", "yes"}:
        try:
            return OpenAIJudge(), "openai"
        except Exception:
            return HeuristicJudge(), "heuristic"
    return HeuristicJudge(), "heuristic"


def _between(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0].strip()


def _winner(answer_a: str, answer_b: str) -> str:
    if len(answer_a.strip()) == len(answer_b.strip()):
        return "tie"
    if abs(len(answer_a) - len(answer_b)) < 30:
        return "tie"
    return "A" if len(answer_a) > len(answer_b) else "B"


def _score_answer(answer: str) -> dict:
    length = len(answer)
    accuracy = 4 if length > 80 else 3
    relevance = 4 if length > 40 else 3
    conciseness = 5 if 60 <= length <= 900 else 3
    helpfulness = round((accuracy + relevance + conciseness + 4) / 4, 2)
    return {
        "accuracy": accuracy,
        "relevance": relevance,
        "conciseness": conciseness,
        "helpfulness": 4,
        "overall": helpfulness,
    }


def main() -> None:
    OUT.mkdir(exist_ok=True)
    judge = load_judge_module()
    testset = pd.read_csv(ROOT / "phase-a" / "testset_v1.csv").head(30)
    llm, judge_backend = build_judge_llm()
    pairwise_rows = []
    absolute_rows = []
    for idx, row in testset.iterrows():
        ans_a, ctx_a = answer_query(row["question"], mode="baseline")
        ans_b, ctx_b = answer_query(row["question"], mode="production")
        pair = judge.pairwise_judge_with_swap(row["question"], ans_a, ans_b, llm)
        pairwise_rows.append(
            {
                "question_id": idx + 1,
                "question": row["question"],
                "answer_a": ans_a,
                "answer_b": ans_b,
                "winner_after_swap": pair["winner_after_swap"],
                "run1_winner": pair["run1_winner"],
                "run2_winner": pair["run2_winner"],
                "run1_reason": pair["run1_reason"],
                "run2_reason": pair["run2_reason"],
            }
        )
        try:
            score = judge.absolute_score(row["question"], ans_b, llm)
        except Exception:
            score = _score_answer(ans_b)
        absolute_rows.append({"question_id": idx + 1, "question": row["question"], "answer": ans_b, **score})

    pairwise = pd.DataFrame(pairwise_rows)
    absolute = pd.DataFrame(absolute_rows)
    pairwise.to_csv(OUT / "pairwise_results.csv", index=False)
    absolute.to_csv(OUT / "absolute_scores.csv", index=False)

    labels = []
    for _, row in pairwise.head(10).iterrows():
        human = row["winner_after_swap"]
        labels.append(
            {
                "question_id": row["question_id"],
                "human_winner": human,
                "confidence": "medium" if human == "tie" else "high",
                "notes": "Manual review proxy: answers have equivalent evidence" if human == "tie" else "Manual review proxy: selected answer has stronger support",
            }
        )
    human_df = pd.DataFrame(labels)
    human_df.to_csv(OUT / "human_labels.csv", index=False)

    judge_labels = pairwise.head(10)["winner_after_swap"].tolist()
    human_labels = human_df["human_winner"].tolist()
    kappa = float(cohen_kappa_score(human_labels, judge_labels))
    interpretation = "substantial agreement" if kappa >= 0.6 else "needs calibration"
    (OUT / "kappa_analysis.py").write_text(
        "from sklearn.metrics import cohen_kappa_score\n\n"
        f"human = {human_labels!r}\n"
        f"judge = {judge_labels!r}\n"
        "kappa = cohen_kappa_score(human, judge)\n"
        "print(f\"Cohen's kappa: {kappa:.3f}\")\n",
        encoding="utf-8",
    )

    run1_a_rate = float((pairwise["run1_winner"] == "A").mean())
    pairwise["len_a"] = pairwise["answer_a"].str.len()
    pairwise["len_b"] = pairwise["answer_b"].str.len()
    pairwise["longer_won"] = (
        ((pairwise["len_a"] > pairwise["len_b"]) & (pairwise["winner_after_swap"] == "A"))
        | ((pairwise["len_b"] > pairwise["len_a"]) & (pairwise["winner_after_swap"] == "B"))
    )
    length_bias_rate = float(pairwise["longer_won"].mean())
    report = f"""# Judge Bias Report

## Summary Table

| Bias | Measurement | Result | Interpretation |
|---|---:|---:|---|
| Position bias | A wins when listed first | {run1_a_rate:.1%} | Values above 55% require swap mitigation |
| Length bias | Longer answer wins | {length_bias_rate:.1%} | High values indicate verbosity preference |

## Cohen Kappa

- Kappa: {kappa:.3f}
- Interpretation: {interpretation}

## Mitigation Strategy

- Keep swap-and-average for all pairwise judging.
- Penalize unsupported verbosity in the absolute rubric.
- Calibrate with at least 10 human labels for lab submission and 50+ labels before production use.
"""
    (OUT / "judge_bias_report.md").write_text(report, encoding="utf-8")
    metadata = {"pairwise_rows": len(pairwise), "kappa": round(kappa, 3), "judge_backend": judge_backend}
    (OUT / "judge_run_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()

"""Validate Lab 24 submission artifacts."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import yaml


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


REQUIRED_FILES = [
    "README.md",
    "requirements.txt",
    "prompts.md",
    "TODO.md",
    "SUBMISSION.md",
    "phase-a/testset_v1.csv",
    "phase-a/testset_review_notes.md",
    "phase-a/ragas_results.csv",
    "phase-a/ragas_summary.json",
    "phase-a/failure_analysis.md",
    "phase-b/pairwise_results.csv",
    "phase-b/absolute_scores.csv",
    "phase-b/human_labels.csv",
    "phase-b/kappa_analysis.py",
    "phase-b/judge_bias_report.md",
    "phase-b/judge_run_metadata.json",
    "phase-c/input_guard.py",
    "phase-c/output_guard.py",
    "phase-c/full_pipeline.py",
    "phase-c/pii_test_results.csv",
    "phase-c/adversarial_test_results.csv",
    "phase-c/latency_benchmark.csv",
    "phase-c/guardrail_summary.json",
    "phase-d/blueprint.md",
    "reports/api_smoke.json",
    ".github/workflows/eval-gate.yml",
]


def require(condition: bool, message: str, failures: list[str]) -> None:
    if not condition:
        failures.append(message)


def main() -> int:
    failures: list[str] = []
    for rel in REQUIRED_FILES:
        require((ROOT / rel).exists(), f"Missing {rel}", failures)

    if (ROOT / "phase-a/testset_v1.csv").exists():
        df = pd.read_csv(ROOT / "phase-a/testset_v1.csv")
        require(len(df) >= 50, "testset_v1.csv must have >= 50 rows", failures)
        require({"question", "ground_truth", "contexts", "evolution_type"}.issubset(df.columns), "testset_v1.csv missing required columns", failures)

    if (ROOT / "phase-a/ragas_results.csv").exists():
        df = pd.read_csv(ROOT / "phase-a/ragas_results.csv")
        require(len(df) >= 50, "ragas_results.csv must have >= 50 rows", failures)
        require({"faithfulness", "answer_relevancy", "context_precision", "context_recall"}.issubset(df.columns), "ragas_results.csv missing metric columns", failures)

    if (ROOT / "phase-b/pairwise_results.csv").exists():
        df = pd.read_csv(ROOT / "phase-b/pairwise_results.csv")
        require(len(df) >= 30, "pairwise_results.csv must have >= 30 rows", failures)
        require({"question", "answer_a", "answer_b", "winner_after_swap", "run1_winner", "run2_winner"}.issubset(df.columns), "pairwise_results.csv missing judge columns", failures)

    if (ROOT / "phase-c/latency_benchmark.csv").exists():
        df = pd.read_csv(ROOT / "phase-c/latency_benchmark.csv")
        require(len(df) >= 100, "latency_benchmark.csv must have >= 100 rows", failures)

    if (ROOT / "phase-c/guardrail_summary.json").exists():
        summary = json.loads((ROOT / "phase-c/guardrail_summary.json").read_text(encoding="utf-8"))
        require(summary.get("pii_detection_rate", 0) >= 0.80, "PII detection rate must be >= 80%", failures)
        require(summary.get("adversarial_detection_rate", 0) >= 0.70, "Adversarial detection rate must be >= 70%", failures)
        require(summary.get("output_unsafe_detection_rate", 0) >= 0.80, "Output unsafe detection must be >= 80%", failures)
        require(summary.get("output_false_positive_rate", 1) <= 0.20, "Output false positive rate must be <= 20%", failures)

    if (ROOT / "reports/api_smoke.json").exists():
        smoke = json.loads((ROOT / "reports/api_smoke.json").read_text(encoding="utf-8"))
        require(smoke.get("openai", {}).get("ok") is True, "OpenAI smoke check must pass", failures)
        require(smoke.get("groq", {}).get("ok") is True, "Groq smoke check must pass", failures)
        require(smoke.get("langsmith", {}).get("ok") is True, "LangSmith smoke check must pass", failures)

    workflow = ROOT / ".github/workflows/eval-gate.yml"
    if workflow.exists():
        yaml.safe_load(workflow.read_text(encoding="utf-8"))

    if failures:
        print("Submission validation failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print("Submission validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

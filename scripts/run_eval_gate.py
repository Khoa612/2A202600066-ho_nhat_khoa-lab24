"""Fail CI when RAGAS summary metrics are below thresholds."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def check_thresholds(summary: dict, thresholds: dict[str, float]) -> None:
    failures = []
    for metric, threshold in thresholds.items():
        value = float(summary.get(metric, 0.0))
        if value < threshold:
            failures.append(f"{metric}={value:.3f} < {threshold:.3f}")
    if failures:
        print("Eval gate failed:")
        for failure in failures:
            print(f"- {failure}")
        raise SystemExit(1)
    print("Eval gate passed.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--summary", required=True)
    parser.add_argument("--faithfulness", type=float, default=0.75)
    parser.add_argument("--answer-relevancy", type=float, default=0.70)
    parser.add_argument("--context-precision", type=float, default=0.60)
    parser.add_argument("--context-recall", type=float, default=0.65)
    args = parser.parse_args(argv)

    summary = json.loads(Path(args.summary).read_text(encoding="utf-8"))
    check_thresholds(
        summary,
        {
            "faithfulness": args.faithfulness,
            "answer_relevancy": args.answer_relevancy,
            "context_precision": args.context_precision,
            "context_recall": args.context_recall,
        },
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

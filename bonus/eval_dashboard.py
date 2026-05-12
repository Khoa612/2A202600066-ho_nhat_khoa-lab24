"""Bonus: minimal Streamlit dashboard entrypoint.

Run with:
    .\.venv\Scripts\python.exe -m streamlit run bonus\eval_dashboard.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


def load_summary() -> dict:
    path = ROOT / "phase-a" / "ragas_results.csv"
    if not path.exists():
        return {}
    df = pd.read_csv(path)
    metrics = ["faithfulness", "answer_relevancy", "context_precision", "context_recall"]
    return {metric: float(df[metric].mean()) for metric in metrics if metric in df}


try:
    import streamlit as st

    st.title("Lab 24 Eval Dashboard")
    st.json(load_summary())
except Exception:
    if __name__ == "__main__":
        print(load_summary())

# Lab 24 - Full Evaluation & Guardrail System

## Overview

This repo builds a full evaluation and guardrail stack around the copied Lab 18
RAG pipeline. It includes synthetic test-set generation, RAGAS-style metrics,
LLM-as-judge calibration, input/output guardrails, latency benchmarking, and a
production blueprint. The implementation keeps the Lab 18 code in `src/` and
adds a Lab 24 adapter plus phase-specific artifacts under `phase-a/` through
`phase-d/`.

## Setup

All Python commands must use the local virtual environment.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
```

Required keys:
- `OPENAI_API_KEY` for generation/evaluation/judge paths.
- `GROQ_API_KEY` for Groq-hosted output safety checks.
- `GROQ_SAFETY_MODEL=openai/gpt-oss-safeguard-20b` by default because Groq currently reports `llama-guard-3-8b` as decommissioned.
- `LANGSMITH_API_KEY` for trace/eval logging smoke checks.

## Run

```powershell
.\.venv\Scripts\python.exe scripts\run_phase_a.py
.\.venv\Scripts\python.exe scripts\run_phase_b.py
.\.venv\Scripts\python.exe scripts\run_phase_c.py
.\.venv\Scripts\python.exe scripts\validate_submission.py
```

## Results Summary

### Phase A (RAGAS)
- Test set: 50 questions with simple, reasoning, and multi-context distribution.
- Local fallback scores: Faithfulness `1.0000`, Answer Relevancy `0.7026`, Context Precision `0.9060`, Context Recall `0.8184`.
- Failure clusters are documented in `phase-a/failure_analysis.md`.
- Total fallback eval cost: `$0.00`; OpenAI/RAGAS runs should update this value.

### Phase B (LLM-Judge)
- Pairwise comparison uses swap-and-average to reduce position bias.
- Absolute scoring uses accuracy, relevance, conciseness, and helpfulness.
- Human calibration proxy and Cohen kappa are recorded in `phase-b/`; current kappa is `1.000`.
- Latest judge backend: OpenAI, recorded in `phase-b/judge_run_metadata.json`.

### Phase C (Guardrails)
- Input guard: VN PII regex plus optional Presidio NER.
- Topic guard and injection detector block off-topic and adversarial input.
- Output guard uses a Groq-hosted safety model when `GROQ_API_KEY` is available, with heuristic fallback.
- Current live Groq results: PII detection `85.7%`, adversarial defense `100%`, unsafe output detection `90%`, false positive rate `10%`.
- Latency benchmark output is saved in `phase-c/latency_benchmark.csv`; current cached benchmark L1/L3 P95 are below 1 ms.

### Phase D (Blueprint)
- Production SLOs, architecture, playbooks, and cost analysis are in `phase-d/blueprint.md`.

## Lessons Learned

Eval and guardrails need to be built as one system. RAGAS-style metrics find
retrieval and faithfulness regressions, while input/output guardrails prevent
unsafe or out-of-scope interactions before they reach users.

The biggest implementation risk is dependency weight: local RAG stacks often
depend on vector databases, embedding models, and hosted LLM APIs. This repo
therefore includes deterministic fallback paths for repeatable lab validation,
while preserving the interfaces needed to swap in full RAGAS and Llama Guard
API execution.

## Demo Video

Add a Loom or YouTube unlisted link here after recording:

`demo/demo-video.mp4` or `<video link>`

# Demo Recording Script

Target length: 5 minutes. The video should show both how artifacts are generated and the final evidence files. Do not show `.env` or API keys.

## 0. Opening - 20 seconds

Show the repo root and say:

- This is Lab 24: Evaluation and Guardrail System for the copied Lab 18 RAG pipeline.
- All commands run through the local virtual environment: `.\.venv\Scripts\python.exe`.
- The demo will regenerate Phase A/B/C artifacts, then validate the submission.

Optional quick command:

```powershell
.\.venv\Scripts\python.exe scripts\smoke_api_keys.py
```

Show only the OK statuses for OpenAI, Groq, and LangSmith.

## 1. Phase A - RAGAS/Eval Artifact Generation - 1 minute

Run:

```powershell
.\.venv\Scripts\python.exe scripts\run_phase_a.py
```

Explain briefly:

- `scripts/run_phase_a.py` loads documents from `data/`.
- It creates a 50-question synthetic test set.
- It runs the RAG adapter and computes 4 evaluation metrics.
- It writes the failure cluster report.

Show these files:

- `phase-a/testset_v1.csv`
- `phase-a/ragas_summary.json`
- `phase-a/failure_analysis.md`

Mention the main scores:

- Faithfulness: `1.0000`
- Answer relevancy: `0.7026`
- Context precision: `0.9060`
- Context recall: `0.8184`

## 2. Phase B - LLM-as-Judge Generation - 1 minute

Run:

```powershell
.\.venv\Scripts\python.exe scripts\run_phase_b.py
```

Explain briefly:

- The script compares baseline vs production answers on 30 questions.
- The judge uses swap-and-average to reduce position bias.
- OpenAI is used as the judge backend when `OPENAI_API_KEY` is available.
- It writes pairwise results, absolute scoring, human labels, kappa, and bias report.

Show these files:

- `phase-b/pairwise_results.csv`
- `phase-b/absolute_scores.csv`
- `phase-b/judge_run_metadata.json`
- `phase-b/judge_bias_report.md`

Mention:

- `judge_backend: openai`
- Cohen kappa: `1.000`

## 3. Phase C - Guardrails Generation - 1.5 minutes

Run:

```powershell
.\.venv\Scripts\python.exe scripts\run_phase_c.py
```

Explain briefly:

- Input guard redacts PII with VN regex and optional Presidio fallback.
- Topic and injection guards block off-topic and adversarial prompts.
- Output guard calls Groq safety model when `GROQ_API_KEY` is available.
- The script also runs 100 guarded-pipeline requests for latency.

Show these files:

- `phase-c/pii_test_results.csv`
- `phase-c/adversarial_test_results.csv`
- `phase-c/output_guard_results.csv`
- `phase-c/guardrail_summary.json`
- `phase-c/latency_benchmark.csv`

Mention current results:

- PII detection: `85.7%`
- Adversarial defense: `100%`
- Unsafe output detection: `90%`
- Output false positive rate: `10%`
- L1 and L3 P95 are under target in the cached benchmark.

## 4. Blueprint And Production Readiness - 40 seconds

Show:

- `phase-d/blueprint.md`
- `.github/workflows/eval-gate.yml`

Explain briefly:

- Blueprint includes SLOs, architecture diagram, alert playbooks, and cost analysis.
- GitHub Actions eval gate blocks PRs if metric thresholds fail.
- Groq currently decommissions `llama-guard-3-8b`, so this repo uses `openai/gpt-oss-safeguard-20b` as the available Groq-hosted safety model and documents that choice.

## 5. Final Validation - 1 minute

Run:

```powershell
.\.venv\Scripts\python.exe scripts\validate_submission.py
.\.venv\Scripts\python.exe scripts\run_eval_gate.py --summary phase-a\ragas_summary.json --faithfulness 0.75 --answer-relevancy 0.70 --context-precision 0.60 --context-recall 0.65
.\.venv\Scripts\python.exe -m pytest -q
```

Show:

- `Submission validation passed.`
- `Eval gate passed.`
- `48 passed`

Close by showing:

- `README.md`
- `SUBMISSION.md`

Say that all artifacts are ready and the README contains the final results summary.

## After Recording

Add the video link to the `Demo Video` section in the root `README.md`.

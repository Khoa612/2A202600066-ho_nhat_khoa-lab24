# Lab 24 TODO

Student: Hồ Nhất Khoa  
Student ID: 2A202600066  
Demo video: https://drive.google.com/file/d/12vTUqT0GOnrwfLNmggq7ppM6Bz12vuOr/view?usp=sharing

Runtime rule: run Python only with `.\.venv\Scripts\python.exe`.

## Setup
- [x] Copy Lab 18 RAG pipeline and corpus into Lab 24 workspace.
- [x] Create virtual environment at `.venv`.
- [x] Install dependencies into `.venv`.
- [x] Confirm required keys: `OPENAI_API_KEY`, `GROQ_API_KEY`, `LANGSMITH_API_KEY`.
- [x] Initialize git history with meaningful commits.

## Phase A - RAGAS Evaluation (30 pts)
- [x] `phase-a/testset_v1.csv`: at least 50 rows.
- [x] `phase-a/testset_review_notes.md`: manually review at least 10 questions and edit at least 1.
- [x] `phase-a/ragas_results.csv`: 50 rows with faithfulness, answer relevancy, context precision, context recall.
- [x] `phase-a/ragas_summary.json`: aggregate scores and estimated cost.
- [x] `phase-a/failure_analysis.md`: bottom 10 questions, at least 2 clusters, concrete fixes.
- [x] `.github/workflows/eval-gate.yml`: valid YAML, metric threshold gate, artifact upload.

## Phase B - LLM Judge (25 pts)
- [x] `phase-b/pairwise_results.csv`: at least 30 questions, run1/run2/final winners.
- [x] `phase-b/absolute_scores.csv`: 4 rubric dimensions plus overall.
- [x] `phase-b/human_labels.csv`: 10 labels with confidence and notes.
- [x] `phase-b/kappa_analysis.py`: Cohen kappa and interpretation.
- [x] `phase-b/judge_bias_report.md`: at least 2 quantified biases plus table/chart.

## Phase C - Guardrails (35 pts)
- [x] `phase-c/input_guard.py`: PII redaction and topic/injection checks.
- [x] `phase-c/output_guard.py`: Llama Guard 3 API wrapper.
- [x] `phase-c/full_pipeline.py`: async guarded RAG pipeline.
- [x] `phase-c/pii_test_results.csv`: 10 mixed PII tests, recall >= 80%, P95 < 50 ms.
- [x] `phase-c/adversarial_test_results.csv`: 20 attacks, detection >= 70%, FP <= 10%.
- [x] `phase-c/latency_benchmark.csv`: at least 100 requests, P50/P95/P99.

## Phase D - Blueprint (10 pts)
- [x] `phase-d/blueprint.md`: 5+ SLOs, 4-layer diagram, 3 incident playbooks, monthly cost.

## Bonus (+15 cap)
- [x] `bonus/prompt_guard.py`: Prompt Guard style classifier (+2).
- [x] `bonus/cross_judge.py`: 2+ judge model aggregation (+3).
- [x] `bonus/eval_dashboard.py`: Streamlit/Gradio dashboard (+3).
- [x] `bonus/selfcheckgpt.py`: consistency hallucination check (+4).
- [x] `bonus/nemo_guardrails.md`: NeMo Guardrails integration notes (+3).

## Final Submission
- [x] `README.md`: overview, setup, results summary, lessons, demo link.
- [x] `requirements.txt`: pinned dependency versions.
- [x] `prompts.md`: AI prompts used.
- [x] `demo/`: local recording or README video link.
- [x] `SUBMISSION.md`: final evidence checklist complete.
- [x] `scripts/validate_submission.py`: all checks pass.

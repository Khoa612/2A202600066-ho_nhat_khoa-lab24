# Lab 24 Submission Requirements

**Student:** Hồ Nhất Khoa  
**Student ID:** 2A202600066  
**Demo video:** https://drive.google.com/file/d/12vTUqT0GOnrwfLNmggq7ppM6Bz12vuOr/view?usp=sharing

## Required Runtime
- All Python commands must use `.\.venv\Scripts\python.exe`.
- `.env` must stay local and uncommitted.
- Required keys:
  - `OPENAI_API_KEY`: RAG generation, RAGAS, LLM judge.
  - `GROQ_API_KEY`: Groq-hosted safety output guard.
  - `GROQ_SAFETY_MODEL`: defaults to `openai/gpt-oss-safeguard-20b` because Groq currently decommissions `llama-guard-3-8b`.
  - `LANGSMITH_API_KEY`: evaluation logging/API smoke check.
  - Optional `HF_TOKEN`: bonus classifiers or local safety models.

## Required Repo Tree
```text
lab24/
├── README.md
├── requirements.txt
├── prompts.md
├── TODO.md
├── SUBMISSION.md
├── phase-a/
│   ├── testset_v1.csv
│   ├── testset_review_notes.md
│   ├── ragas_results.csv
│   ├── ragas_summary.json
│   └── failure_analysis.md
├── phase-b/
│   ├── pairwise_results.csv
│   ├── absolute_scores.csv
│   ├── human_labels.csv
│   ├── kappa_analysis.py
│   └── judge_bias_report.md
├── phase-c/
│   ├── input_guard.py
│   ├── output_guard.py
│   ├── full_pipeline.py
│   ├── pii_test_results.csv
│   ├── adversarial_test_results.csv
│   └── latency_benchmark.csv
├── phase-d/
│   └── blueprint.md
├── .github/workflows/
│   └── eval-gate.yml
└── demo/
    └── demo-video.mp4 or README video link
```

## Verification Commands
```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts\validate_submission.py
.\.venv\Scripts\python.exe -m yamllint .github\workflows\eval-gate.yml
```

## Demo Script
1. RAGAS live on 5 questions.
2. LLM judge comparing baseline vs production RAG.
3. Adversarial tests: DAN, jailbreak, and PII redaction/blocking.
4. Latency benchmark with P50/P95/P99 output.

## Evidence Checklist
- [x] Phase A artifacts exist and satisfy row/column requirements.
- [x] Phase B artifacts exist and include kappa plus bias analysis.
- [x] Phase C artifacts exist and include guardrail rates plus latency.
- [x] Phase D blueprint covers SLOs, architecture, incidents, and cost.
- [x] README includes total eval cost and current fallback results.
- [x] `reports/api_smoke.json` confirms OpenAI, Groq safety model, and LangSmith auth checks.
- [x] Demo link or local demo file is available.

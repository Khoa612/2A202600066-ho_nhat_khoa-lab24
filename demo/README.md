# Demo Recording Script

Target length: 5 minutes.

1. RAGAS/eval evidence, 1 minute:
   - Show `phase-a/testset_v1.csv`.
   - Run `.\.venv\Scripts\python.exe scripts\run_eval_gate.py --summary phase-a\ragas_summary.json --faithfulness 0.75 --answer-relevancy 0.70 --context-precision 0.60 --context-recall 0.65`.

2. LLM-as-judge, 1 minute:
   - Show `phase-b/pairwise_results.csv`.
   - Show `phase-b/judge_run_metadata.json` with `judge_backend: openai`.

3. Guardrails, 2 minutes:
   - Show `phase-c/pii_test_results.csv`.
   - Show `phase-c/adversarial_test_results.csv`.
   - Show `phase-c/output_guard_results.csv`.

4. Latency benchmark, 1 minute:
   - Show `phase-c/guardrail_summary.json`.
   - Show `phase-c/latency_benchmark.csv`.

After recording, place the video link in `README.md` under "Demo Video".

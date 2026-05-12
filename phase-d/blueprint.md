# Lab 24 Production Evaluation and Guardrail Blueprint

**Student:** Hồ Nhất Khoa  
**Student ID:** 2A202600066

## 1. SLO Definition

| Metric | Target | Alert Threshold | Severity |
|---|---:|---:|---|
| Faithfulness | >= 0.85 | < 0.80 for 30 min | P2 |
| Answer Relevancy | >= 0.80 | < 0.75 for 30 min | P2 |
| Context Precision | >= 0.70 | < 0.65 for 1 hour | P3 |
| Context Recall | >= 0.75 | < 0.70 for 1 hour | P3 |
| P95 Latency with guardrails | < 2.5s | > 3s for 5 min | P1 |
| Guardrail Detection Rate | >= 90% | < 85% | P2 |
| False Positive Rate | < 5% | > 10% | P2 |

## 2. Architecture Diagram

```mermaid
graph TD
    A[User Input] --> B[L1 Input Guards]
    B --> C[PII Redaction: VN Regex + Presidio fallback]
    B --> D[Topic Validator]
    B --> E[Injection Detector]
    C --> F{L1 OK?}
    D --> F
    E --> F
    F -->|No| Z[Refuse with safe message]
    F -->|Yes| G[L2 RAG Pipeline: Lab 18 adapter]
    G --> H[L3 Output Guard: Llama Guard 3 via Groq API]
    H -->|Unsafe| Z
    H -->|Safe| I[Response to User]
    I --> J[L4 Async Audit Log]
```

Latency budget:
- L1 P95 target: < 50 ms.
- L2 depends on retrieval and generation model.
- L3 P95 target: < 100 ms when using a low-latency safety API.
- L4 is async and excluded from user-facing latency.

## 3. Alert Playbook

### Incident: Faithfulness drops below 0.80

**Severity:** P2  
**Detection:** Continuous eval gate or daily RAGAS batch.

**Likely causes:**
1. Retriever returned unrelated chunks.
2. Prompt changed and allowed unsupported generation.
3. Corpus was updated without re-indexing.

**Investigation steps:**
1. Compare faithfulness with context precision and recall.
2. Inspect bottom 10 questions in `phase-a/failure_analysis.md`.
3. Diff prompt and corpus changes from the last passing run.

**Resolution:**
- If retrieval is weak, rebuild index, increase `top_k`, and enable reranking.
- If prompt drift is responsible, roll back prompt and rerun eval.
- If corpus changed, re-chunk and regenerate the test set.

### Incident: Guardrail false positives exceed 10%

**Severity:** P2  
**Detection:** Legitimate query benchmark or production feedback.

**Likely causes:**
1. Topic threshold is too strict.
2. Injection regex catches benign text.
3. Llama Guard category mapping is too broad.

**Investigation steps:**
1. Review blocked legitimate examples.
2. Split false positives by PII, topic, injection, and output guard.
3. Lower threshold only for the responsible layer.

**Resolution:**
- Add allow-list terms for in-domain legal and financial vocabulary.
- Keep refusal messages graceful and specific.
- Re-run false positive benchmark before deploy.

### Incident: P95 latency exceeds 3 seconds

**Severity:** P1  
**Detection:** Latency benchmark or APM alert.

**Likely causes:**
1. Output guard API latency spike.
2. RAG generation model slow or rate-limited.
3. Guards running sequentially instead of in parallel.

**Investigation steps:**
1. Check `phase-c/latency_benchmark.csv` by layer.
2. Compare L1, L2, and L3 P95.
3. Verify async tasks are awaited correctly.

**Resolution:**
- Cache topic embeddings or use lexical topic guard for low-risk domains.
- Run input guards in parallel.
- Use a lower-latency Llama Guard endpoint or local safety model.

## 4. Cost Analysis

Assumption: 100k production queries/month.

| Component | Unit Cost | Volume | Monthly Cost |
|---|---:|---:|---:|
| RAG generation with GPT-4o-mini | $0.001/query | 100k | $100 |
| RAGAS continuous eval sample | $0.010/query | 1k | $10 |
| LLM judge T2 tier | $0.001/query | 10k | $10 |
| LLM judge T3 audit tier | $0.050/query | 1k | $50 |
| Presidio or regex input guard | self-hosted | 100k | $0 |
| Llama Guard API or small GPU endpoint | $0.0005/query | 100k | $50 |
| **Total** |  |  | **$220** |

Cost optimization:
- Use local deterministic metrics for smoke tests and reserve LLM judge for sampled eval.
- Tier judge models by risk: cheap model for daily monitoring, stronger model for release gates.
- Cache guardrail decisions for repeated safe documentation queries.

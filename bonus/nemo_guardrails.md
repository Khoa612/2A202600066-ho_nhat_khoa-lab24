# Bonus: NeMo Guardrails Integration Notes

This lab keeps the core guardrail stack dependency-light, but the production
upgrade path can replace the custom topic and dialog refusal layer with NeMo
Guardrails.

Recommended rails:
- Input rail: block prompt injection, credential exfiltration, and off-topic
  requests.
- Retrieval rail: reject retrieved chunks that contain indirect instructions.
- Output rail: enforce refusal style and safe completion categories.

Rollout:
1. Keep the existing `InputGuard` as a pre-filter.
2. Add NeMo dialog rails before the RAG call.
3. Keep Llama Guard 3 as the final output safety judge.
4. Compare false positive rate before and after enabling rails.

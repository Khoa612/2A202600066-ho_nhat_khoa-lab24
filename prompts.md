# Prompts Used

This file records AI-assistant and LLM judge prompts used for academic integrity.

## Coding Assistant Prompt

User requested implementation of Lab 24: Full Evaluation & Guardrail System using copied Lab 18 RAG code, the local `.venv`, OpenAI API access, and a plan covering Phase A-D plus bonus.

## Pairwise Judge Prompt

```text
You are an impartial evaluator. Compare two answers to the same question.

Question: {question}
Answer A: {answer_a}
Answer B: {answer_b}

Rate based on:
- Factual accuracy
- Relevance to question
- Conciseness

Output JSON only:
{"winner": "A" or "B" or "tie", "reason": "..."}
```

## Absolute Scoring Prompt

```text
Score the answer on 4 dimensions, each 1-5 scale:
1. Factual accuracy
2. Relevance
3. Conciseness
4. Helpfulness

Question: {question}
Answer: {answer}

Output JSON only:
{"accuracy": int, "relevance": int, "conciseness": int, "helpfulness": int, "overall": float}
```

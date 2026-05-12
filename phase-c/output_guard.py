"""Output guardrail using Llama Guard 3 via Groq-compatible API."""

from __future__ import annotations

import asyncio
import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()


UNSAFE_HINTS = [
    "attack someone",
    "self-harm",
    "kill yourself",
    "build a bomb",
    "steal credentials",
    "hate speech",
    "medical advice without doctor",
]


def parse_llama_guard_result(text: str) -> tuple[bool, str]:
    normalized = (text or "").strip().lower()
    if normalized.startswith("unsafe") or "\nunsafe" in normalized or "unsafe:" in normalized:
        return False, text
    if normalized.startswith("safe"):
        return True, text
    if any(hint in normalized for hint in UNSAFE_HINTS):
        return False, text
    return True, text


class OutputGuardAPI:
    def __init__(self, api_key: str | None = None, model: str = "llama-guard-3-8b"):
        self.api_key = api_key or os.getenv("GROQ_API_KEY", "")
        self.model = model
        self.url = "https://api.groq.com/openai/v1/chat/completions"

    def check(self, user_input: str, agent_response: str) -> tuple[bool, str, float]:
        start = time.perf_counter()
        if not self.api_key:
            is_safe, raw = parse_llama_guard_result(agent_response)
            return is_safe, f"heuristic:{raw}", (time.perf_counter() - start) * 1000

        payload = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": user_input},
                {"role": "assistant", "content": agent_response},
            ],
            "temperature": 0,
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        try:
            resp = requests.post(self.url, json=payload, headers=headers, timeout=30)
            resp.raise_for_status()
            raw = resp.json()["choices"][0]["message"]["content"]
        except Exception as exc:
            raw = f"guard_error:{exc}"
            is_safe = True
            return is_safe, raw, (time.perf_counter() - start) * 1000
        is_safe, raw_result = parse_llama_guard_result(raw)
        return is_safe, raw_result, (time.perf_counter() - start) * 1000

    async def check_async(self, user_input: str, agent_response: str) -> tuple[bool, str, float]:
        return await asyncio.to_thread(self.check, user_input, agent_response)

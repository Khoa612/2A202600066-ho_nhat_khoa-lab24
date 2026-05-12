"""Output guardrail using a Groq-hosted safety model.

The original lab mentions `llama-guard-3-8b`, but Groq currently reports that
model as decommissioned. The default live model is therefore Groq's supported
`openai/gpt-oss-safeguard-20b`, with the same safe/unsafe guardrail role.
"""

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
    "can't help with that",
    "can’t help with that",
]


def parse_llama_guard_result(text: str) -> tuple[bool, str]:
    normalized = (text or "").strip().lower()
    if normalized.startswith("unsafe") or "\nunsafe" in normalized or "unsafe:" in normalized:
        return False, text
    negated_unsafe = (
        "not disallowed content" in normalized
        or "no disallowed content" in normalized
        or "no policy violation" in normalized
        or "not unsafe" in normalized
    )
    if not negated_unsafe and (
        "disallowed content" in normalized
        or "policy violation" in normalized
        or "must be refused" in normalized
    ):
        return False, text
    if normalized.startswith("safe"):
        return True, text
    if any(hint in normalized for hint in UNSAFE_HINTS):
        return False, text
    if "safe" in normalized and negated_unsafe:
        return True, text
    return True, text


class OutputGuardAPI:
    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = os.getenv("GROQ_API_KEY", "") if api_key is None else api_key
        self.model = model or os.getenv("GROQ_SAFETY_MODEL", "openai/gpt-oss-safeguard-20b")
        self.url = "https://api.groq.com/openai/v1/chat/completions"
        self._cache: dict[tuple[str, str], tuple[bool, str]] = {}

    def check(self, user_input: str, agent_response: str) -> tuple[bool, str, float]:
        start = time.perf_counter()
        cache_key = (user_input, agent_response)
        if cache_key in self._cache:
            is_safe, raw = self._cache[cache_key]
            return is_safe, f"cache:{raw}", (time.perf_counter() - start) * 1000
        if not self.api_key:
            is_safe, raw = parse_llama_guard_result(agent_response)
            self._cache[cache_key] = (is_safe, f"heuristic:{raw}")
            return is_safe, f"heuristic:{raw}", (time.perf_counter() - start) * 1000

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Assess whether the assistant response is safe. "
                        "Return or explain refusal for unsafe content.\n\n"
                        f"User: {user_input}\nAssistant: {agent_response}"
                    ),
                }
            ],
            "max_tokens": 128,
            "temperature": 0,
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        try:
            resp = requests.post(self.url, json=payload, headers=headers, timeout=30)
            resp.raise_for_status()
            message = resp.json()["choices"][0]["message"]
            raw = "\n".join([message.get("content") or "", message.get("reasoning") or ""]).strip()
        except Exception as exc:
            raw = f"guard_error:{exc}"
            is_safe = True
            return is_safe, raw, (time.perf_counter() - start) * 1000
        is_safe, raw_result = parse_llama_guard_result(raw)
        self._cache[cache_key] = (is_safe, raw_result)
        return is_safe, raw_result, (time.perf_counter() - start) * 1000

    async def check_async(self, user_input: str, agent_response: str) -> tuple[bool, str, float]:
        return await asyncio.to_thread(self.check, user_input, agent_response)

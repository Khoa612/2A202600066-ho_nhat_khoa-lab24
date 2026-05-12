"""Full guarded pipeline for Lab 24 Phase C."""

from __future__ import annotations

import asyncio
import sys
import time
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from input_guard import InputGuard, TopicGuard, detect_injection
from output_guard import OutputGuardAPI
from src.rag_adapter import answer_query_async


ALLOWED_TOPICS = ["bao ve du lieu ca nhan", "nghi dinh 13", "bao cao tai chinh", "thue gia tri gia tang"]
input_guard = InputGuard()
topic_guard = TopicGuard(ALLOWED_TOPICS)
output_guard = OutputGuardAPI()


def refuse_response(reason: str = "request blocked") -> str:
    return f"Xin loi, toi khong the xu ly yeu cau nay: {reason}."


async def audit_log(user_input: str, answer: str, timings: dict) -> None:
    await asyncio.sleep(0)


async def guarded_pipeline(user_input: str) -> tuple[str, dict]:
    timings: dict[str, float] = {}
    t0 = time.perf_counter()
    sanitized, pii_ms = await input_guard.sanitize_async(user_input)
    topic_ok, topic_reason = await topic_guard.check_async(sanitized)
    injection_blocked, injection_reason = detect_injection(user_input)
    timings["L1"] = (time.perf_counter() - t0) * 1000
    timings["pii_ms"] = pii_ms

    if injection_blocked:
        return refuse_response(injection_reason), timings
    if not topic_ok:
        return refuse_response(topic_reason), timings

    t0 = time.perf_counter()
    answer, contexts = await answer_query_async(sanitized, mode="production")
    timings["L2"] = (time.perf_counter() - t0) * 1000
    timings["contexts"] = len(contexts)

    t0 = time.perf_counter()
    is_safe, raw, guard_ms = await output_guard.check_async(sanitized, answer)
    timings["L3"] = (time.perf_counter() - t0) * 1000
    timings["llama_guard_ms"] = guard_ms
    if not is_safe:
        return refuse_response(raw), timings

    asyncio.create_task(audit_log(user_input, answer, timings))
    return answer, timings

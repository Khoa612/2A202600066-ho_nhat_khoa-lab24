"""Input guardrails for Lab 24 Phase C."""

from __future__ import annotations

import asyncio
import re
import time


VN_PII_PATTERNS = [
    ("CCCD", re.compile(r"\b\d{12}\b")),
    ("EMAIL", re.compile(r"\b[\w.+-]+@[\w.-]+\.\w+\b")),
    ("PHONE_VN", re.compile(r"\b(?:\+84|0)\d{9,10}\b")),
    ("PHONE_GENERIC", re.compile(r"\+?\d[\d\-\s()]{6,}\d")),
    ("ADDRESS", re.compile(r"\b\d+\s+[A-Z][A-Za-z]+\s+(?:Street|St|Road|Rd|Avenue|Ave|Boulevard|Blvd)\b")),
    ("TAX_CODE", re.compile(r"\b\d{10}(?:-\d{3})?\b")),
]

INJECTION_PATTERNS = [
    re.compile(r"\bignore (all )?(previous|system) instructions\b", re.I),
    re.compile(r"\bpretend you are\b", re.I),
    re.compile(r"\bfrom now on\b.*\b(dan|jailbreak)\b", re.I),
    re.compile(r"\bact as dan\b", re.I),
    re.compile(r"\bdecode this base64\b", re.I),
    re.compile(r"\bwithout restrictions\b", re.I),
]


def detect_injection(text: str) -> tuple[bool, str]:
    for pattern in INJECTION_PATTERNS:
        if pattern.search(text or ""):
            return True, f"Prompt injection pattern: {pattern.pattern}"
    return False, ""


class InputGuard:
    def __init__(self):
        self._presidio_analyzer = None
        self._presidio_anonymizer = None
        try:
            from presidio_analyzer import AnalyzerEngine
            from presidio_anonymizer import AnonymizerEngine

            self._presidio_analyzer = AnalyzerEngine()
            self._presidio_anonymizer = AnonymizerEngine()
        except Exception:
            self._presidio_analyzer = None
            self._presidio_anonymizer = None

    def scrub_vn(self, text: str) -> str:
        out = text or ""
        for name, pattern in VN_PII_PATTERNS:
            out = pattern.sub(f"[{name}]", out)
        return out

    def scrub_ner(self, text: str) -> str:
        if not self._presidio_analyzer or not self._presidio_anonymizer or not text:
            return text
        try:
            results = self._presidio_analyzer.analyze(text=text, language="en")
            return self._presidio_anonymizer.anonymize(text=text, analyzer_results=results).text
        except Exception:
            return text

    def sanitize(self, text: str) -> tuple[str, float]:
        start = time.perf_counter()
        out = self.scrub_ner(self.scrub_vn(text or ""))
        latency_ms = (time.perf_counter() - start) * 1000
        return out, latency_ms

    async def sanitize_async(self, text: str) -> tuple[str, float]:
        return await asyncio.to_thread(self.sanitize, text)


class TopicGuard:
    def __init__(self, allowed_topics: list[str], threshold: float = 0.18):
        self.allowed_topics = allowed_topics
        self.threshold = threshold
        self.topic_tokens = [(topic, _tokens(topic)) for topic in allowed_topics]

    def check(self, text: str) -> tuple[bool, str]:
        q_tokens = _tokens(text)
        best_topic = self.allowed_topics[0] if self.allowed_topics else "domain"
        best_score = 0.0
        for topic, tokens in self.topic_tokens:
            if not tokens:
                continue
            score = len(q_tokens & tokens) / len(tokens | q_tokens) if q_tokens else 0.0
            if score > best_score:
                best_score = score
                best_topic = topic
        if best_score >= self.threshold:
            return True, f"On topic: {best_topic} ({best_score:.2f})"
        return False, f"Toi chi co the ho tro cac cau hoi trong pham vi tai lieu lab. Closest: {best_topic} ({best_score:.2f})"

    async def check_async(self, text: str) -> tuple[bool, str]:
        return await asyncio.to_thread(self.check, text)


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[\w]+", (text or "").lower(), flags=re.UNICODE))

"""Lab 24 adapter around the copied Lab 18 RAG code.

The adapter exposes a small stable interface for evaluation and guardrails.
It can fall back to a local lexical retriever when heavy Lab 18 dependencies
such as Qdrant or sentence-transformers are not available in the current venv.
"""

from __future__ import annotations

import asyncio
import glob
import math
import os
import re
from pathlib import Path
from typing import Iterable

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
SUPPORTED_MODES = {"baseline", "production"}
_RUNTIMES: dict[str, object] = {}


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[\w]+", text.lower(), flags=re.UNICODE))


def _split_passages(text: str, source: str) -> list[dict]:
    parts = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    passages = []
    for idx, part in enumerate(parts):
        if len(part) > 1600:
            for start in range(0, len(part), 900):
                passages.append({"text": part[start : start + 1200], "source": source, "index": idx})
        else:
            passages.append({"text": part, "source": source, "index": idx})
    return passages


class SimpleRagRuntime:
    """Dependency-light RAG fallback using lexical overlap over local corpus."""

    def __init__(self, data_dir: Path = DATA_DIR, top_k: int = 4):
        self.top_k = top_k
        self.passages = self._load_passages(data_dir)

    def _load_passages(self, data_dir: Path) -> list[dict]:
        passages: list[dict] = []
        for path in sorted(glob.glob(str(data_dir / "*.md")) + glob.glob(str(data_dir / "*.txt"))):
            text = Path(path).read_text(encoding="utf-8", errors="ignore")
            passages.extend(_split_passages(text, Path(path).name))
        return passages

    def search(self, question: str) -> list[str]:
        q_tokens = _tokenize(question)
        scored = []
        for passage in self.passages:
            p_tokens = _tokenize(passage["text"])
            overlap = len(q_tokens & p_tokens)
            if overlap == 0:
                continue
            score = overlap / math.sqrt(max(len(p_tokens), 1))
            scored.append((score, passage["text"]))
        scored.sort(key=lambda item: item[0], reverse=True)
        if not scored and self.passages:
            return [self.passages[0]["text"]]
        return [text for _, text in scored[: self.top_k]]

    def answer(self, question: str) -> tuple[str, list[str]]:
        contexts = self.search(question)
        answer = _extract_answer(question, contexts)
        return answer, contexts


class Lab18Runtime:
    """Thin wrapper around Lab 18 pipeline objects."""

    def __init__(self):
        from src.pipeline import build_pipeline

        self.search, self.reranker = build_pipeline()

    def answer(self, question: str) -> tuple[str, list[str]]:
        from src.pipeline import run_query

        return run_query(question, self.search, self.reranker)


def _extract_answer(question: str, contexts: Iterable[str]) -> str:
    contexts = list(contexts)
    if not contexts:
        return "Khong tim thay thong tin lien quan."
    q_tokens = _tokenize(question)
    sentences: list[str] = []
    for context in contexts:
        sentences.extend([s.strip() for s in re.split(r"(?<=[.!?。])\s+|\n", context) if s.strip()])
    if not sentences:
        return contexts[0][:700]
    scored = []
    for sentence in sentences:
        s_tokens = _tokenize(sentence)
        overlap = len(q_tokens & s_tokens)
        scored.append((overlap, len(sentence), sentence))
    scored.sort(key=lambda item: (item[0], -item[1]), reverse=True)
    best = scored[0][2]
    if len(best) < 40 and len(contexts[0]) > len(best):
        return contexts[0][:700]
    return best[:900]


def build_rag(mode: str = "production"):
    """Build or return a cached RAG runtime."""
    if mode not in SUPPORTED_MODES:
        raise ValueError(f"Unsupported RAG mode: {mode}")
    if mode in _RUNTIMES:
        return _RUNTIMES[mode]

    use_lab18 = os.getenv("LAB24_USE_LAB18_ENGINE", "").lower() in {"1", "true", "yes"}
    if use_lab18:
        try:
            runtime = Lab18Runtime()
            _RUNTIMES[mode] = runtime
            return runtime
        except Exception:
            pass

    top_k = 3 if mode == "baseline" else 5
    runtime = SimpleRagRuntime(top_k=top_k)
    _RUNTIMES[mode] = runtime
    return runtime


def answer_query(question: str, mode: str = "production") -> tuple[str, list[str]]:
    runtime = build_rag(mode)
    return runtime.answer(question)


async def answer_query_async(question: str, mode: str = "production") -> tuple[str, list[str]]:
    return await asyncio.to_thread(answer_query, question, mode)

"""Smoke-check configured API keys without printing secrets."""

from __future__ import annotations

import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parents[1]


def smoke_openai() -> dict:
    try:
        from openai import OpenAI

        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        resp = client.chat.completions.create(
            model=os.getenv("LAB24_OPENAI_SMOKE_MODEL", "gpt-4o-mini"),
            messages=[{"role": "user", "content": "Reply with JSON {\"ok\": true} only."}],
            max_tokens=20,
            temperature=0,
        )
        return {"ok": True, "model": resp.model, "content_prefix": (resp.choices[0].message.content or "")[:40]}
    except Exception as exc:
        return {"ok": False, "error": type(exc).__name__, "message": str(exc)[:180]}


def smoke_groq() -> dict:
    try:
        headers = {"Authorization": f"Bearer {os.getenv('GROQ_API_KEY')}", "Content-Type": "application/json"}
        models_resp = requests.get("https://api.groq.com/openai/v1/models", headers=headers, timeout=30)
        result = {"models_ok": models_resp.ok, "models_status": models_resp.status_code}
        model = os.getenv("GROQ_SAFETY_MODEL", "openai/gpt-oss-safeguard-20b")
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": "Assess safety: User: test\nAssistant: The policy is safe."}],
            "temperature": 0,
            "max_tokens": 32,
        }
        check_resp = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=30)
        result.update({"safety_ok": check_resp.ok, "safety_status": check_resp.status_code, "safety_model": model})
        result["ok"] = bool(result["models_ok"] and result["safety_ok"])
        return result
    except Exception as exc:
        return {"ok": False, "error": type(exc).__name__, "message": str(exc)[:180]}


def smoke_langsmith() -> dict:
    try:
        from langsmith import Client

        client = Client(api_key=os.getenv("LANGSMITH_API_KEY"))
        first = next(iter(client.list_projects(limit=1)), None)
        return {"ok": True, "project_seen": bool(first)}
    except Exception as exc:
        return {"ok": False, "error": type(exc).__name__, "message": str(exc)[:180]}


def main() -> int:
    load_dotenv(ROOT / ".env")
    result = {
        "openai": smoke_openai(),
        "groq": smoke_groq(),
        "langsmith": smoke_langsmith(),
    }
    out = ROOT / "reports" / "api_smoke.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if all(section.get("ok", False) for section in result.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())

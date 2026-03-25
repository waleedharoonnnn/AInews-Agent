from __future__ import annotations

import logging
from typing import Any, Dict, Optional

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from backend.app.core.config import settings
from backend.pipeline.ollama_client import ollama_generate


logger = logging.getLogger("ai-news.llm")


def _require_groq_key() -> str:
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is not set, but LLM_PROVIDER=groq")
    return settings.groq_api_key


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
def groq_generate(prompt: str, system: Optional[str] = None) -> str:
    """Generate text using Groq's OpenAI-compatible Chat Completions API.

    Docs: https://console.groq.com/docs

    This uses `requests` to avoid extra dependencies.
    """

    api_key = _require_groq_key()
    base = settings.groq_base_url.rstrip("/")
    url = f"{base}/chat/completions"

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload: Dict[str, Any] = {
        "model": settings.groq_model,
        "messages": messages,
        "temperature": 0.2,
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=settings.groq_timeout_seconds)
    resp.raise_for_status()
    data = resp.json()

    try:
        text = data["choices"][0]["message"]["content"]
    except Exception as e:
        raise RuntimeError(f"Unexpected Groq response shape: {e} ({data})")

    return (text or "").strip()


def llm_generate(prompt: str, system: Optional[str] = None) -> str:
    """Provider-agnostic generation entrypoint used by the pipeline."""

    provider = (settings.llm_provider or "ollama").strip().lower()

    if provider == "groq":
        return groq_generate(prompt, system=system)

    if provider == "ollama":
        return ollama_generate(prompt, system=system)

    raise ValueError(f"Unsupported LLM_PROVIDER: {settings.llm_provider}")

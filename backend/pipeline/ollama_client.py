from __future__ import annotations

import logging
from typing import Any, Dict, Optional

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from backend.app.core.config import settings


logger = logging.getLogger("ai-news.ollama")


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
def ollama_generate(prompt: str, system: Optional[str] = None) -> str:
    """Generate text using a local Ollama server.

    Uses the HTTP API to avoid depending on any specific Ollama Python client.
    """

    url = f"{settings.ollama_base_url.rstrip('/')}/api/generate"

    payload: Dict[str, Any] = {
        "model": settings.ollama_model,
        "prompt": prompt,
        "stream": False,
    }
    if system:
        payload["system"] = system

    resp = requests.post(url, json=payload, timeout=settings.ollama_timeout_seconds)
    resp.raise_for_status()
    data = resp.json()

    # Ollama returns {response: "..."}
    text = (data.get("response") or "").strip()
    return text

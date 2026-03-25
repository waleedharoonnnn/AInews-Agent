from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from typing import Optional


_whitespace_re = re.compile(r"\s+")


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def normalize_text(text: str) -> str:
    """Light normalization for hashing/deduping."""

    text = text.strip().lower()
    text = _whitespace_re.sub(" ", text)
    return text


def sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", errors="ignore")).hexdigest()


def content_hash(title: str, source: str, published_at: Optional[datetime], full_text: Optional[str]) -> str:
    """Stable-ish content hash used as a fast pre-filter before embedding similarity."""

    pub = published_at.isoformat() if published_at else ""
    body = normalize_text(full_text or "")
    # Limit body contribution to avoid huge strings.
    body = body[:4000]
    base = f"{normalize_text(title)}|{normalize_text(source)}|{pub}|{body}"
    return sha256_hex(base)

from __future__ import annotations

import re


CATEGORIES = ["Politics", "Economy", "Science", "Technology", "World"]


_RULES: list[tuple[str, list[str]]] = [
    (
        "Politics",
        [
            "election",
            "parliament",
            "president",
            "prime minister",
            "minister",
            "government",
            "policy",
            "sanctions",
            "vote",
            "campaign",
            "congress",
        ],
    ),
    (
        "Economy",
        [
            "inflation",
            "interest rate",
            "stocks",
            "market",
            "gdp",
            "unemployment",
            "trade",
            "oil price",
            "economy",
            "central bank",
            "recession",
        ],
    ),
    (
        "Science",
        [
            "study",
            "research",
            "scientists",
            "nasa",
            "space",
            "climate",
            "health",
            "medicine",
            "vaccine",
            "physics",
        ],
    ),
    (
        "Technology",
        [
            "ai",
            "artificial intelligence",
            "software",
            "cyber",
            "security",
            "hack",
            "chip",
            "semiconductor",
            "startup",
            "app",
            "robot",
        ],
    ),
]


def classify_category(title: str, full_text: str) -> str:
    """Lightweight deterministic classifier.

    For production you can swap to an LLM classifier, but this keeps ingestion stable.
    """

    haystack = f"{title}\n{full_text}".lower()

    for cat, keywords in _RULES:
        for kw in keywords:
            if re.search(rf"\b{re.escape(kw)}\b", haystack):
                return cat

    return "World"

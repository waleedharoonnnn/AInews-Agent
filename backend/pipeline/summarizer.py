from __future__ import annotations

from backend.pipeline.llm_client import llm_generate


def summarize_article(title: str, full_text: str) -> str:
    """AI summary generation (concise, news-style)."""

    prompt = (
        "You are a world-class news analyst. Summarize the article in 4-6 bullet points. "
        "Be factual, avoid speculation, and keep it concise.\n\n"
        f"TITLE: {title}\n\n"
        f"ARTICLE:\n{full_text[:6000]}\n"
    )

    return llm_generate(prompt)

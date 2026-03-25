from __future__ import annotations

from backend.pipeline.llm_client import llm_generate


def generate_insight(title: str, full_text: str) -> str:
    """AI Insight Generation.

    Produces 1-3 key insights beyond raw summary (implications, stakeholders, what to watch).
    """

    system = (
        "You generate sharp, non-hype insights from news. "
        "Only write insights supported by the article."
    )

    prompt = (
        "Write 1-3 key insights as bullet points. Each insight should be a single sentence.\n\n"
        f"TITLE: {title}\n\n"
        f"ARTICLE:\n{full_text[:6000]}\n"
    )

    return llm_generate(prompt, system=system)

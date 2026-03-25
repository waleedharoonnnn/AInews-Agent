from __future__ import annotations

import logging

from newspaper import Article as NewspaperArticle
from tenacity import retry, stop_after_attempt, wait_exponential


logger = logging.getLogger("ai-news.extractor")


class ExtractedArticle:
    def __init__(
        self,
        url: str,
        title: str,
        full_text: str,
        author: str | None = None,
        top_image: str | None = None,
        language: str | None = None,
    ):
        self.url = url
        self.title = title
        self.full_text = full_text
        self.author = author
        self.top_image = top_image
        self.language = language


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
def extract_full_article(url: str) -> ExtractedArticle | None:
    """Downloads and parses a full article using newspaper3k."""

    art = NewspaperArticle(url=url, language="en")
    try:
        art.download()
        art.parse()

        text = (art.text or "").strip()
        title = (art.title or "").strip()
        if not text or len(text) < 200:
            # Likely paywall/JS-only/empty page; don't retry.
            logger.info("Skipping short/empty article: %s", url)
            return None

        author = None
        if art.authors:
            author = ", ".join([a for a in art.authors if a])[:256]

        return ExtractedArticle(
            url=url,
            title=title or url,
            full_text=text,
            author=author,
            top_image=getattr(art, "top_image", None),
            language=getattr(art, "meta_lang", None),
        )
    except Exception as e:
        # Re-raise so tenacity can retry transient network/parse failures.
        logger.warning("Extraction error for %s: %s", url, e)
        raise

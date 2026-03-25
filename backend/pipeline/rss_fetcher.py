from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable, List

import feedparser
from dateutil import parser as date_parser

from backend.app.core.config import settings
from backend.pipeline.utils import utc_now


logger = logging.getLogger("ai-news.rss")


@dataclass
class RssItem:
    source: str
    url: str
    title: str
    published_at: datetime | None


def _parse_published(entry) -> datetime | None:
    for key in ("published", "updated", "created"):
        raw = entry.get(key)
        if not raw:
            continue
        try:
            return date_parser.parse(raw)
        except Exception:
            continue
    return None


def fetch_rss_items() -> List[RssItem]:
    """Fetches and parses RSS items for all configured feeds."""

    feeds = settings.parsed_rss_feeds()
    items: List[RssItem] = []

    for feed in feeds:
        source = feed["source"]
        url = feed["url"]
        logger.info("Fetching RSS: %s (%s)", source, url)

        parsed = feedparser.parse(url)
        if parsed.bozo:
            logger.warning("RSS parse issue for %s: %s", url, getattr(parsed, "bozo_exception", None))

        for entry in parsed.entries:
            link = entry.get("link")
            title = entry.get("title")
            if not link or not title:
                continue

            items.append(
                RssItem(
                    source=source,
                    url=str(link),
                    title=str(title),
                    published_at=_parse_published(entry),
                )
            )

    # Deduplicate URLs within a single run
    seen: set[str] = set()
    unique: List[RssItem] = []
    for item in items:
        if item.url in seen:
            continue
        seen.add(item.url)
        unique.append(item)

    # Prefer the newest items.
    unique.sort(
        key=lambda i: (
            i.published_at is None,
            i.published_at or datetime.min.replace(tzinfo=timezone.utc),
        ),
        reverse=True,
    )

    # Drop very old items (feeds sometimes include old entries).
    cutoff = utc_now() - timedelta(hours=settings.lookback_hours)
    recent: List[RssItem] = []
    for item in unique:
        if item.published_at is None:
            recent.append(item)
            continue
        published = item.published_at
        if published.tzinfo is None:
            published = published.replace(tzinfo=timezone.utc)
        if published >= cutoff:
            recent.append(item)

    return recent[: settings.max_articles_per_run]

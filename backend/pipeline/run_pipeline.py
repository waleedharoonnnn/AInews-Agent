from __future__ import annotations

import logging
from datetime import datetime, timezone

from sqlalchemy import select

from backend.app.database import db_session
from backend.app.models.article import Article
from backend.pipeline.article_extractor import extract_full_article
from backend.pipeline.classifier import classify_category
from backend.pipeline.clustering import assign_cluster
from backend.pipeline.daily_report import generate_daily_report
from backend.pipeline.deduplicator import build_embedding_for_article, find_duplicate
from backend.pipeline.insight_generator import generate_insight
from backend.pipeline.rss_fetcher import fetch_rss_items
from backend.pipeline.summarizer import summarize_article
from backend.pipeline.utils import content_hash, utc_now


logger = logging.getLogger("ai-news.pipeline")


def _importance_score(published_at: datetime | None, cluster_size_hint: int = 1) -> float:
    """Simple importance score to rank stories for the daily report.

    - Recency: last 48h matters most
    - Cluster size hint (proxy for "how many sources talk about it")
    """

    now = utc_now()
    if published_at is None:
        age_hours = 999.0
    else:
        if published_at.tzinfo is None:
            published_at = published_at.replace(tzinfo=timezone.utc)
        age = now - published_at
        age_hours = age.total_seconds() / 3600.0

    recency = max(0.0, 1.0 - (age_hours / 48.0))
    return 0.75 * recency + 0.25 * min(1.0, cluster_size_hint / 5.0)


def run_pipeline() -> dict:
    """Runs one ingestion cycle.

    Returns metrics useful for logs.
    """

    rss_items = fetch_rss_items()

    metrics = {
        "rss_items": len(rss_items),
        "extracted": 0,
        "inserted": 0,
        "duplicates": 0,
        "failed": 0,
    }

    with db_session() as db:
        for item in rss_items:
            # If we already have the URL, skip quickly.
            exists = db.scalars(select(Article.id).where(Article.url == item.url)).first()
            if exists is not None:
                metrics["duplicates"] += 1
                continue

            try:
                extracted = extract_full_article(item.url)
            except Exception:
                extracted = None

            if extracted is None:
                metrics["failed"] += 1
                continue

            metrics["extracted"] += 1

            h = content_hash(extracted.title or item.title, item.source, item.published_at, extracted.full_text)
            emb = build_embedding_for_article(extracted.title or item.title, extracted.full_text)

            is_dup, dup_id, sim = find_duplicate(db, url=item.url, content_hash=h, embedding=emb)
            if is_dup:
                metrics["duplicates"] += 1
                continue

            # LLM calls are best-effort; ingestion should continue even if Ollama is down.
            try:
                summary = summarize_article(extracted.title or item.title, extracted.full_text)
            except Exception:
                summary = ""

            try:
                insight = generate_insight(extracted.title or item.title, extracted.full_text)
            except Exception:
                insight = ""
            category = classify_category(extracted.title or item.title, extracted.full_text)

            cluster_id = assign_cluster(db, embedding=emb)
            score = _importance_score(item.published_at, cluster_size_hint=1)

            article = Article(
                url=item.url,
                source=item.source,
                title=extracted.title or item.title,
                author=extracted.author,
                published_at=item.published_at,
                fetched_at=utc_now(),
                full_text=extracted.full_text,
                summary=summary,
                insight=insight,
                category=category,
                content_hash=h,
                embedding=emb,
                cluster_id=cluster_id,
                importance_score=score,
            )

            db.add(article)
            metrics["inserted"] += 1

        # Update/Upsert daily report once per run
        try:
            generate_daily_report(db)
        except Exception as e:
            logger.warning("Daily report generation failed: %s", e)

    logger.info("Pipeline metrics: %s", metrics)
    return metrics

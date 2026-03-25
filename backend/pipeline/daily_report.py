from __future__ import annotations

import logging
from collections import defaultdict
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.article import Article
from backend.app.models.daily_report import DailyReport
from backend.pipeline.llm_client import llm_generate
from backend.pipeline.utils import utc_now


logger = logging.getLogger("ai-news.daily")


def _select_top_stories(db: Session) -> list[Article]:
    """Pick top stories from the last 24h, diversified by cluster."""

    cutoff = utc_now() - timedelta(hours=24)

    stmt = (
        select(Article)
        .where(Article.fetched_at >= cutoff)
        .order_by(Article.importance_score.desc().nullslast(), Article.published_at.desc().nullslast())
        .limit(200)
    )
    articles = list(db.scalars(stmt).all())
    if not articles:
        return []

    by_cluster: dict[int | None, list[Article]] = defaultdict(list)
    for a in articles:
        by_cluster[a.cluster_id].append(a)

    # Take best article per cluster first
    leaders = [items[0] for _, items in sorted(by_cluster.items(), key=lambda kv: len(kv[1]), reverse=True)]
    return leaders[:5]


def generate_daily_report(db: Session, report_date: date | None = None) -> DailyReport:
    """Generates/updates the daily intelligence report in the DB."""

    d = report_date or date.today()
    top = _select_top_stories(db)

    top_payload = []
    for a in top:
        top_payload.append(
            {
                "id": a.id,
                "title": a.title,
                "source": a.source,
                "url": a.url,
                "summary": a.summary,
                "insight": a.insight,
                "category": a.category,
                "published_at": a.published_at.isoformat() if a.published_at else None,
                "cluster_id": a.cluster_id,
            }
        )

    if top_payload:
        prompt = "Create a daily intelligence report (6-10 bullets) from these top stories.\n\n"
        for s in top_payload:
            prompt += f"- {s['title']} ({s['source']})\n  Summary: {s.get('summary') or ''}\n  Insight: {s.get('insight') or ''}\n"
    else:
        prompt = "No stories found today. Return an empty report."  # stable behavior

    try:
        report_text = llm_generate(prompt)
    except Exception as e:
        logger.warning("Daily report LLM call failed: %s", e)
        report_text = ""

    payload = {"top_stories": top_payload, "report": report_text}

    existing = db.scalars(select(DailyReport).where(DailyReport.report_date == d)).first()
    if existing:
        existing.payload = payload
        existing.story_count = len(top_payload)
        existing.generated_at = utc_now()
        return existing

    dr = DailyReport(report_date=d, payload=payload, story_count=len(top_payload))
    db.add(dr)
    return dr

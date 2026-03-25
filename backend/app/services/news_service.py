from __future__ import annotations

from datetime import date
from typing import List, Optional

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from backend.app.models.article import Article
from backend.app.models.daily_report import DailyReport


def latest_news(db: Session, limit: int = 50) -> List[Article]:
    stmt = select(Article).order_by(Article.published_at.desc().nullslast(), Article.fetched_at.desc()).limit(limit)
    return list(db.scalars(stmt).all())


def news_by_category(db: Session, category: str, limit: int = 50) -> List[Article]:
    stmt = (
        select(Article)
        .where(Article.category == category)
        .order_by(Article.published_at.desc().nullslast(), Article.fetched_at.desc())
        .limit(limit)
    )
    return list(db.scalars(stmt).all())


def news_by_source(db: Session, source: str, limit: int = 50) -> List[Article]:
    stmt = (
        select(Article)
        .where(Article.source == source)
        .order_by(Article.published_at.desc().nullslast(), Article.fetched_at.desc())
        .limit(limit)
    )
    return list(db.scalars(stmt).all())


def search_news(db: Session, query: str, limit: int = 50) -> List[Article]:
    like = f"%{query}%"
    stmt = (
        select(Article)
        .where(or_(Article.title.ilike(like), Article.full_text.ilike(like)))
        .order_by(Article.published_at.desc().nullslast(), Article.fetched_at.desc())
        .limit(limit)
    )
    return list(db.scalars(stmt).all())


def get_daily_report(db: Session, report_date: date) -> Optional[DailyReport]:
    stmt = select(DailyReport).where(DailyReport.report_date == report_date)
    return db.scalars(stmt).first()

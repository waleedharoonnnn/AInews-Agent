from __future__ import annotations

from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.app.api.schemas import ArticleOut, DailyReportOut
from backend.app.database import get_db
from backend.app.services.news_service import (
    get_daily_report,
    latest_news,
    news_by_category,
    news_by_source,
    search_news,
)


router = APIRouter(prefix="/news", tags=["news"])


@router.get("/latest", response_model=list[ArticleOut])
def get_latest(limit: int = Query(default=50, ge=1, le=200), db: Session = Depends(get_db)):
    return latest_news(db, limit=limit)


@router.get("/category/{category}", response_model=list[ArticleOut])
def get_by_category(category: str, limit: int = Query(default=50, ge=1, le=200), db: Session = Depends(get_db)):
    return news_by_category(db, category=category, limit=limit)


@router.get("/source/{source}", response_model=list[ArticleOut])
def get_by_source(source: str, limit: int = Query(default=50, ge=1, le=200), db: Session = Depends(get_db)):
    return news_by_source(db, source=source, limit=limit)


@router.get("/search", response_model=list[ArticleOut])
def search(q: str = Query(min_length=2), limit: int = Query(default=50, ge=1, le=200), db: Session = Depends(get_db)):
    return search_news(db, query=q, limit=limit)


@router.get("/daily-report", response_model=DailyReportOut)
def daily_report(
    report_date: date | None = Query(default=None, description="YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    d = report_date or date.today()
    report = get_daily_report(db, report_date=d)
    if report is None:
        # Return an empty payload rather than 404 so the UI is stable.
        return DailyReportOut(
            report_date=d,
            generated_at=datetime.now(timezone.utc),
            payload={"top_stories": [], "report": ""},
            story_count=0,
        )

    return report

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Optional

from pydantic import BaseModel
from pydantic.config import ConfigDict


class ArticleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    url: str
    source: str
    title: str
    author: Optional[str] = None
    published_at: Optional[datetime] = None
    fetched_at: datetime
    summary: Optional[str] = None
    insight: Optional[str] = None
    category: Optional[str] = None
    cluster_id: Optional[int] = None


class DailyReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    report_date: date
    generated_at: datetime
    payload: dict[str, Any]
    story_count: int

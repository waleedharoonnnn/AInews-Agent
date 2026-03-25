from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database import Base


class Article(Base):
    """A single scraped news article.

    `embedding` is stored as JSONB list[float] for portability (no pgvector requirement).
    """

    __tablename__ = "articles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    url: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    source: Mapped[str] = mapped_column(String(64), index=True, nullable=False)

    title: Mapped[str] = mapped_column(Text, nullable=False)
    author: Mapped[str | None] = mapped_column(String(256), nullable=True)

    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True, nullable=True)
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    full_text: Mapped[str | None] = mapped_column(Text, nullable=True)

    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    insight: Mapped[str | None] = mapped_column(Text, nullable=True)

    category: Mapped[str | None] = mapped_column(String(32), index=True, nullable=True)

    content_hash: Mapped[str] = mapped_column(String(64), index=True, nullable=False)

    embedding: Mapped[list[float] | None] = mapped_column(JSONB, nullable=True)

    cluster_id: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    importance_score: Mapped[float | None] = mapped_column(Float, nullable=True)


Index("ix_articles_source_published", Article.source, Article.published_at)

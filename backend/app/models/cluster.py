from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database import Base


class Cluster(Base):
    """A semantic cluster of related articles."""

    __tablename__ = "clusters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # Centroid embedding for quick assignment.
    centroid_embedding: Mapped[list[float]] = mapped_column(JSONB, nullable=False)

    item_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Optional label for UI (can be derived later).
    label: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

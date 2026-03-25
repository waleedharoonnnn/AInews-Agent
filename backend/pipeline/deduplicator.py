from __future__ import annotations

import logging
from datetime import timedelta
from typing import Optional, Tuple

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.models.article import Article
from backend.pipeline.embeddings import embed_texts
from backend.pipeline.utils import utc_now


logger = logging.getLogger("ai-news.dedupe")


def _cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    # a and b are normalized vectors
    return float(np.dot(a, b))


def find_duplicate(
    db: Session,
    url: str,
    content_hash: str,
    embedding: list[float],
) -> Tuple[bool, Optional[int], float]:
    """Returns (is_duplicate, duplicate_article_id, similarity).

    Strategy:
    1) Fast pre-checks: URL uniqueness and content_hash matches.
    2) Embedding similarity against recent articles (within LOOKBACK_HOURS).
    """

    existing_url = db.scalars(select(Article.id).where(Article.url == url)).first()
    if existing_url is not None:
        return True, int(existing_url), 1.0

    existing_hash = db.scalars(select(Article.id).where(Article.content_hash == content_hash)).first()
    if existing_hash is not None:
        return True, int(existing_hash), 1.0

    cutoff = utc_now() - timedelta(hours=settings.lookback_hours)

    stmt = (
        select(Article.id, Article.embedding)
        .where(Article.fetched_at >= cutoff)
        .where(Article.embedding.is_not(None))
        .limit(500)
    )
    candidates = list(db.execute(stmt).all())
    if not candidates:
        return False, None, 0.0

    vec = np.asarray(embedding, dtype=np.float32)

    best_sim = 0.0
    best_id: Optional[int] = None

    for article_id, emb in candidates:
        if not emb:
            continue
        other = np.asarray(emb, dtype=np.float32)
        sim = _cosine_sim(vec, other)
        if sim > best_sim:
            best_sim = sim
            best_id = int(article_id)

    if best_sim >= settings.dedupe_similarity_threshold:
        logger.info("Duplicate found: sim=%.3f id=%s url=%s", best_sim, best_id, url)
        return True, best_id, best_sim

    return False, None, best_sim


def build_embedding_for_article(title: str, full_text: str) -> list[float]:
    """Embeds a compact representation for dedupe/clustering.

    We embed title + first N chars for speed and noise reduction.
    """

    snippet = (full_text or "")[:1500]
    text = f"{title}\n\n{snippet}"
    vecs = embed_texts([text])
    return vecs[0].tolist()

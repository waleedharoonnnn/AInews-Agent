from __future__ import annotations

import logging
from datetime import timedelta
from typing import Optional

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.models.cluster import Cluster
from backend.pipeline.utils import utc_now


logger = logging.getLogger("ai-news.cluster")


def _cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b))


def assign_cluster(db: Session, embedding: list[float]) -> int:
    """Assigns an embedding to an existing cluster or creates a new one.

    This is incremental clustering for real-time ingestion.
    """

    vec = np.asarray(embedding, dtype=np.float32)

    cutoff = utc_now() - timedelta(days=7)
    clusters = list(db.scalars(select(Cluster).where(Cluster.updated_at >= cutoff)).all())

    best: Optional[Cluster] = None
    best_sim = 0.0

    for c in clusters:
        centroid = np.asarray(c.centroid_embedding, dtype=np.float32)
        sim = _cosine_sim(vec, centroid)
        if sim > best_sim:
            best_sim = sim
            best = c

    if best is not None and best_sim >= settings.cluster_similarity_threshold:
        # Update centroid as running mean.
        n = max(int(best.item_count), 0)
        best_centroid = np.asarray(best.centroid_embedding, dtype=np.float32)
        new_centroid = (best_centroid * n + vec) / float(n + 1)
        # Normalize centroid
        norm = float(np.linalg.norm(new_centroid))
        if norm > 0:
            new_centroid = new_centroid / norm

        best.centroid_embedding = new_centroid.tolist()
        best.item_count = n + 1
        best.updated_at = utc_now()

        return int(best.id)

    # Create a new cluster
    new_cluster = Cluster(centroid_embedding=vec.tolist(), item_count=1, updated_at=utc_now())
    db.add(new_cluster)
    db.flush()  # assigns id
    logger.info("New cluster created: %s", new_cluster.id)
    return int(new_cluster.id)

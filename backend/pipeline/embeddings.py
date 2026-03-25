from __future__ import annotations

import logging
from functools import lru_cache
from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer

from backend.app.core.config import settings


logger = logging.getLogger("ai-news.embeddings")


@lru_cache(maxsize=1)
def get_embedder() -> SentenceTransformer:
    """Loads the SentenceTransformer model once per process."""

    logger.info("Loading embedding model: %s", settings.embedding_model)
    return SentenceTransformer(settings.embedding_model)


def embed_texts(texts: List[str]) -> np.ndarray:
    model = get_embedder()
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return np.asarray(vectors, dtype=np.float32)

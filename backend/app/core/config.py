from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables.

    This system intentionally avoids Docker for now; settings are sourced from `.env`.
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = Field(
        default="postgresql+psycopg2://postgres:postgres@localhost:5432/ai_news",
        alias="DATABASE_URL",
    )

    # LLM provider
    # - "ollama": local LLM via Ollama HTTP API
    # - "groq": hosted LLM via Groq OpenAI-compatible API
    llm_provider: str = Field(default="ollama", alias="LLM_PROVIDER")

    # Ollama (local LLM)
    ollama_base_url: str = Field(default="http://localhost:11434", alias="OLLAMA_BASE_URL")
    ollama_model: str = Field(default="llama3.1", alias="OLLAMA_MODEL")
    ollama_timeout_seconds: int = Field(default=60, alias="OLLAMA_TIMEOUT_SECONDS")

    # Groq (hosted LLM)
    groq_api_key: str | None = Field(default=None, alias="GROQ_API_KEY")
    groq_base_url: str = Field(default="https://api.groq.com/openai/v1", alias="GROQ_BASE_URL")
    groq_model: str = Field(default="llama-3.1-70b-versatile", alias="GROQ_MODEL")
    groq_timeout_seconds: int = Field(default=60, alias="GROQ_TIMEOUT_SECONDS")

    # Embeddings / dedupe / clustering
    embedding_model: str = Field(default="sentence-transformers/all-MiniLM-L6-v2", alias="EMBEDDING_MODEL")
    dedupe_similarity_threshold: float = Field(default=0.92, alias="DEDUPE_SIMILARITY_THRESHOLD")
    cluster_similarity_threshold: float = Field(default=0.86, alias="CLUSTER_SIMILARITY_THRESHOLD")

    # Feeds
    rss_feeds: Optional[str] = Field(default=None, alias="RSS_FEEDS")

    # Pipeline tuning
    max_articles_per_run: int = Field(default=60, alias="MAX_ARTICLES_PER_RUN")
    lookback_hours: int = Field(default=48, alias="LOOKBACK_HOURS")

    # Scheduler
    scheduler_enabled: bool = Field(default=True, alias="SCHEDULER_ENABLED")
    scheduler_interval_minutes: int = Field(default=60, alias="SCHEDULER_INTERVAL_MINUTES")

    # CORS (for frontend)
    cors_allow_origins: str = Field(default="http://127.0.0.1:5500,http://localhost:5500", alias="CORS_ALLOW_ORIGINS")

    def parsed_rss_feeds(self) -> List[Dict[str, str]]:
        """Returns a list of {source, url} feed definitions."""

        default = [
            {"source": "BBC", "url": "http://feeds.bbci.co.uk/news/rss.xml"},
            {"source": "Al Jazeera", "url": "https://www.aljazeera.com/xml/rss/all.xml"},
            # Reuters RSS availability is inconsistent; override via RSS_FEEDS if needed.
            {"source": "Reuters", "url": "https://feeds.reuters.com/reuters/topNews"},
        ]

        if not self.rss_feeds:
            return default

        try:
            parsed: Any = json.loads(self.rss_feeds)
            if isinstance(parsed, list):
                feeds: List[Dict[str, str]] = []
                for item in parsed:
                    if not isinstance(item, dict):
                        continue
                    source = str(item.get("source", "")).strip()
                    url = str(item.get("url", "")).strip()
                    if source and url:
                        feeds.append({"source": source, "url": url})
                return feeds or default
        except Exception:
            return default

        return default

    def parsed_cors_origins(self) -> List[str]:
        return [o.strip() for o in self.cors_allow_origins.split(",") if o.strip()]


settings = Settings()

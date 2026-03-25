-- Schema for AI News Intelligence System
-- Run this against your Postgres database (example: ai_news)

CREATE TABLE IF NOT EXISTS clusters (
    id SERIAL PRIMARY KEY,
    centroid_embedding JSONB NOT NULL,
    item_count INTEGER NOT NULL DEFAULT 0,
    label TEXT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS articles (
    id SERIAL PRIMARY KEY,
    url TEXT NOT NULL UNIQUE,
    source VARCHAR(64) NOT NULL,
    title TEXT NOT NULL,
    author VARCHAR(256) NULL,
    published_at TIMESTAMPTZ NULL,
    fetched_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    full_text TEXT NULL,
    summary TEXT NULL,
    insight TEXT NULL,
    category VARCHAR(32) NULL,
    content_hash VARCHAR(64) NOT NULL,
    embedding JSONB NULL,
    cluster_id INTEGER NULL REFERENCES clusters(id) ON DELETE SET NULL,
    importance_score DOUBLE PRECISION NULL
);

CREATE INDEX IF NOT EXISTS ix_articles_source ON articles(source);
CREATE INDEX IF NOT EXISTS ix_articles_category ON articles(category);
CREATE INDEX IF NOT EXISTS ix_articles_published_at ON articles(published_at);
CREATE INDEX IF NOT EXISTS ix_articles_cluster_id ON articles(cluster_id);
CREATE INDEX IF NOT EXISTS ix_articles_content_hash ON articles(content_hash);
CREATE INDEX IF NOT EXISTS ix_articles_source_published ON articles(source, published_at);

CREATE TABLE IF NOT EXISTS daily_reports (
    report_date DATE PRIMARY KEY,
    generated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    payload JSONB NOT NULL,
    story_count INTEGER NOT NULL DEFAULT 0
);

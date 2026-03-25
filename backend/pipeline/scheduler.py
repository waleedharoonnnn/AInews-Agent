from __future__ import annotations

import logging
from typing import Optional

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from backend.app.core.config import settings
from backend.pipeline.run_pipeline import run_pipeline


logger = logging.getLogger("ai-news.scheduler")

_scheduler: Optional[BackgroundScheduler] = None


def start_scheduler() -> None:
    """Starts the APScheduler background scheduler.

    Note: if you run Uvicorn with `--reload`, multiple processes may start.
    For production run without reload.
    """

    global _scheduler
    if _scheduler is not None:
        return

    scheduler = BackgroundScheduler(timezone="UTC")
    scheduler.add_job(
        func=run_pipeline,
        trigger=IntervalTrigger(minutes=settings.scheduler_interval_minutes),
        id="news_pipeline",
        name="Hourly news ingestion pipeline",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )

    scheduler.start()
    _scheduler = scheduler
    logger.info("Scheduler started")

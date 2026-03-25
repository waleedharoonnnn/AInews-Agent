from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.news import router as news_router
from backend.app.core.config import settings
from backend.app.database import init_db
from backend.pipeline.scheduler import start_scheduler


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)
logger = logging.getLogger("ai-news")


app = FastAPI(title="AI News Intelligence System", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.parsed_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"] ,
    allow_headers=["*"],
)

app.include_router(news_router)


@app.on_event("startup")
def on_startup() -> None:
    init_db()

    # Hourly automation
    if settings.scheduler_enabled:
        start_scheduler()
        logger.info("Scheduler enabled (interval=%s minutes)", settings.scheduler_interval_minutes)
    else:
        logger.info("Scheduler disabled")

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI

from gaia.config import settings
from gaia.webhook import router as webhook_router

log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    log.info(
        "Gaia starting — trigger_labels=%s, work_dir=%s, port=%d",
        settings.trigger_label_list,
        settings.work_dir,
        settings.port,
    )
    yield
    log.info("Gaia shutting down")


def create_app() -> FastAPI:
    application = FastAPI(title="Gaia", version="0.1.0", lifespan=lifespan)
    application.include_router(webhook_router)

    @application.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return application


app = create_app()

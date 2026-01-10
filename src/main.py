import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from uvicorn.config import LOGGING_CONFIG

from api.routers import base, users
from core.config import settings
from core.exceptions import CustomException
from core.logging import get_uvicorn_log_config, setup_gcp_logging


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, Any]:
    """Manage application lifecycle."""
    if settings.gcp_monitor:
        setup_gcp_logging()
    yield


app = FastAPI(
    title="FastAPI Cloud Run Template",
    description="Production-ready FastAPI template with GCP Cloud Logging and Tracing",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(base.router)
app.include_router(users.router)


if settings.gcp_monitor:
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

    FastAPIInstrumentor.instrument_app(app)
    print("✓ FastAPI instrumentation enabled")

logger = logging.getLogger(__name__)


@app.exception_handler(CustomException)
async def http_exception_handler(
    request: Request, exc: CustomException
) -> JSONResponse:
    return JSONResponse(str(exc), status_code=422)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.port,
        # Production tuning for Cloud Run
        workers=1,
        loop="uvloop",
        http="httptools",
        lifespan="on",
        log_config=get_uvicorn_log_config()
        if settings.env == "production"
        else LOGGING_CONFIG,
    )

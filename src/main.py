import logging
from contextlib import asynccontextmanager


from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from uvicorn.config import LOGGING_CONFIG


from config import (
    setup,
    get_uvicorn_log_config,
    settings,
)
from exception import CustomException
from routers import base, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle."""
    if settings.gcp_monitor:
        setup()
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
async def http_exception_handler(request: Request, exc: CustomException):
    return JSONResponse(str(exc), status_code=422)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.port,
        # Production tuning for Cloud Run
        workers=1,  # Cloud Run handles scaling horizontally; 1 worker per container is ideal for 1 vCPU
        loop="uvloop",  # Use the fastest event loop available
        http="httptools",  # Use the fastest HTTP parser
        lifespan="on",  # Ensure startup/shutdown events (like OpenTelemetry setup) run correctly
        proxy_headers=True,  # Important: Cloud Run sits behind a Load Balancer; this trusts X-Forwarded-* headers
        forwarded_allow_ips="*",  # Trust all proxies (Cloud Run internal LB IPs vary)
        log_config=get_uvicorn_log_config()
        if settings.env == "production"
        else LOGGING_CONFIG,
    )

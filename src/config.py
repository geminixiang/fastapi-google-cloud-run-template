import logging
import os
from datetime import datetime
from typing import Any

import uvicorn
from opentelemetry.instrumentation.logging import LoggingInstrumentor
from pydantic_settings import BaseSettings
from pythonjsonlogger import jsonlogger


class Settings(BaseSettings):
    """Application settings."""

    env: str = os.getenv("ENV", "development")
    project_id: str = os.getenv("GCP_PROJECT_ID", "")
    port: int = int(os.getenv("PORT", "8080"))

    gcp_monitor: bool = env == "production" and bool(project_id)


settings = Settings()


class JsonFormatter(jsonlogger.JsonFormatter):
    def formatTime(self, record: logging.LogRecord, datefmt: str | None = None) -> str:
        # Format the timestamp as RFC 3339 with microsecond precision
        isoformat = datetime.fromtimestamp(record.created).isoformat()
        return f"{isoformat}Z"

    def add_fields(
        self,
        log_data: dict[str, Any],
        record: logging.LogRecord,
        message_dict: dict[str, Any],
    ) -> None:
        super().add_fields(log_data, record, message_dict)

        if "logging.googleapis.com/trace" in log_data:
            trace_id = log_data["logging.googleapis.com/trace"]
            if trace_id and not trace_id.startswith("projects/"):
                log_data["logging.googleapis.com/trace"] = (
                    f"projects/{settings.project_id}/traces/{trace_id}"
                )


def setup_structured_logging() -> None:
    LoggingInstrumentor().instrument()

    log_handler = logging.StreamHandler()
    formatter = JsonFormatter(
        "%(asctime)s %(levelname)s %(message)s %(otelTraceID)s %(otelSpanID)s %(otelTraceSampled)s",  # noqa: E501
        rename_fields={
            "levelname": "severity",
            "asctime": "timestamp",
            "otelTraceID": "logging.googleapis.com/trace",
            "otelSpanID": "logging.googleapis.com/spanId",
            "otelTraceSampled": "logging.googleapis.com/trace_sampled",
        },
    )
    log_handler.setFormatter(formatter)
    logging.basicConfig(
        level=logging.INFO,
        handlers=[log_handler],
    )


def setup_tracing() -> None:
    """Configure GCP Cloud Trace."""
    from opentelemetry import trace
    from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor

    tracer_provider = TracerProvider()
    trace.set_tracer_provider(tracer_provider)

    cloud_trace_exporter = CloudTraceSpanExporter(project_id=settings.project_id)
    tracer_provider.add_span_processor(BatchSpanProcessor(cloud_trace_exporter))


def get_uvicorn_log_config() -> dict[str, Any] | str:
    """Return uvicorn logging configuration based on environment."""
    config = uvicorn.config.LOGGING_CONFIG.copy()

    json_formatter_config = {
        "()": "config.JsonFormatter",
        "fmt": "%(asctime)s %(levelname)s %(message)s %(otelTraceID)s %(otelSpanID)s %(otelTraceSampled)s",  # noqa: E501
        "rename_fields": {
            "levelname": "severity",
            "asctime": "timestamp",
        },
    }

    config["formatters"]["default"] = json_formatter_config
    config["formatters"]["access"] = json_formatter_config

    # Ensure handlers use the new formatters
    for handler in config["handlers"].values():
        if "formatter" in handler:
            handler["formatter"] = "default"

    config["handlers"]["access"]["formatter"] = "access"

    if settings.gcp_monitor:
        config["loggers"]["uvicorn.access"]["level"] = "WARNING"

    return config


def setup() -> None:
    setup_tracing()
    print(f"✓ GCP Cloud Trace initialized for project: {settings.project_id}")
    setup_structured_logging()
    print("✓ Application logging set up for GCP Cloud Logging")

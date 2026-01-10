from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Health check response model."""

    status: Literal["healthy"]


class RootResponse(BaseModel):
    """Root endpoint response model."""

    message: str
    status: Literal["healthy"]
    env: str
    gcp_monitor: bool

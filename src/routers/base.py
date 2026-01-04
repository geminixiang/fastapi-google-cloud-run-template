import logging
from config import (
    settings,
)
from model import HealthResponse, RootResponse
from fastapi import APIRouter
from exception import CustomException


router = APIRouter(tags=["default"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=RootResponse)
async def root():
    """Root endpoint."""
    logger.info("Root endpoint accessed")
    return RootResponse(
        message="FastAPI Cloud Run Template",
        status="healthy",
        env=settings.env,
        gcp_monitor=settings.gcp_monitor,
    )


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint for Cloud Run."""
    logger.info("hello from health check")
    return HealthResponse(status="healthy")


@router.get("/api-error")
async def api_error():
    raise CustomException("it's a custom exception")

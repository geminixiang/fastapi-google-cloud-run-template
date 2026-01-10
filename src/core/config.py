import os

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    env: str = os.getenv("ENV", "development")
    project_id: str = os.getenv("GCP_PROJECT_ID", "")
    port: int = int(os.getenv("PORT", "8080"))

    gcp_monitor: bool = env == "production" and bool(project_id)


settings = Settings()

from pydantic import AliasChoices, Field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    env: str = Field(alias="ENV")
    project_id: str = Field(alias="GCP_PROJECT_ID")
    port: int = Field(alias="PORT")

    database_url: PostgresDsn = Field(
        "postgresql+psycopg://postgres:postgres@localhost:5432/testdb",
        validation_alias=AliasChoices("DATABASE_URL", "DATABASE_URI"),
    )

    gcp_monitor: bool = env == "production" and bool(project_id)

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()

from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Literal, Optional
from datetime import datetime


class HealthResponse(BaseModel):
    """Health check response model."""

    status: Literal["healthy"]


class RootResponse(BaseModel):
    """Root endpoint response model."""

    message: str
    status: Literal["healthy"]
    env: str
    gcp_monitor: bool


class UserCreate(BaseModel):
    """Schema for creating a user."""

    email: EmailStr
    name: str


class UserResponse(BaseModel):
    """Schema for user response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str
    created_at: datetime
    updated_at: Optional[datetime] = None

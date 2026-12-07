"""Shared response schemas."""

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """Standardized success response wrapper."""

    success: bool = True
    data: T


class HealthStatus(BaseModel):
    """Health check response payload."""

    status: str
    environment: str
    database: str

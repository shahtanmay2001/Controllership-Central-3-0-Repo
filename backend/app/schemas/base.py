"""
Base Pydantic schemas
Common schemas used across all entities
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    """Base schema with common configuration"""
    model_config = ConfigDict(from_attributes=True)


class TimestampSchema(BaseSchema):
    """Schema with timestamps"""
    id: int
    created_at: datetime
    updated_at: datetime


class PaginationParams(BaseModel):
    """Pagination parameters for list endpoints"""
    page: int = 1
    page_size: int = 50
    sort_by: Optional[str] = None
    sort_order: str = "asc"  # asc or desc


class PaginatedResponse(BaseSchema):
    """Generic paginated response"""
    total: int
    page: int
    page_size: int
    total_pages: int
    items: list


class MessageResponse(BaseSchema):
    """Simple message response"""
    message: str
    success: bool = True


class ErrorResponse(BaseSchema):
    """Error response"""
    error: str
    detail: Optional[str] = None
    success: bool = False

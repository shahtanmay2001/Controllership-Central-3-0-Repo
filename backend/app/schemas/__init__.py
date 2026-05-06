"""
Base Schema Classes
Common response models and base classes
"""
from typing import Generic, TypeVar, Optional, Any, List
from pydantic import BaseModel, Field
from datetime import datetime

DataT = TypeVar('DataT')


class APIResponse(BaseModel, Generic[DataT]):
    """Standard API response wrapper"""
    success: bool = Field(description="Whether the request was successful")
    data: Optional[DataT] = Field(default=None, description="Response data")
    error: Optional[dict] = Field(default=None, description="Error information if success=False")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ErrorResponse(BaseModel):
    """Standard error response"""
    code: str = Field(description="Error code")
    message: str = Field(description="Error message")
    details: Optional[Any] = Field(default=None, description="Additional error details")


class PaginationParams(BaseModel):
    """Pagination parameters for list endpoints"""
    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=50, ge=1, le=1000, description="Items per page")
    sort_by: Optional[str] = Field(default=None, description="Field to sort by")
    sort_order: str = Field(default="asc", pattern="^(asc|desc)$", description="Sort order")


class PaginatedResponse(BaseModel, Generic[DataT]):
    """Paginated response wrapper"""
    items: List[DataT] = Field(description="List of items")
    total: int = Field(description="Total number of items")
    page: int = Field(description="Current page")
    page_size: int = Field(description="Items per page")
    total_pages: int = Field(description="Total number of pages")
    has_next: bool = Field(description="Whether there are more pages")
    has_previous: bool = Field(description="Whether there are previous pages")


class FilterParams(BaseModel):
    """Common filter parameters"""
    search: Optional[str] = Field(default=None, description="Search term")
    status: Optional[str] = Field(default=None, description="Filter by status")
    region: Optional[str] = Field(default=None, description="Filter by region")
    site_code: Optional[str] = Field(default=None, description="Filter by site")
    date_from: Optional[datetime] = Field(default=None, description="Filter from date")
    date_to: Optional[datetime] = Field(default=None, description="Filter to date")


class BaseDBSchema(BaseModel):
    """Base schema with common database fields"""
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


class BulkOperationRequest(BaseModel):
    """Request for bulk operations"""
    operation: str = Field(description="Operation type: update, delete, etc.")
    ids: List[int] = Field(description="List of record IDs")
    data: Optional[dict] = Field(default=None, description="Data for update operations")


class BulkOperationResponse(BaseModel):
    """Response for bulk operations"""
    total: int = Field(description="Total items processed")
    successful: int = Field(description="Successfully processed items")
    failed: int = Field(description="Failed items")
    errors: List[dict] = Field(default_factory=list, description="List of errors")

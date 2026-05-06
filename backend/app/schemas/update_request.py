"""
Update Request schemas
"""
from typing import Optional, Any, Dict
from datetime import datetime
from pydantic import Field
from app.schemas.base import BaseSchema, TimestampSchema


class UpdateRequestBase(BaseSchema):
    """Base update request fields"""
    request_type: str = Field(..., max_length=100)
    request_data: Dict[str, Any]  # JSON data
    justification: Optional[str] = None


class CRUpdateRequestCreate(UpdateRequestBase):
    """Create Central Repository update request"""
    requestor_name: str
    requestor_email: str
    activity_id: Optional[int] = None
    data_gathering_id: Optional[str] = None


class WTUpdateRequestCreate(UpdateRequestBase):
    """Create Work Transition update request"""
    requestor_name: str
    requestor_email: str
    work_transition_id: int


class EmployeeUpdateRequestCreate(UpdateRequestBase):
    """Create Employee update request"""
    requestor_name: str
    requestor_email: str
    employee_id: Optional[int] = None


class UpdateRequestReview(BaseSchema):
    """Review update request"""
    request_status: str = Field(..., max_length=50)  # Approved, Rejected, In Progress
    review_notes: Optional[str] = None


class UpdateRequestResponse(BaseSchema):
    """Update request response"""
    id: int
    requestor_name: str
    requestor_email: str
    request_type: str
    request_data: Dict[str, Any]
    justification: Optional[str] = None
    request_status: str
    reviewed_by: Optional[str] = None
    review_notes: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime


class UpdateRequestListItem(BaseSchema):
    """Update request list item"""
    id: int
    request_type: str
    requestor_name: str
    request_status: str
    created_at: datetime

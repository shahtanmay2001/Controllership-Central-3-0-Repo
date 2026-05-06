"""
Issue Log and Activity Note schemas
"""
from typing import Optional
from datetime import datetime
from pydantic import Field
from app.schemas.base import BaseSchema, TimestampSchema


class IssueLogBase(BaseSchema):
    """Base issue log fields"""
    activity_id: Optional[int] = None
    work_transition_id: Optional[int] = None
    issue_type: str = Field(..., max_length=100)
    issue_description: str
    severity: str = Field(..., max_length=50)  # Low, Medium, High
    resolution_owner_id: int


class IssueLogCreate(IssueLogBase):
    """Create issue log"""
    requestor_email: str
    requestor_name: Optional[str] = None


class IssueLogUpdate(BaseSchema):
    """Update issue log"""
    issue_status: Optional[str] = None
    resolution_owner_id: Optional[int] = None
    resolution_notes: Optional[str] = None


class IssueLogResponse(IssueLogBase, TimestampSchema):
    """Issue log response"""
    data_gathering_id: Optional[str] = None
    activity_details_level_4: Optional[str] = None
    requestor_email: str
    requestor_name: Optional[str] = None
    resolution_owner_email: str
    issue_status: str
    resolution_notes: Optional[str] = None
    resolution_date: Optional[datetime] = None


class IssueLogListItem(BaseSchema):
    """Issue log list item"""
    id: int
    issue_type: str
    severity: str
    issue_status: str
    requestor_name: Optional[str] = None
    resolution_owner_email: str
    created_at: datetime


class ActivityNoteBase(BaseSchema):
    """Base activity note fields"""
    activity_id: int
    note_type: str = Field(..., max_length=50)
    note_phase: Optional[str] = Field(None, max_length=50)
    note_text: str


class ActivityNoteCreate(ActivityNoteBase):
    """Create activity note"""
    author_email: str
    author_name: Optional[str] = None
    work_transition_id: Optional[int] = None


class ActivityNoteResponse(ActivityNoteBase, TimestampSchema):
    """Activity note response"""
    author_email: str
    author_name: Optional[str] = None
    work_transition_id: Optional[int] = None

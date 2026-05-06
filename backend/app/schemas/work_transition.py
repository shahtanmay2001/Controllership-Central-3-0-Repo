"""
Work Transition Schemas
"""
from typing import Optional
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime, date


class WorkTransitionBase(BaseModel):
    """Base work transition fields"""
    activity_id: Optional[int] = None
    line_number: str = Field(max_length=50)
    phase: str = Field(max_length=100, description="Transition phase")
    phase_status: str = Field(default="Not Started", max_length=50)
    transition_type: Optional[str] = Field(None, max_length=50)
    from_owner: Optional[str] = Field(None, max_length=200)
    from_owner_email: Optional[EmailStr] = None
    to_owner: Optional[str] = Field(None, max_length=200)
    to_owner_email: Optional[EmailStr] = None
    site_code: Optional[str] = Field(None, max_length=50)
    site_name: Optional[str] = Field(None, max_length=200)
    region: Optional[str] = Field(None, max_length=50)
    planned_start_date: Optional[date] = None
    actual_start_date: Optional[date] = None
    planned_end_date: Optional[date] = None
    actual_end_date: Optional[date] = None
    completion_percentage: int = Field(default=0, ge=0, le=100)
    phase_comments: Optional[str] = None
    blockers: Optional[str] = None
    next_steps: Optional[str] = None
    requires_approval: bool = False
    is_on_schedule: bool = True
    is_escalated: bool = False


class WorkTransitionCreate(WorkTransitionBase):
    """Create work transition"""
    created_by: str = Field(max_length=200)


class WorkTransitionUpdate(BaseModel):
    """Update work transition"""
    phase: Optional[str] = Field(None, max_length=100)
    phase_status: Optional[str] = Field(None, max_length=50)
    transition_type: Optional[str] = Field(None, max_length=50)
    from_owner: Optional[str] = Field(None, max_length=200)
    from_owner_email: Optional[EmailStr] = None
    to_owner: Optional[str] = Field(None, max_length=200)
    to_owner_email: Optional[EmailStr] = None
    planned_start_date: Optional[date] = None
    actual_start_date: Optional[date] = None
    planned_end_date: Optional[date] = None
    actual_end_date: Optional[date] = None
    completion_percentage: Optional[int] = Field(None, ge=0, le=100)
    phase_comments: Optional[str] = None
    blockers: Optional[str] = None
    next_steps: Optional[str] = None
    is_on_schedule: Optional[bool] = None
    is_escalated: Optional[bool] = None
    updated_by: str = Field(max_length=200)


class WorkTransitionResponse(WorkTransitionBase):
    """Work transition response"""
    id: int
    days_in_phase: Optional[int] = None
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    approval_comments: Optional[str] = None
    is_active: bool
    created_by: str
    created_at: datetime
    updated_by: Optional[str] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class PhaseUpdateRequest(BaseModel):
    """Request to update phase status"""
    phase_status: str = Field(max_length=50, description="New phase status")
    completion_percentage: int = Field(ge=0, le=100)
    phase_comments: Optional[str] = None
    updated_by: str


class ApprovalRequest(BaseModel):
    """Request for phase approval"""
    approved: bool = Field(description="Approved or rejected")
    approval_comments: Optional[str] = Field(None, description="Approval comments")
    approved_by: str = Field(description="User approving the phase")


class WorkTransitionSummary(BaseModel):
    """Work transition statistics"""
    total_transitions: int
    by_phase: dict[str, int] = Field(default_factory=dict)
    by_status: dict[str, int] = Field(default_factory=dict)
    escalated_count: int
    overdue_count: int
    pending_approval_count: int

"""
Activity Schemas
Request/Response models for activity operations
"""
from typing import Optional
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime, date
from decimal import Decimal


class ActivityBase(BaseModel):
    """Base activity fields"""
    line_number: str = Field(max_length=50, description="Unique activity line number")
    activity_type: str = Field(max_length=100, description="Type of activity")
    sub_activity: Optional[str] = Field(None, max_length=200, description="Sub-activity")
    activity_description: Optional[str] = Field(None, description="Detailed description")
    site_code: str = Field(max_length=50, description="Site code")
    site_name: Optional[str] = Field(None, max_length=200)
    region: Optional[str] = Field(None, max_length=50)
    segment: Optional[str] = Field(None, max_length=50)
    controller_name: Optional[str] = Field(None, max_length=200)
    controller_email: Optional[EmailStr] = None
    frequency: Optional[str] = Field(None, max_length=50)
    month: Optional[str] = Field(None, max_length=20)
    working_days_needed: Optional[int] = None
    first_owner: Optional[str] = Field(None, max_length=200)
    first_owner_email: Optional[EmailStr] = None
    second_owner: Optional[str] = Field(None, max_length=200)
    second_owner_email: Optional[EmailStr] = None
    status: str = Field(default="Active", max_length=50)
    current_phase: Optional[str] = Field(None, max_length=50)
    phase_status: Optional[str] = None
    start_date: Optional[date] = None
    due_date: Optional[date] = None
    completion_date: Optional[date] = None
    estimated_hours: Optional[Decimal] = None
    actual_hours: Optional[Decimal] = None
    complexity_score: Optional[int] = Field(None, ge=1, le=5, description="1-5 scale")
    is_critical: bool = False
    is_month_end: bool = False
    requires_sox: bool = False


class ActivityCreate(ActivityBase):
    """Schema for creating new activity"""
    created_by: str = Field(max_length=200, description="User creating the activity")


class ActivityUpdate(BaseModel):
    """Schema for updating activity (all fields optional)"""
    activity_type: Optional[str] = Field(None, max_length=100)
    sub_activity: Optional[str] = Field(None, max_length=200)
    activity_description: Optional[str] = None
    site_code: Optional[str] = Field(None, max_length=50)
    site_name: Optional[str] = Field(None, max_length=200)
    region: Optional[str] = Field(None, max_length=50)
    segment: Optional[str] = Field(None, max_length=50)
    controller_name: Optional[str] = Field(None, max_length=200)
    controller_email: Optional[EmailStr] = None
    frequency: Optional[str] = Field(None, max_length=50)
    month: Optional[str] = Field(None, max_length=20)
    working_days_needed: Optional[int] = None
    first_owner: Optional[str] = Field(None, max_length=200)
    first_owner_email: Optional[EmailStr] = None
    second_owner: Optional[str] = Field(None, max_length=200)
    second_owner_email: Optional[EmailStr] = None
    status: Optional[str] = Field(None, max_length=50)
    current_phase: Optional[str] = Field(None, max_length=50)
    phase_status: Optional[str] = None
    start_date: Optional[date] = None
    due_date: Optional[date] = None
    completion_date: Optional[date] = None
    estimated_hours: Optional[Decimal] = None
    actual_hours: Optional[Decimal] = None
    complexity_score: Optional[int] = Field(None, ge=1, le=5)
    is_critical: Optional[bool] = None
    is_month_end: Optional[bool] = None
    requires_sox: Optional[bool] = None
    updated_by: str = Field(max_length=200, description="User updating the activity")


class ActivityResponse(ActivityBase):
    """Schema for activity response - includes ALL fields"""
    id: int
    # New fields
    title: Optional[str] = None
    activity_type_category: Optional[str] = None
    activity_location: Optional[str] = None
    # Classification
    fin_statement_category: Optional[str] = None
    normalized_activity_name: Optional[str] = None
    purpose: Optional[str] = None
    system_application: Optional[str] = None
    north_star: Optional[str] = None
    gfa_fsc: Optional[str] = None
    # Timing
    workday_kpi: Optional[str] = None
    time_kpi: Optional[str] = None
    week: Optional[str] = None
    total_estimated_time: Optional[str] = None
    est_time: Optional[str] = None
    sequential_number: Optional[str] = None
    # Personnel
    employee_id: Optional[str] = None
    crm_id: Optional[str] = None
    crm_name: Optional[str] = None
    crm_email: Optional[str] = None
    responsible_id: Optional[str] = None
    responsible_name: Optional[str] = None
    responsible_email: Optional[str] = None
    current_team_owner: Optional[str] = None
    # Control & SOP
    control_id: Optional[str] = None
    sop_link: Optional[str] = None
    sop_exist: Optional[str] = None
    # Scope
    in_transition_scope: Optional[str] = None
    in_optimization_scope: Optional[str] = None
    # Metadata
    is_deleted: bool = False
    created_by: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_by: Optional[str] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None
    deleted_by: Optional[str] = None
    
    class Config:
        from_attributes = True


class ActivityListItem(BaseModel):
    """Simplified activity for list views"""
    id: int
    line_number: str
    activity_type: str
    sub_activity: Optional[str]
    site_code: str
    site_name: Optional[str]
    region: Optional[str]
    first_owner: Optional[str]
    first_owner_email: Optional[EmailStr]
    status: str
    current_phase: Optional[str]
    due_date: Optional[date]
    is_critical: bool
    is_month_end: bool
    
    class Config:
        from_attributes = True


class ActivityFilterParams(BaseModel):
    """Advanced filter parameters for activities"""
    search: Optional[str] = Field(None, description="Search in line_number, activity_type, description")
    activity_type: Optional[str] = None
    site_code: Optional[str] = None
    region: Optional[str] = None
    segment: Optional[str] = None
    status: Optional[str] = None
    frequency: Optional[str] = None
    month: Optional[str] = None
    first_owner_email: Optional[EmailStr] = None
    is_critical: Optional[bool] = None
    is_month_end: Optional[bool] = None
    requires_sox: Optional[bool] = None
    due_date_from: Optional[date] = None
    due_date_to: Optional[date] = None
    is_deleted: bool = False


class ActivityBulkUpdate(BaseModel):
    """Bulk update activities"""
    activity_ids: list[int] = Field(description="List of activity IDs to update")
    updates: ActivityUpdate = Field(description="Updates to apply")


class ActivityExportRequest(BaseModel):
    """Request for exporting activities"""
    format: str = Field(default="excel", pattern="^(excel|csv|pdf)$")
    filters: Optional[ActivityFilterParams] = None
    columns: Optional[list[str]] = Field(None, description="Specific columns to export")


class ActivityImportRequest(BaseModel):
    """Request for importing activities"""
    file_path: str = Field(description="Path to import file")
    overwrite_existing: bool = Field(default=False, description="Overwrite existing activities")
    skip_errors: bool = Field(default=False, description="Skip rows with errors")


class ActivityImportResponse(BaseModel):
    """Response for activity import"""
    total_rows: int
    successful: int
    failed: int
    errors: list[dict] = Field(default_factory=list)
    imported_ids: list[int] = Field(default_factory=list)


class ActivitySummary(BaseModel):
    """Activity statistics summary"""
    total_activities: int
    active_activities: int
    completed_activities: int
    overdue_activities: int
    critical_activities: int
    month_end_activities: int
    by_region: dict[str, int] = Field(default_factory=dict)
    by_status: dict[str, int] = Field(default_factory=dict)
    by_phase: dict[str, int] = Field(default_factory=dict)

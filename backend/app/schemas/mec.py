"""
Month End Checklist (MEC) schemas
"""
from typing import Optional
from datetime import date
from pydantic import Field
from app.schemas.base import BaseSchema, TimestampSchema


class MECStatusResponse(BaseSchema):
    """MEC status response"""
    id: int
    mec_enabled: bool
    current_period: Optional[str] = None
    updated_by: Optional[str] = None


class MECToggleRequest(BaseSchema):
    """Toggle MEC on/off"""
    mec_enabled: bool
    current_period: Optional[str] = None


class MECItemBase(BaseSchema):
    """Base MEC item fields"""
    activity_id: int
    checklist_item_name: str
    assigned_to_id: int
    due_date: Optional[date] = None
    period: str


class MECItemCreate(MECItemBase):
    """Create MEC item"""
    pass


class MECItemUpdate(BaseSchema):
    """Update MEC item"""
    checklist_status: Optional[str] = None  # Pending, In Progress, Completed
    assigned_to_id: Optional[int] = None
    due_date: Optional[date] = None
    completed_date: Optional[date] = None


class MECItemResponse(MECItemBase, TimestampSchema):
    """MEC item response"""
    data_gathering_id: Optional[str] = None
    activity_details_level_4: Optional[str] = None
    site_id: Optional[int] = None
    site_name: Optional[str] = None
    checklist_status: str
    assigned_to_name: Optional[str] = None
    completed_date: Optional[date] = None


class MECItemListItem(BaseSchema):
    """MEC item list item"""
    id: int
    data_gathering_id: Optional[str] = None
    checklist_item_name: str
    checklist_status: str
    assigned_to_name: Optional[str] = None
    due_date: Optional[date] = None
    period: str

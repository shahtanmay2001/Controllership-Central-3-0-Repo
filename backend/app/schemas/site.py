"""
Site schemas
"""
from typing import Optional
from pydantic import Field
from app.schemas.base import BaseSchema, TimestampSchema


class SiteBase(BaseSchema):
    """Base site fields"""
    site_code: str = Field(..., max_length=50)
    site_name: str = Field(..., max_length=200)
    region: Optional[str] = Field(None, max_length=50)
    location: Optional[str] = Field(None, max_length=100)
    segment: Optional[str] = Field(None, max_length=50)
    site_controller_email: Optional[str] = Field(None, max_length=200)
    tm_email: Optional[str] = Field(None, max_length=200)
    pm_email: Optional[str] = Field(None, max_length=200)
    is_active: bool = True


class SiteCreate(SiteBase):
    """Create site"""
    pass


class SiteUpdate(BaseSchema):
    """Update site - all fields optional"""
    site_name: Optional[str] = None
    region: Optional[str] = None
    location: Optional[str] = None
    segment: Optional[str] = None
    site_controller_email: Optional[str] = None
    tm_email: Optional[str] = None
    pm_email: Optional[str] = None
    is_active: Optional[bool] = None


class SiteResponse(SiteBase, TimestampSchema):
    """Site response"""
    pass


class SiteListItem(BaseSchema):
    """Site list item"""
    id: int
    site_code: str
    site_name: str
    region: Optional[str] = None
    segment: Optional[str] = None
    is_active: bool


class ProjectBase(BaseSchema):
    """Base project fields"""
    project_code: str = Field(..., max_length=50)
    project_name: str = Field(..., max_length=200)
    project_owner_email: Optional[str] = None
    status: Optional[str] = None
    description: Optional[str] = None
    is_active: bool = True


class ProjectCreate(ProjectBase):
    """Create project"""
    pass


class ProjectUpdate(BaseSchema):
    """Update project"""
    project_name: Optional[str] = None
    project_owner_email: Optional[str] = None
    status: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class ProjectResponse(ProjectBase, TimestampSchema):
    """Project response"""
    pass


class ControlBase(BaseSchema):
    """Base control fields"""
    control_code: str = Field(..., max_length=50)
    control_name: str = Field(..., max_length=500)
    control_profile: Optional[str] = None
    control_category: Optional[str] = None
    description: Optional[str] = None
    is_active: bool = True


class ControlCreate(ControlBase):
    """Create control"""
    pass


class ControlUpdate(BaseSchema):
    """Update control"""
    control_name: Optional[str] = None
    control_profile: Optional[str] = None
    control_category: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class ControlResponse(ControlBase, TimestampSchema):
    """Control response"""
    pass

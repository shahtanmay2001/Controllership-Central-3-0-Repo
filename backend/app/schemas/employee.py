"""
Employee schemas
"""
from typing import Optional
from pydantic import EmailStr, Field
from app.schemas.base import BaseSchema, TimestampSchema


class EmployeeBase(BaseSchema):
    """Base employee fields"""
    employee_number: str = Field(..., max_length=50)
    employee_name: str = Field(..., max_length=200)
    employee_email: EmailStr
    user_type: Optional[str] = Field(None, max_length=50)
    role_id: Optional[int] = None
    team_id: Optional[int] = None
    location: Optional[str] = Field(None, max_length=100)
    manager_email: Optional[str] = Field(None, max_length=200)
    is_active: bool = True


class EmployeeCreate(EmployeeBase):
    """Create employee"""
    password: Optional[str] = Field(None, min_length=8)  # Optional if using Azure AD


class EmployeeUpdate(BaseSchema):
    """Update employee - all fields optional"""
    employee_name: Optional[str] = Field(None, max_length=200)
    user_type: Optional[str] = Field(None, max_length=50)
    role_id: Optional[int] = None
    team_id: Optional[int] = None
    location: Optional[str] = Field(None, max_length=100)
    manager_email: Optional[str] = Field(None, max_length=200)
    is_active: Optional[bool] = None


class EmployeeResponse(EmployeeBase, TimestampSchema):
    """Employee response"""
    role_name: Optional[str] = None
    team_name: Optional[str] = None


class EmployeeListItem(BaseSchema):
    """Employee list item (simplified)"""
    id: int
    employee_number: str
    employee_name: str
    employee_email: str
    user_type: Optional[str] = None
    team_name: Optional[str] = None
    is_active: bool

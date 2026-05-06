"""
Supporting tables - Templates, Links, Sprints, etc.
"""
from sqlalchemy import Column, String, Boolean, Date, Text

from app.models.base import BaseModel


class SOPApprover(BaseModel):
    """SOP Approvers"""
    __tablename__ = "sop_approvers"
    
    approver_email = Column(String(200), nullable=False, index=True)
    approver_name = Column(String(200))
    team = Column(String(100), index=True)
    approval_level = Column(String(50))  # 1 = First Level, 2 = Second Level, etc.
    is_active = Column(Boolean, default=True, index=True)


class Sprint(BaseModel):
    """Sprint planning"""
    __tablename__ = "sprints"
    
    sprint_name = Column(String(100), nullable=False)
    start_date = Column(Date)
    end_date = Column(Date)
    status = Column(String(50), index=True)  # Planning, Active, Completed
    description = Column(Text)


class Template(BaseModel):
    """Template repository"""
    __tablename__ = "templates"
    
    template_name = Column(String(200), nullable=False)
    template_category = Column(String(100), index=True)  # SOP, Training, Report, etc.
    file_url = Column(String(500))
    description = Column(Text)
    is_active = Column(Boolean, default=True, index=True)


class UsefulLink(BaseModel):
    """Useful links repository"""
    __tablename__ = "useful_links"
    
    link_title = Column(String(200), nullable=False)
    link_url = Column(String(500), nullable=False)
    link_category = Column(String(100))
    description = Column(Text)
    is_active = Column(Boolean, default=True, index=True)


class ChangeHub(BaseModel):
    """Change tracking"""
    __tablename__ = "change_hub"
    
    change_type = Column(String(100))  # Feature, Bug Fix, Enhancement
    change_title = Column(String(200), nullable=False)
    change_description = Column(Text)
    affected_module = Column(String(100))
    implemented_by = Column(String(200))
    implementation_date = Column(Date)
    status = Column(String(50), index=True)  # Planned, In Progress, Deployed, Rolled Back


class GeneralRequest(BaseModel):
    """General support requests"""
    __tablename__ = "general_requests"
    
    requestor_name = Column(String(200), nullable=False)
    requestor_email = Column(String(200), nullable=False, index=True)
    request_category = Column(String(100))  # Support, Feature Request, Bug Report
    request_title = Column(String(200), nullable=False)
    request_description = Column(Text, nullable=False)
    priority = Column(String(50))  # Low, Medium, High, Critical
    status = Column(String(50), default='New', index=True)  # New, In Progress, Resolved, Closed
    assigned_to = Column(String(200), index=True)
    resolution_notes = Column(Text)
    resolved_at = Column(Date)

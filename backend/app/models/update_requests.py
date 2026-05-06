"""
Update Request models (RUR - Record Update Request)
6 tables for different entity types
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class CentralRepositoryUpdateRequest(BaseModel):
    """Central Repository update requests"""
    __tablename__ = "central_repository_update_requests"
    
    # Requestor
    requestor_name = Column(String(200), nullable=False)
    requestor_email = Column(String(200), nullable=False, index=True)
    
    # Request Type
    request_type = Column(String(100), nullable=False, index=True)
    # Location, Time, Process/Subprocess, Controls, Ownership, SOP, North Star, 
    # Financial Statement Category, Month End, New Activities Upload
    
    # Activity Reference
    activity_id = Column(Integer, ForeignKey("activities_central_repository.id"))
    data_gathering_id = Column(String(100))
    
    # Request Details (JSON format for flexibility)
    request_data = Column(Text, nullable=False)  # JSON with specific fields per request type
    justification = Column(Text)
    
    # Status
    request_status = Column(String(50), default='Pending', index=True)
    # Pending, Approved, Rejected, In Progress, Completed
    reviewed_by = Column(String(200))
    review_notes = Column(Text)
    reviewed_at = Column(DateTime)
    
    def __repr__(self):
        return f"<CRRequest {self.id}: {self.request_type} - {self.request_status}>"


class WorkTransitionUpdateRequest(BaseModel):
    """Work Transition update requests"""
    __tablename__ = "work_transition_update_requests"
    
    requestor_name = Column(String(200), nullable=False)
    requestor_email = Column(String(200), nullable=False, index=True)
    
    request_type = Column(String(100), nullable=False, index=True)
    # Process/SubProcess, Time, Ownership, SOP, Projects, Transition Phases
    
    work_transition_id = Column(Integer, ForeignKey("work_transitions.id"), nullable=False, index=True)
    request_data = Column(Text, nullable=False)
    justification = Column(Text)
    
    request_status = Column(String(50), default='Pending', index=True)
    reviewed_by = Column(String(200))
    review_notes = Column(Text)
    reviewed_at = Column(DateTime)
    
    def __repr__(self):
        return f"<WTRequest {self.id}: {self.request_type}>"


class EmployeeUpdateRequest(BaseModel):
    """Employee update requests"""
    __tablename__ = "employee_update_requests"
    
    requestor_name = Column(String(200), nullable=False)
    requestor_email = Column(String(200), nullable=False, index=True)
    
    request_type = Column(String(100), nullable=False)
    # User Information, User Profile, New User
    
    employee_id = Column(Integer, ForeignKey("employees.id"))
    request_data = Column(Text, nullable=False)
    justification = Column(Text)
    
    request_status = Column(String(50), default='Pending', index=True)
    reviewed_by = Column(String(200))
    review_notes = Column(Text)
    reviewed_at = Column(DateTime)


class SitesUpdateRequest(BaseModel):
    """Sites update requests"""
    __tablename__ = "sites_update_requests"
    
    requestor_name = Column(String(200), nullable=False)
    requestor_email = Column(String(200), nullable=False)
    request_type = Column(String(100), nullable=False)
    site_id = Column(Integer, ForeignKey("sites.id"))
    request_data = Column(Text, nullable=False)
    justification = Column(Text)
    request_status = Column(String(50), default='Pending', index=True)
    reviewed_by = Column(String(200))
    review_notes = Column(Text)
    reviewed_at = Column(DateTime)


class ProjectsUpdateRequest(BaseModel):
    """Projects update requests"""
    __tablename__ = "projects_update_requests"
    
    requestor_name = Column(String(200), nullable=False)
    requestor_email = Column(String(200), nullable=False)
    request_type = Column(String(100), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id"))
    request_data = Column(Text, nullable=False)
    justification = Column(Text)
    request_status = Column(String(50), default='Pending', index=True)
    reviewed_by = Column(String(200))
    review_notes = Column(Text)
    reviewed_at = Column(DateTime)


class ControlsUpdateRequest(BaseModel):
    """Controls update requests"""
    __tablename__ = "controls_update_requests"
    
    requestor_name = Column(String(200), nullable=False)
    requestor_email = Column(String(200), nullable=False)
    request_type = Column(String(100), nullable=False)
    control_id = Column(Integer, ForeignKey("controls.id"))
    request_data = Column(Text, nullable=False)
    justification = Column(Text)
    request_status = Column(String(50), default='Pending', index=True)
    reviewed_by = Column(String(200))
    review_notes = Column(Text)
    reviewed_at = Column(DateTime)

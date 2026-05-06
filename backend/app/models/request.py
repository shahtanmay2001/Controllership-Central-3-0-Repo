"""
Update Request Models
Handles all update request types: CR, WT, Employee, Sites, Projects, Controls
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Index, JSON
from sqlalchemy.sql import func

from app.core.database import Base


class CentralRepositoryUpdateRequest(Base):
    """Central Repository Update Requests"""
    __tablename__ = "cr_update_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    request_number = Column(String(50), unique=True, nullable=False, index=True)
    request_type = Column(String(50), nullable=False, index=True)  # "New", "Update", "Delete"
    
    # Activity reference
    line_number = Column(String(50), ForeignKey("activities_central_repository.line_number"))
    activity_id = Column(Integer)
    
    # Request details (JSON field stores all changes)
    requested_changes = Column(JSON)
    reason_for_change = Column(Text, nullable=False)
    business_justification = Column(Text)
    
    # Requester info
    requested_by = Column(String(200), nullable=False)
    requested_by_email = Column(String(200), nullable=False, index=True)
    request_date = Column(DateTime(timezone=True), nullable=False)
    
    # Approval workflow
    status = Column(String(50), default="Pending", index=True)
    # Statuses: "Pending", "Under Review", "Approved", "Rejected", "Implemented", "Cancelled"
    
    approver_email = Column(String(200), index=True)
    approved_by = Column(String(200))
    approved_at = Column(DateTime(timezone=True))
    approval_comments = Column(Text)
    
    # Implementation
    implemented_by = Column(String(200))
    implemented_at = Column(DateTime(timezone=True))
    implementation_notes = Column(Text)
    
    # Uploaded file reference
    uploaded_file_path = Column(String(500))  # Path to stored CSV file
    
    # Timeline
    target_implementation_date = Column(DateTime(timezone=True))
    actual_implementation_date = Column(DateTime(timezone=True))
    
    # Priority
    priority = Column(String(50), default="Normal")  # "Urgent", "High", "Normal", "Low"
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    __table_args__ = (
        Index('idx_cr_status_requester', 'status', 'requested_by_email'),
        Index('idx_cr_status_approver', 'status', 'approver_email'),
    )
    
    def __repr__(self):
        return f"<CRUpdateRequest {self.request_number}>"


class WorkTransitionUpdateRequest(Base):
    """Work Transition Update Requests"""
    __tablename__ = "wt_update_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    request_number = Column(String(50), unique=True, nullable=False, index=True)
    request_type = Column(String(50), nullable=False)
    
    # Work transition reference
    work_transition_id = Column(Integer, ForeignKey("work_transitions.id"))
    line_number = Column(String(50))
    
    requested_changes = Column(JSON)
    reason_for_change = Column(Text, nullable=False)
    
    requested_by = Column(String(200), nullable=False)
    requested_by_email = Column(String(200), nullable=False, index=True)
    request_date = Column(DateTime(timezone=True), nullable=False)
    
    status = Column(String(50), default="Pending", index=True)
    approver_email = Column(String(200), index=True)
    approved_by = Column(String(200))
    approved_at = Column(DateTime(timezone=True))
    approval_comments = Column(Text)
    
    priority = Column(String(50), default="Normal")
    
    # Uploaded file reference
    uploaded_file_path = Column(String(500))  # Path to stored CSV file
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<WTUpdateRequest {self.request_number}>"


class EmployeeUpdateRequest(Base):
    """Employee Update Requests"""
    __tablename__ = "employee_update_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    request_number = Column(String(50), unique=True, nullable=False, index=True)
    request_type = Column(String(50), nullable=False)
    
    employee_id = Column(Integer, ForeignKey("employees.id"))
    employee_number = Column(String(50))
    
    requested_changes = Column(JSON)
    reason_for_change = Column(Text, nullable=False)
    
    requested_by = Column(String(200), nullable=False)
    requested_by_email = Column(String(200), nullable=False, index=True)
    request_date = Column(DateTime(timezone=True), nullable=False)
    
    status = Column(String(50), default="Pending", index=True)
    approver_email = Column(String(200), index=True)
    approved_by = Column(String(200))
    approved_at = Column(DateTime(timezone=True))
    
    priority = Column(String(50), default="Normal")
    
    # Uploaded file reference
    uploaded_file_path = Column(String(500))  # Path to stored CSV file
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<EmployeeUpdateRequest {self.request_number}>"


class SiteUpdateRequest(Base):
    """Site Update Requests"""
    __tablename__ = "site_update_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    request_number = Column(String(50), unique=True, nullable=False, index=True)
    request_type = Column(String(50), nullable=False)
    
    site_id = Column(Integer, ForeignKey("sites.id"))
    site_code = Column(String(50))
    
    requested_changes = Column(JSON)
    reason_for_change = Column(Text, nullable=False)
    
    requested_by = Column(String(200), nullable=False)
    requested_by_email = Column(String(200), nullable=False, index=True)
    request_date = Column(DateTime(timezone=True), nullable=False)
    
    status = Column(String(50), default="Pending", index=True)
    approver_email = Column(String(200), index=True)
    approved_by = Column(String(200))
    approved_at = Column(DateTime(timezone=True))
    
    priority = Column(String(50), default="Normal")
    
    # Uploaded file reference
    uploaded_file_path = Column(String(500))  # Path to stored CSV file
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<SiteUpdateRequest {self.request_number}>"


class ProjectUpdateRequest(Base):
    """Project Update Requests"""
    __tablename__ = "project_update_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    request_number = Column(String(50), unique=True, nullable=False, index=True)
    request_type = Column(String(50), nullable=False)
    
    project_id = Column(Integer, ForeignKey("projects.id"))
    project_code = Column(String(50))
    
    requested_changes = Column(JSON)
    reason_for_change = Column(Text, nullable=False)
    
    requested_by = Column(String(200), nullable=False)
    requested_by_email = Column(String(200), nullable=False, index=True)
    request_date = Column(DateTime(timezone=True), nullable=False)
    
    status = Column(String(50), default="Pending", index=True)
    approver_email = Column(String(200), index=True)
    approved_by = Column(String(200))
    approved_at = Column(DateTime(timezone=True))
    
    priority = Column(String(50), default="Normal")
    
    # Uploaded file reference
    uploaded_file_path = Column(String(500))  # Path to stored CSV file
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<ProjectUpdateRequest {self.request_number}>"


class ControlUpdateRequest(Base):
    """Control Update Requests"""
    __tablename__ = "control_update_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    request_number = Column(String(50), unique=True, nullable=False, index=True)
    request_type = Column(String(50), nullable=False)
    
    control_id = Column(Integer, ForeignKey("controls.id"))
    control_number = Column(String(50))
    
    requested_changes = Column(JSON)
    reason_for_change = Column(Text, nullable=False)
    
    requested_by = Column(String(200), nullable=False)
    requested_by_email = Column(String(200), nullable=False, index=True)
    request_date = Column(DateTime(timezone=True), nullable=False)
    
    status = Column(String(50), default="Pending", index=True)
    approver_email = Column(String(200), index=True)
    approved_by = Column(String(200))
    approved_at = Column(DateTime(timezone=True))
    
    priority = Column(String(50), default="Normal")
    
    # Uploaded file reference
    uploaded_file_path = Column(String(500))  # Path to stored CSV file
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<ControlUpdateRequest {self.request_number}>"

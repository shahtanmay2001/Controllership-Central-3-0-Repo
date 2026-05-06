"""
Issue Log and Activity Notes models
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Index
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class IssueLogWT(BaseModel):
    """
    Issue Log model for Work Transitions
    Links issues to work transition records
    """
    __tablename__ = "issue_log_wt"
    
    # Activity Reference
    activity_id = Column(Integer, ForeignKey("activities_central_repository.id"), index=True)
    data_gathering_id = Column(String(100))
    activity_details_level_4 = Column(String(500))
    work_transition_id = Column(Integer, ForeignKey("work_transitions.id"), index=True)
    
    # Issue Details
    issue_type = Column(String(100))  # System, Process, Training, Documentation, etc.
    issue_description = Column(Text, nullable=False)
    severity = Column(String(50), nullable=False, index=True)  # Low, Medium, High
    issue_status = Column(String(50), default='Submitted', index=True)  # Submitted, In Progress, Completed
    
    # People
    requestor_email = Column(String(200))
    requestor_name = Column(String(200))
    resolution_owner_id = Column(Integer, index=True)  # Removed FK constraint for flexibility
    resolution_owner_email = Column(String(200))
    
    # Resolution
    resolution_notes = Column(Text)
    resolution_date = Column(DateTime)
    
    # Relationships (no back_populates since these reference existing models)
    work_transition = relationship("WorkTransition", back_populates="issues_wt")
    
    def __repr__(self):
        return f"<Issue {self.id}: {self.issue_type} - {self.severity}>"

# ActivityNote is defined in support.py

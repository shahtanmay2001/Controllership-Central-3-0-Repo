"""
Issue Log Model
Tracks issues and resolutions - matches Power Apps Issue Log structure
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, Text, ForeignKey, Index
from sqlalchemy.sql import func

from app.core.database import Base


class IssueLog(Base):
    __tablename__ = "issue_log"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Issue identification
    issue_number = Column(String(50), unique=True, nullable=False, index=True)
    issue_title = Column(String(300))  # Optional - may auto-generate from activity
    issue_description = Column(Text, nullable=False)
    
    # Categorization - Power Apps fields
    issue_type = Column(String(100), index=True)
    # Types: "Activity Deferred", "Activity No Longer Needed", "Activity Not Performed to Expectation",
    #        "Activity Reassignment", "Duplicate", "Prioritization (Level Load) issue", 
    #        "Resource Availability", "SOP/Process Issues"
    
    severity = Column(String(50), index=True)
    # Severity: "High", "Low"
    
    activity_phase = Column(String(100))
    # Phases: "Guided", "SOP Hand Off/Observation"
    
    priority = Column(String(50), default="Medium", index=True)
    # Priorities (legacy): "Critical", "High", "Medium", "Low"
    
    # Activity/Central Repository link
    central_repository_id = Column(Integer, ForeignKey("activities_central_repository.id"), index=True)
    activity_details = Column(String(500))  # Level 4 description from activity
    
    # Project/Site info (from Work Transition context)
    project_name = Column(String(300), index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    site = Column(String(100), index=True)
    segment = Column(String(100))
    region = Column(String(100))
    
    # Requestor (person reporting the issue)
    requestor = Column(String(200))  # Email of person who raised issue
    
    # Trainer info (from Work Transition)
    trainer_id = Column(Integer, ForeignKey("employees.id"))
    trainer_name = Column(String(200))
    
    # Trainee info (from Work Transition)
    trainee_id = Column(Integer, ForeignKey("employees.id"))
    trainee_name = Column(String(200))
    
    # Project Manager info
    project_manager_id = Column(Integer, ForeignKey("employees.id"))
    project_manager_name = Column(String(200))
    
    # Transition Manager info
    transition_manager_id = Column(Integer, ForeignKey("employees.id"))
    transition_manager_name = Column(String(200))
    
    # PM/TM Comments
    pm_tm_comments = Column(Text)
    
    # Resolution Owner (assigned to resolve)
    resolution_owner_id = Column(Integer, ForeignKey("employees.id"), index=True)
    resolution_owner = Column(String(200))
    resolution_owner_comments = Column(Text)
    
    # Status tracking
    status = Column(String(50), default="Open", index=True)
    # Statuses: "Open", "In Progress", "Completed"
    
    # Legacy fields (kept for backward compatibility)
    affected_activity = Column(String(50))
    affected_site = Column(String(50))
    affected_process = Column(String(200))
    reported_by = Column(String(200))
    reported_by_email = Column(String(200), index=True)
    assigned_to = Column(String(200))
    assigned_to_email = Column(String(200), index=True)
    resolution_status = Column(String(50))
    resolution_description = Column(Text)
    
    # Timeline
    reported_date = Column(DateTime(timezone=True), index=True)
    target_resolution_date = Column(DateTime(timezone=True))
    actual_resolution_date = Column(DateTime(timezone=True))
    closed_date = Column(DateTime(timezone=True))
    
    # Impact assessment (legacy)
    business_impact = Column(Text)
    affected_users_count = Column(Integer)
    estimated_hours_lost = Column(Integer)
    
    # Root cause analysis (legacy)
    root_cause = Column(Text)
    corrective_action = Column(Text)
    preventive_action = Column(Text)
    
    # Flags (legacy)
    is_escalated = Column(Boolean, default=False)
    is_recurring = Column(Boolean, default=False)
    requires_sox_review = Column(Boolean, default=False)
    
    # Metadata
    created_by = Column(String(200))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_by = Column(String(200))
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    resolved_by = Column(String(200))
    resolved_at = Column(DateTime(timezone=True))
    
    # Indexes
    __table_args__ = (
        Index('idx_issue_priority_status', 'priority', 'status'),
        Index('idx_issue_assignee_status', 'assigned_to_email', 'status'),
        Index('idx_issue_type_priority', 'issue_type', 'priority'),
        Index('idx_issue_reported_date', 'reported_date'),
        Index('idx_issue_resolution_owner', 'resolution_owner_id'),
        Index('idx_issue_project', 'project_name'),
        Index('idx_issue_site', 'site'),
    )
    
    def __repr__(self):
        return f"<IssueLog {self.issue_number}: {self.issue_title or self.activity_details}>"
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "issue_number": self.issue_number,
            "issue_title": self.issue_title,
            "issue_description": self.issue_description,
            "issue_type": self.issue_type,
            "priority": self.priority,
            "severity": self.severity,
            "activity_phase": self.activity_phase,
            # Power Apps fields
            "central_repository_id": self.central_repository_id,
            "activity_details": self.activity_details,
            "project_name": self.project_name,
            "project_id": self.project_id,
            "site": self.site,
            "segment": self.segment,
            "region": self.region,
            "requestor": self.requestor,
            "trainer_id": self.trainer_id,
            "trainer_name": self.trainer_name,
            "trainee_id": self.trainee_id,
            "trainee_name": self.trainee_name,
            "project_manager_id": self.project_manager_id,
            "project_manager_name": self.project_manager_name,
            "transition_manager_id": self.transition_manager_id,
            "transition_manager_name": self.transition_manager_name,
            "pm_tm_comments": self.pm_tm_comments,
            "resolution_owner_id": self.resolution_owner_id,
            "resolution_owner": self.resolution_owner,
            "resolution_owner_comments": self.resolution_owner_comments,
            # Legacy fields
            "affected_activity": self.affected_activity,
            "affected_site": self.affected_site,
            "affected_process": self.affected_process,
            "reported_by": self.reported_by,
            "reported_by_email": self.reported_by_email,
            "assigned_to": self.assigned_to,
            "assigned_to_email": self.assigned_to_email,
            "status": self.status,
            "resolution_status": self.resolution_status,
            "resolution_description": self.resolution_description,
            "reported_date": self.reported_date.isoformat() if self.reported_date else None,
            "target_resolution_date": self.target_resolution_date.isoformat() if self.target_resolution_date else None,
            "actual_resolution_date": self.actual_resolution_date.isoformat() if self.actual_resolution_date else None,
            "closed_date": self.closed_date.isoformat() if self.closed_date else None,
            "business_impact": self.business_impact,
            "affected_users_count": self.affected_users_count,
            "estimated_hours_lost": self.estimated_hours_lost,
            "root_cause": self.root_cause,
            "corrective_action": self.corrective_action,
            "preventive_action": self.preventive_action,
            "is_escalated": self.is_escalated,
            "is_recurring": self.is_recurring,
            "requires_sox_review": self.requires_sox_review,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_by": self.updated_by,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "resolved_by": self.resolved_by,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
        }

"""
Work Transition Model
Tracks activity phase transitions and workflow status
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, Text, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class WorkTransition(Base):
    __tablename__ = "work_transitions"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Link to activity
    activity_id = Column(Integer, ForeignKey("activities_central_repository.id"), index=True)
    line_number = Column(String(50), nullable=False, index=True)
    
    # Phase information
    phase = Column(String(100), nullable=False, index=True)
    # Phases: "India Intake", "Onsite Review", "Process Documentation", 
    #         "Training & Testing", "Go-Live", "Hypercare", "Closure"
    
    phase_status = Column(String(50), default="Not Started", index=True)
    # Statuses: "Not Started", "In Progress", "On Hold", "Completed", "Blocked"
    
    # Transition details
    transition_type = Column(String(50))  # "New", "Transfer", "Backup", "Rotation"
    from_owner = Column(String(200))
    from_owner_email = Column(String(200))
    to_owner = Column(String(200))
    to_owner_email = Column(String(200), index=True)
    
    # Site and organizational
    site_code = Column(String(50), index=True)
    site_name = Column(String(200))
    region = Column(String(50))
    segment = Column(String(50))  # Copied from activity
    
    # Activity details copied from source activity (CopyActivitiestoWorkTransitionsTable)
    activity_description = Column(Text)  # "ActivityDetails" from flow
    current_team_owner = Column(String(200))  # "CurrentTeamOwner" from flow
    current_owner_id = Column(String(50))  # "EmployeeID" → "CurrentOwnerID" from flow
    process = Column(String(100))  # "Process" → "FutureTeamProcess"
    subprocess = Column(String(200))  # "Subprocess" → "FutureTeamSubProcess"
    sop_link = Column(String(500))  # "SOPLink"
    frequency = Column(String(50))  # "Frequency"
    workday_kpi = Column(String(50))  # "WorkDayKPI"
    time_kpi = Column(String(50))  # "TimeKPI"
    week_field = Column(String(50))  # "Week"
    total_estimated_time = Column(String(50))  # "TotalEstimatedTime"
    est_time = Column(String(50))  # "EstTime"
    
    # Transition phase statuses (from CopyActivitiestoWorkTransitionsTable flow)
    cross_training_status = Column(String(50), default="Not Started")
    guided_status = Column(String(50), default="Not Started")
    unguided_status = Column(String(50), default="Not Started")
    
    # SOP tracking
    sop_status = Column(String(50), default="Not Started")
    
    # Project & Sprint
    project_id = Column(String(50))
    project_name = Column(String(200))
    sprint = Column(String(100))
    
    # Future ownership
    future_team_owner = Column(String(200))
    future_sop_approver_name = Column(String(200))
    future_sop_approver_email = Column(String(200))
    
    # Activity reference
    data_gathering_id = Column(String(100))
    
    # Timeline
    planned_start_date = Column(DateTime(timezone=True))
    actual_start_date = Column(DateTime(timezone=True))
    planned_end_date = Column(DateTime(timezone=True), index=True)
    actual_end_date = Column(DateTime(timezone=True))
    
    # Progress tracking
    completion_percentage = Column(Integer, default=0)  # 0-100
    days_in_phase = Column(Integer)
    
    # Comments and notes
    phase_comments = Column(Text)
    blockers = Column(Text)
    next_steps = Column(Text)
    
    # Approvals
    requires_approval = Column(Boolean, default=False)
    approved_by = Column(String(200))
    approved_at = Column(DateTime(timezone=True))
    approval_comments = Column(Text)
    
    # Flags
    is_on_schedule = Column(Boolean, default=True)
    is_escalated = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    # Metadata
    created_by = Column(String(200), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_by = Column(String(200))
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    issues_wt = relationship("IssueLogWT", back_populates="work_transition", lazy="selectin")
    # notes relationship removed - ActivityNote doesn't have work_transition_id FK
    
    # Indexes
    __table_args__ = (
        Index('idx_wt_activity_phase', 'activity_id', 'phase'),
        Index('idx_wt_status_owner', 'phase_status', 'to_owner_email'),
        Index('idx_wt_site_phase', 'site_code', 'phase'),
        Index('idx_wt_phase_enddate', 'phase', 'planned_end_date'),
    )
    
    def __repr__(self):
        return f"<WorkTransition {self.line_number} - {self.phase}>"
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "activity_id": self.activity_id,
            "line_number": self.line_number,
            "phase": self.phase,
            "phase_status": self.phase_status,
            "transition_type": self.transition_type,
            "from_owner": self.from_owner,
            "from_owner_email": self.from_owner_email,
            "to_owner": self.to_owner,
            "to_owner_email": self.to_owner_email,
            "site_code": self.site_code,
            "site_name": self.site_name,
            "region": self.region,
            "segment": self.segment,
            "activity_description": self.activity_description,
            "current_team_owner": self.current_team_owner,
            "current_owner_id": self.current_owner_id,
            "process": self.process,
            "subprocess": self.subprocess,
            "sop_link": self.sop_link,
            "frequency": self.frequency,
            "workday_kpi": self.workday_kpi,
            "time_kpi": self.time_kpi,
            "week_field": self.week_field,
            "total_estimated_time": self.total_estimated_time,
            "est_time": self.est_time,
            "cross_training_status": self.cross_training_status,
            "guided_status": self.guided_status,
            "unguided_status": self.unguided_status,
            "planned_start_date": self.planned_start_date.isoformat() if self.planned_start_date else None,
            "actual_start_date": self.actual_start_date.isoformat() if self.actual_start_date else None,
            "planned_end_date": self.planned_end_date.isoformat() if self.planned_end_date else None,
            "actual_end_date": self.actual_end_date.isoformat() if self.actual_end_date else None,
            "completion_percentage": self.completion_percentage,
            "days_in_phase": self.days_in_phase,
            "phase_comments": self.phase_comments,
            "blockers": self.blockers,
            "next_steps": self.next_steps,
            "requires_approval": self.requires_approval,
            "approved_by": self.approved_by,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
            "approval_comments": self.approval_comments,
            "sop_status": self.sop_status,
            "project_id": self.project_id,
            "project_name": self.project_name,
            "sprint": self.sprint,
            "future_team_owner": self.future_team_owner,
            "future_sop_approver_name": self.future_sop_approver_name,
            "future_sop_approver_email": self.future_sop_approver_email,
            "data_gathering_id": self.data_gathering_id,
            "is_on_schedule": self.is_on_schedule,
            "is_escalated": self.is_escalated,
            "is_active": self.is_active,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_by": self.updated_by,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

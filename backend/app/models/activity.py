"""
Activity Central Repository Model
Core activity tracking - designed for 200,000+ records with proper indexing
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, Text, Numeric, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class ActivityCentralRepository(Base):
    __tablename__ = "activities_central_repository"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Activity identification
    title = Column(String(100), index=True)  # "Title" - activity reference number (e.g. 18951)
    line_number = Column(String(50), unique=True, nullable=False, index=True)
    activity_type = Column(String(100), nullable=False, index=True)  # "Process (Level 2)"
    activity_type_category = Column(String(200))  # "Activity Type" - separate classification column
    sub_activity = Column(String(200))  # "Sub Process (Level 3)"
    activity_description = Column(Text)  # "Activity Details (Level 4)"
    
    # Site and organizational data
    site_code = Column(String(50), ForeignKey("sites.id"), nullable=False, index=True)  # "Site ID"
    site_name = Column(String(200))  # "Site"
    activity_location = Column(String(50))  # "Activity Location" (e.g. NAC)
    region = Column(String(50), index=True)
    segment = Column(String(50), index=True)
    controller_name = Column(String(200))
    controller_email = Column(String(200))
    
    # Activity classification
    fin_statement_category = Column(String(200))  # "Fin Statement Category"
    normalized_activity_name = Column(String(300))  # "Normalized Activity Name"
    purpose = Column(String(500))  # "Purpose"
    system_application = Column(String(200))  # "System Application"
    north_star = Column(String(200))  # "North Star"
    gfa_fsc = Column(String(200))  # "GFA FSC"
    
    # Activity details
    frequency = Column(String(50), index=True)  # Monthly, Quarterly, Yearly, etc.
    month = Column(String(20))
    working_days_needed = Column(Integer)
    workday_kpi = Column(String(50))  # "Work Day KPI" (e.g. WD14)
    time_kpi = Column(String(50))  # "Time KPI" (e.g. Monthly)
    week = Column(String(50))  # "Week" (e.g. Week3)
    total_estimated_time = Column(String(50))  # "Total Estimated Time in Minutes"
    est_time = Column(String(50))  # "Est Time in hr as per frequency"
    sequential_number = Column(String(50))  # "S.No."
    
    # Personnel assignments
    first_owner = Column(String(200))  # "Activity Current Owner"
    first_owner_email = Column(String(200), index=True)
    employee_id = Column(String(50))  # "Employee ID"
    second_owner = Column(String(200))
    second_owner_email = Column(String(200))
    crm_id = Column(String(50))  # "CRM ID"
    crm_name = Column(String(200))  # "CRM Name"
    crm_email = Column(String(200))  # Email resolved from Employee table using CRM ID/Name
    responsible_id = Column(String(50))  # "Responsible ID"
    responsible_name = Column(String(200))  # "Responsible Name"
    responsible_email = Column(String(200))  # Email resolved from Employee table using Responsible ID/Name
    current_team_owner = Column(String(200))  # "Activity Current Team Owner"
    
    # Control & SOP
    control_id = Column(String(50))  # "Control ID"
    sop_link = Column(String(500))  # "SOP Link"
    sop_exist = Column(String(50))  # "SOP" (Yes/No)
    
    # Status and tracking
    status = Column(String(50), default="Active", index=True)
    current_phase = Column(String(50))  # Maps to work_transitions.phase
    phase_status = Column(String(50))
    in_transition_scope = Column(String(10))  # "In Transition Scope" (Yes/No)
    in_optimization_scope = Column(String(10))  # "In Optimization Scope" (Yes/No)
    
    # Timeline
    start_date = Column(DateTime(timezone=True))
    due_date = Column(DateTime(timezone=True), index=True)
    completion_date = Column(DateTime(timezone=True))
    
    # Financial/effort tracking
    estimated_hours = Column(Numeric(10, 2))
    actual_hours = Column(Numeric(10, 2))
    complexity_score = Column(Integer)  # 1-5 scale
    
    # Flags and indicators
    is_critical = Column(Boolean, default=False)
    is_month_end = Column(Boolean, default=False, index=True)  # "In Month End Check List Scope"
    requires_sox = Column(Boolean, default=False)
    is_deleted = Column(Boolean, default=False, index=True)
    
    # Metadata
    created_by = Column(String(200), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_by = Column(String(200))
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True))
    deleted_by = Column(String(200))
    
    # Additional indexes for performance
    __table_args__ = (
        Index('idx_activity_site_status', 'site_code', 'status'),
        Index('idx_activity_owner_status', 'first_owner_email', 'status'),
        Index('idx_activity_frequency_month', 'frequency', 'month'),
        Index('idx_activity_due_date_status', 'due_date', 'status'),
        Index('idx_activity_type_site', 'activity_type', 'site_code'),
        Index('idx_activity_region_segment', 'region', 'segment'),
    )
    
    def __repr__(self):
        return f"<Activity {self.line_number}: {self.activity_type}>"
    
    def to_dict(self, include_relations=False):
        """Convert model to dictionary"""
        data = {
            "id": self.id,
            "line_number": self.line_number,
            "activity_type": self.activity_type,
            "sub_activity": self.sub_activity,
            "activity_description": self.activity_description,
            "site_code": self.site_code,
            "site_name": self.site_name,
            "activity_location": self.activity_location,
            "region": self.region,
            "segment": self.segment,
            "controller_name": self.controller_name,
            "controller_email": self.controller_email,
            "fin_statement_category": self.fin_statement_category,
            "normalized_activity_name": self.normalized_activity_name,
            "purpose": self.purpose,
            "system_application": self.system_application,
            "north_star": self.north_star,
            "gfa_fsc": self.gfa_fsc,
            "frequency": self.frequency,
            "month": self.month,
            "working_days_needed": self.working_days_needed,
            "workday_kpi": self.workday_kpi,
            "time_kpi": self.time_kpi,
            "week": self.week,
            "total_estimated_time": self.total_estimated_time,
            "est_time": self.est_time,
            "sequential_number": self.sequential_number,
            "first_owner": self.first_owner,
            "first_owner_email": self.first_owner_email,
            "employee_id": self.employee_id,
            "second_owner": self.second_owner,
            "second_owner_email": self.second_owner_email,
            "crm_id": self.crm_id,
            "crm_name": self.crm_name,
            "responsible_id": self.responsible_id,
            "responsible_name": self.responsible_name,
            "current_team_owner": self.current_team_owner,
            "control_id": self.control_id,
            "sop_link": self.sop_link,
            "sop_exist": self.sop_exist,
            "status": self.status,
            "current_phase": self.current_phase,
            "phase_status": self.phase_status,
            "in_transition_scope": self.in_transition_scope,
            "in_optimization_scope": self.in_optimization_scope,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "completion_date": self.completion_date.isoformat() if self.completion_date else None,
            "estimated_hours": float(self.estimated_hours) if self.estimated_hours else None,
            "actual_hours": float(self.actual_hours) if self.actual_hours else None,
            "complexity_score": self.complexity_score,
            "is_critical": self.is_critical,
            "is_month_end": self.is_month_end,
            "requires_sox": self.requires_sox,
            "is_deleted": self.is_deleted,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_by": self.updated_by,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        return data

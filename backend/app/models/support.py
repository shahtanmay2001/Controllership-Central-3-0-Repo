"""
Supporting Models: Role, Team, Project, Control, and other entities
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, Text, ForeignKey, Numeric
from sqlalchemy.sql import func

from app.core.database import Base


class Role(Base):
    """User roles in the system"""
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    role_name = Column(String(100), unique=True, nullable=False)
    role_description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<Role {self.role_name}>"


class Team(Base):
    """Teams in the organization"""
    __tablename__ = "teams"
    
    id = Column(Integer, primary_key=True, index=True)
    team_name = Column(String(100), unique=True, nullable=False)
    team_description = Column(Text)
    team_lead_email = Column(String(200))
    region = Column(String(50))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<Team {self.team_name}>"


class Project(Base):
    """Projects tracking"""
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    project_code = Column(String(50), unique=True, nullable=False, index=True)
    project_name = Column(String(200), nullable=False)  # "Project Name" / Title
    project_description = Column(Text)
    project_type = Column(String(50))
    project_manager_email = Column(String(200))  # Stores manager name from SP
    project_manager_id = Column(String(50))  # "Project Manager ID" from SP
    transition_manager = Column(String(200))  # "Transition Manager" from SP
    transition_manager_id = Column(String(50))  # "Transition Manager ID" from SP
    project_location = Column(String(200))  # "Project Location" from SP (e.g. "Pune")
    sponsor_email = Column(String(200))
    start_date = Column(String(50))
    target_end_date = Column(String(50))
    actual_end_date = Column(String(50))
    status = Column(String(50), default="Active", index=True)
    budget = Column(Numeric(15, 2))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Project {self.project_code}: {self.project_name}>"


class Control(Base):
    """Control definitions for compliance"""
    __tablename__ = "controls"
    
    id = Column(Integer, primary_key=True, index=True)
    control_number = Column(String(50), unique=True, nullable=False, index=True)
    control_name = Column(String(200), nullable=False)
    control_description = Column(Text)
    process = Column(String(100))  # "Process" from SP (e.g. INV, PTP, RTR)
    control_type = Column(String(50), index=True)  # "Preventive", "Detective", "Corrective"
    control_category = Column(String(100))
    frequency = Column(String(50))  # "Frequency" from SP
    north_star_ownership = Column(String(200))  # "North Star Ownership" from SP
    arcs_related = Column(String(50))  # "ARCS Related" from SP (ARCS / NON ARCS)
    control_owner_email = Column(String(200))
    is_sox_control = Column(Boolean, default=False)
    is_key_control = Column(Boolean, default=False)
    status = Column(String(50), default="Active")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Control {self.control_number}: {self.control_name}>"


class ActivityNote(Base):
    """Notes and comments on activities"""
    __tablename__ = "activity_notes"
    
    id = Column(Integer, primary_key=True, index=True)
    activity_id = Column(Integer, ForeignKey("activities_central_repository.id"), index=True)
    line_number = Column(String(50))
    note_type = Column(String(50))  # "Comment", "Update", "Resolution", "Issue"
    note_content = Column(Text, nullable=False)
    created_by = Column(String(200), nullable=False)
    created_by_email = Column(String(200))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_internal = Column(Boolean, default=False)
    
    def __repr__(self):
        return f"<ActivityNote {self.id} for {self.line_number}>"


class MonthEndChecklist(Base):
    """Month-end checklist templates"""
    __tablename__ = "month_end_checklist"
    
    id = Column(Integer, primary_key=True, index=True)
    checklist_item = Column(String(300), nullable=False)
    item_description = Column(Text)
    item_category = Column(String(100), index=True)
    sequence_number = Column(Integer)
    responsible_role = Column(String(100))
    is_critical = Column(Boolean, default=False)
    estimated_duration_minutes = Column(Integer)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<MECItem {self.sequence_number}: {self.checklist_item}>"


class MonthEndChecklistStatus(Base):
    """Month-end checklist execution status"""
    __tablename__ = "mec_status"
    
    id = Column(Integer, primary_key=True, index=True)
    checklist_item_id = Column(Integer, ForeignKey("month_end_checklist.id"), index=True)
    period = Column(String(20), nullable=False, index=True)  # "2024-01"
    site_code = Column(String(50), index=True)
    status = Column(String(50), default="Not Started", index=True)
    # Statuses: "Not Started", "In Progress", "Completed", "N/A", "Blocked"
    completed_by = Column(String(200))
    completed_by_email = Column(String(200))
    completed_at = Column(DateTime(timezone=True))
    comments = Column(Text)
    actual_duration_minutes = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<MECStatus {self.period} - Item {self.checklist_item_id}>"


class SOPApprover(Base):
    """SOP approvers configuration"""
    __tablename__ = "sop_approvers"
    
    id = Column(Integer, primary_key=True, index=True)
    approver_name = Column(String(200), nullable=False)
    approver_email = Column(String(200), nullable=False, index=True)
    approval_type = Column(String(100))  # "CR Update", "WT Update", "Project", etc.
    region = Column(String(50))
    is_primary = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<SOPApprover {self.approver_name}>"


class Sprint(Base):
    """Sprint tracking for agile work"""
    __tablename__ = "sprints"
    
    id = Column(Integer, primary_key=True, index=True)
    sprint_name = Column(String(100), nullable=False)
    sprint_number = Column(Integer)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    sprint_goal = Column(Text)
    team_id = Column(Integer, ForeignKey("teams.id"))
    status = Column(String(50), default="Planned")  # "Planned", "Active", "Completed"
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<Sprint {self.sprint_name}>"


class Template(Base):
    """Templates repository"""
    __tablename__ = "templates"
    
    id = Column(Integer, primary_key=True, index=True)
    template_name = Column(String(200), nullable=False)
    template_description = Column(Text)
    template_type = Column(String(50))  # "Document", "Email", "Report", etc.
    file_path = Column(String(500))
    category = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_by = Column(String(200))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Template {self.template_name}>"


class UsefulLink(Base):
    """Useful links repository"""
    __tablename__ = "useful_links"
    
    id = Column(Integer, primary_key=True, index=True)
    link_title = Column(String(200), nullable=False)
    link_url = Column(String(500), nullable=False)
    link_description = Column(Text)
    category = Column(String(100), index=True)
    is_active = Column(Boolean, default=True)
    created_by = Column(String(200))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<UsefulLink {self.link_title}>"


class ChangeHub(Base):
    """Change hub for tracking changes"""
    __tablename__ = "change_hub"
    
    id = Column(Integer, primary_key=True, index=True)
    change_number = Column(String(50), unique=True, nullable=False, index=True)
    change_title = Column(String(300), nullable=False)
    change_description = Column(Text)
    change_type = Column(String(50), index=True)
    impact_level = Column(String(50))
    requested_by = Column(String(200))
    requested_by_email = Column(String(200))
    implementation_date = Column(Date)
    status = Column(String(50), default="Submitted", index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<ChangeHub {self.change_number}>"


class GeneralRequest(Base):
    """General request tracker"""
    __tablename__ = "general_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    request_number = Column(String(50), unique=True, nullable=False, index=True)
    request_title = Column(String(300), nullable=False)
    request_description = Column(Text)
    request_category = Column(String(100), index=True)
    priority = Column(String(50), default="Normal")
    requested_by = Column(String(200), nullable=False)
    requested_by_email = Column(String(200), index=True)
    assigned_to = Column(String(200))
    assigned_to_email = Column(String(200))
    status = Column(String(50), default="New", index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<GeneralRequest {self.request_number}>"


class AuditLog(Base):
    """Comprehensive audit logging"""
    __tablename__ = "audit_log"
    
    id = Column(Integer, primary_key=True, index=True)
    table_name = Column(String(100), nullable=False, index=True)
    record_id = Column(Integer, nullable=False)
    action = Column(String(50), nullable=False, index=True)  # "CREATE", "UPDATE", "DELETE"
    old_values = Column(Text)  # JSON string
    new_values = Column(Text)  # JSON string
    changed_fields = Column(Text)  # Comma-separated list
    user_email = Column(String(200), nullable=False, index=True)
    user_ip = Column(String(50))
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    def __repr__(self):
        return f"<AuditLog {self.action} on {self.table_name}>"


class UserSession(Base):
    """User session tracking"""
    __tablename__ = "user_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), index=True)
    employee_email = Column(String(200), nullable=False, index=True)
    access_token = Column(String(500), unique=True, nullable=False, index=True)
    refresh_token = Column(String(500), unique=True, index=True)
    access_token_expires_at = Column(DateTime(timezone=True), nullable=False)
    refresh_token_expires_at = Column(DateTime(timezone=True), nullable=False)
    is_active = Column(Boolean, default=True)
    ip_address = Column(String(50))
    user_agent = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_activity_at = Column(DateTime(timezone=True))
    logged_out_at = Column(DateTime(timezone=True))
    
    def __repr__(self):
        return f"<UserSession {self.employee_email}>"


class BackgroundJobQueue(Base):
    """Background job queue tracking"""
    __tablename__ = "background_job_queue"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(200), unique=True, nullable=False, index=True)
    job_type = Column(String(100), nullable=False, index=True)
    job_name = Column(String(200))
    job_params = Column(Text)  # JSON string
    status = Column(String(50), default="Pending", index=True)
    # Statuses: "Pending", "Running", "Completed", "Failed", "Cancelled"
    priority = Column(Integer, default=5)
    progress_percentage = Column(Integer, default=0)
    result = Column(Text)
    error_message = Column(Text)
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    started_by = Column(String(200))
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    def __repr__(self):
        return f"<BackgroundJob {self.job_type} - {self.status}>"

"""
System tables - Audit log, user sessions, background jobs
"""
from sqlalchemy import Column, String, Integer, Text, BigInteger, DateTime

from app.models.base import BaseModel


class AuditLog(BaseModel):
    """
    Audit log for compliance
    Tracks all CRUD operations
    """
    __tablename__ = "audit_log"
    
    # Override id to use BigInt for large volume
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    
    user_email = Column(String(200), nullable=False, index=True)
    action = Column(String(100), nullable=False, index=True)  # CREATE, UPDATE, DELETE, LOGIN, EXPORT
    entity_type = Column(String(100), index=True)  # activities, employees, sites, etc.
    entity_id = Column(Integer)
    
    old_values = Column(Text)  # JSON
    new_values = Column(Text)  # JSON
    
    ip_address = Column(String(50))
    user_agent = Column(String(500))
    
    def __repr__(self):
        return f"<AuditLog {self.user_email}: {self.action} {self.entity_type}>"


class UserSession(BaseModel):
    """
    User session management
    Tracks active sessions for JWT invalidation
    """
    __tablename__ = "user_sessions"
    
    user_email = Column(String(200), nullable=False, index=True)
    access_token_jti = Column(String(100), unique=True, index=True)  # JWT ID
    refresh_token_jti = Column(String(100), unique=True, index=True)
    
    ip_address = Column(String(50))
    user_agent = Column(String(500))
    
    expires_at = Column(DateTime, nullable=False, index=True)
    is_active = Column(Boolean, default=True, index=True)
    
    last_activity = Column(DateTime)
    
    def __repr__(self):
        return f"<Session {self.user_email}: {self.access_token_jti[:8]}...>"


class BackgroundJobQueue(BaseModel):
    """
    Background job queue
    Tracks Celery jobs for monitoring
    """
    __tablename__ = "background_job_queue"
    
    job_id = Column(String(100), unique=True, nullable=False, index=True)  # Celery task ID
    job_name = Column(String(200), nullable=False, index=True)
    job_type = Column(String(100))  # sync, excel_process, notification, maintenance
    
    # Parameters
    parameters = Column(Text)  # JSON
    
    # Status
    status = Column(String(50), default='Pending', index=True)  
    # Pending, Running, Completed, Failed, Cancelled
    
    progress = Column(Integer, default=0)  # 0-100
    
    # Results
    result = Column(Text)  # JSON with results or error message
    error_message = Column(Text)
    
    # Timing
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    # User context
    initiated_by = Column(String(200), index=True)
    
    def __repr__(self):
        return f"<Job {self.job_name}: {self.status}>"

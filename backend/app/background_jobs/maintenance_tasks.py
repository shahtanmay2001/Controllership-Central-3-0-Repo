"""
Maintenance tasks
Cleanup, archival, and system maintenance
"""
from celery import Task
from sqlalchemy import select, and_, delete
from datetime import datetime, timedelta

from app.celery_app import celery_app
from app.core.database import get_sync_session
from app.models.system import UserSession, AuditLog, BackgroundJobQueue


class DatabaseTask(Task):
    """Base task with database session"""
    _session = None
    
    @property
    def session(self):
        if self._session is None:
            self._session = get_sync_session()
        return self._session
    
    def after_return(self, *args, **kwargs):
        if self._session is not None:
            self._session.close()


@celery_app.task(base=DatabaseTask, bind=True, name="app.background_jobs.maintenance_tasks.cleanup_expired_sessions")
def cleanup_expired_sessions(self):
    """
    Clean up expired user sessions
    Runs every hour
    """
    session = self.session
    
    try:
        # Delete sessions expired more than 1 day ago
        cutoff = datetime.utcnow() - timedelta(days=1)
        
        result = session.execute(
            delete(UserSession).where(
                and_(
                    UserSession.expires_at < cutoff,
                    UserSession.is_active == False
                )
            )
        )
        
        deleted_count = result.rowcount
        session.commit()
        
        return {"status": "success", "deleted": deleted_count}
    
    except Exception as e:
        session.rollback()
        raise e


@celery_app.task(base=DatabaseTask, bind=True, name="app.background_jobs.maintenance_tasks.archive_old_audit_logs")
def archive_old_audit_logs(self):
    """
    Archive audit logs older than 1 year
    Runs daily
    """
    session = self.session
    
    try:
        # Get audit logs older than 1 year
        cutoff = datetime.utcnow() - timedelta(days=365)
        
        logs = session.execute(
            select(AuditLog).where(AuditLog.created_at < cutoff)
        ).scalars().all()
        
        if logs:
            # In production, export to external storage (S3, Azure Blob, etc.)
            # For now, just count them
            archive_count = len(logs)
            
            # Optionally delete after archival
            # for log in logs:
            #     session.delete(log)
            # session.commit()
            
            return {"status": "success", "archived": archive_count}
        
        return {"status": "success", "archived": 0}
    
    except Exception as e:
        session.rollback()
        raise e


@celery_app.task(base=DatabaseTask, bind=True, name="app.background_jobs.maintenance_tasks.cleanup_old_job_queue")
def cleanup_old_job_queue(self):
    """
    Clean up old completed/failed jobs from queue
    Runs daily
    """
    session = self.session
    
    try:
        # Delete jobs completed/failed more than 7 days ago
        cutoff = datetime.utcnow() - timedelta(days=7)
        
        result = session.execute(
            delete(BackgroundJobQueue).where(
                and_(
                    BackgroundJobQueue.completed_at < cutoff,
                    BackgroundJobQueue.status.in_(["Completed", "Failed", "Cancelled"])
                )
            )
        )
        
        deleted_count = result.rowcount
        session.commit()
        
        return {"status": "success", "deleted": deleted_count}
    
    except Exception as e:
        session.rollback()
        raise e


@celery_app.task(base=DatabaseTask, bind=True, name="app.background_jobs.maintenance_tasks.update_activity_statistics")
def update_activity_statistics(self):
    """
    Update activity statistics and metrics
    Runs daily
    """
    session = self.session
    
    try:
        from sqlalchemy import func
        from app.models.activity import ActivityCentralRepository
        from app.models.work_transition import WorkTransition
        
        # Calculate statistics
        total_activities = session.execute(
            select(func.count(ActivityCentralRepository.id))
        ).scalar()
        
        activities_in_transition = session.execute(
            select(func.count(ActivityCentralRepository.id)).where(
                ActivityCentralRepository.in_transition_scope == True
            )
        ).scalar()
        
        activities_in_mec = session.execute(
            select(func.count(ActivityCentralRepository.id)).where(
                ActivityCentralRepository.in_mec == True
            )
        ).scalar()
        
        active_transitions = session.execute(
            select(func.count(WorkTransition.id)).where(
                WorkTransition.unguided_phase_status != "Trainer - Go-Live"
            )
        ).scalar()
        
        # Store statistics (could be in a separate table or cache)
        statistics = {
            "total_activities": total_activities,
            "activities_in_transition": activities_in_transition,
            "activities_in_mec": activities_in_mec,
            "active_transitions": active_transitions,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return {"status": "success", "statistics": statistics}
    
    except Exception as e:
        session.rollback()
        raise e

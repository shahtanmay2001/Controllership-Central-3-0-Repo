"""
Celery application configuration
Background job processing
"""
from celery import Celery
from app.core.config import get_settings

settings = get_settings()

# Create Celery app
celery_app = Celery(
    "controllership_central",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.background_jobs.sync_tasks",
        "app.background_jobs.request_tasks",
        "app.background_jobs.notification_tasks",
        "app.background_jobs.maintenance_tasks",
    ]
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour
    task_soft_time_limit=3300,  # 55 minutes
    worker_prefetch_multiplier=4,
    worker_max_tasks_per_child=1000,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    result_expires=86400,  # 24 hours
)

# Task routes
celery_app.conf.task_routes = {
    "app.background_jobs.sync_tasks.*": {"queue": "sync"},
    "app.background_jobs.request_tasks.*": {"queue": "requests"},
    "app.background_jobs.notification_tasks.*": {"queue": "notifications"},
    "app.background_jobs.maintenance_tasks.*": {"queue": "maintenance"},
}

# Beat schedule (periodic tasks)
celery_app.conf.beat_schedule = {
    "sync-activities-to-transitions": {
        "task": "app.background_jobs.sync_tasks.sync_activities_to_work_transitions",
        "schedule": 300.0,  # Every 5 minutes
    },
    "sync-activities-to-mec": {
        "task": "app.background_jobs.sync_tasks.sync_activities_to_mec",
        "schedule": 600.0,  # Every 10 minutes
    },
    "cleanup-expired-sessions": {
        "task": "app.background_jobs.maintenance_tasks.cleanup_expired_sessions",
        "schedule": 3600.0,  # Every hour
    },
    "archive-old-audit-logs": {
        "task": "app.background_jobs.maintenance_tasks.archive_old_audit_logs",
        "schedule": 86400.0,  # Daily
    },
}

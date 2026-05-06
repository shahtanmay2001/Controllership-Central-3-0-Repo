"""
Notification tasks
Email notifications for various events
"""
from celery import Task
from sqlalchemy import select
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from app.celery_app import celery_app
from app.core.config import get_settings
from app.core.database import get_sync_session
from app.models.employee import Employee
from app.models.issue_note import IssueLogWT
from app.models.work_transition import WorkTransition

settings = get_settings()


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


def send_email(to_email: str, subject: str, body: str, html_body: str = None):
    """Send email via SMTP"""
    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = settings.SMTP_FROM_EMAIL
        msg["To"] = to_email
        msg["Subject"] = subject
        
        # Add plain text
        msg.attach(MIMEText(body, "plain"))
        
        # Add HTML if provided
        if html_body:
            msg.attach(MIMEText(html_body, "html"))
        
        # Send via SMTP
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            if settings.SMTP_USE_TLS:
                server.starttls()
            if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
                server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.send_message(msg)
        
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False


@celery_app.task(name="app.background_jobs.notification_tasks.send_issue_notification")
def send_issue_notification(issue_id: int):
    """
    Send notification when new issue is created
    """
    session = get_sync_session()
    
    try:
        issue = session.execute(
            select(IssueLogWT).where(IssueLogWT.id == issue_id)
        ).scalar_one_or_none()
        
        if not issue:
            return {"status": "error", "message": "Issue not found"}
        
        subject = f"New Issue Assigned: {issue.issue_type} - {issue.severity}"
        body = f"""
Hello,

A new issue has been assigned to you:

Issue Type: {issue.issue_type}
Severity: {issue.severity}
Description: {issue.issue_description}
Requestor: {issue.requestor_name} ({issue.requestor_email})
Activity: {issue.data_gathering_id}

Please log in to Controllership Central to review and resolve this issue.

Thank you,
Controllership Central System
"""
        
        html_body = f"""
<html>
<body>
<h2>New Issue Assigned</h2>
<p>A new issue has been assigned to you:</p>
<ul>
<li><strong>Issue Type:</strong> {issue.issue_type}</li>
<li><strong>Severity:</strong> <span style="color: {'red' if issue.severity == 'High' else 'orange' if issue.severity == 'Medium' else 'green'};">{issue.severity}</span></li>
<li><strong>Description:</strong> {issue.issue_description}</li>
<li><strong>Requestor:</strong> {issue.requestor_name} ({issue.requestor_email})</li>
<li><strong>Activity:</strong> {issue.data_gathering_id}</li>
</ul>
<p>Please log in to Controllership Central to review and resolve this issue.</p>
</body>
</html>
"""
        
        sent = send_email(issue.resolution_owner_email, subject, body, html_body)
        
        return {"status": "success", "sent": sent}
    
    finally:
        session.close()


@celery_app.task(name="app.background_jobs.notification_tasks.send_work_transition_notification")
def send_work_transition_notification(transition_id: int, notification_type: str):
    """
    Send notification for work transition events
    Types: created, phase_updated, completed
    """
    session = get_sync_session()
    
    try:
        transition = session.execute(
            select(WorkTransition).where(WorkTransition.id == transition_id)
        ).scalar_one_or_none()
        
        if not transition:
            return {"status": "error", "message": "Transition not found"}
        
        if notification_type == "created":
            # Notify trainee
            subject = f"New Work Transition Assigned: {transition.activity_details_level_4}"
            body = f"""
Hello {transition.future_owner_name},

A new work transition has been assigned to you:

Activity: {transition.activity_details_level_4}
Trainer: {transition.current_owner_name}
Site: {transition.segment}

Please log in to Controllership Central to start the knowledge transfer process.

Thank you,
Controllership Central System
"""
            
            send_email(transition.future_owner_email, subject, body)
        
        elif notification_type == "phase_updated":
            # Notify both trainer and trainee
            subject = f"Work Transition Phase Updated: {transition.activity_details_level_4}"
            body = f"""
Hello,

The work transition for "{transition.activity_details_level_4}" has been updated:

SOP Hand-off: {transition.sop_hand_off_status}
Guided Phase: {transition.guided_phase_status}
Unguided Phase: {transition.unguided_phase_status}

Please log in to Controllership Central for details.

Thank you,
Controllership Central System
"""
            
            send_email(transition.current_owner_email, subject, body)
            send_email(transition.future_owner_email, subject, body)
        
        elif notification_type == "completed":
            # Notify both and manager
            subject = f"Work Transition Completed: {transition.activity_details_level_4}"
            body = f"""
Hello,

The work transition for "{transition.activity_details_level_4}" has been completed!

Trainer: {transition.current_owner_name}
Trainee: {transition.future_owner_name}

The activity ownership has been successfully transferred.

Thank you,
Controllership Central System
"""
            
            send_email(transition.current_owner_email, subject, body)
            send_email(transition.future_owner_email, subject, body)
        
        return {"status": "success"}
    
    finally:
        session.close()


@celery_app.task(name="app.background_jobs.notification_tasks.send_request_status_notification")
def send_request_status_notification(request_id: int, request_type: str, status: str, requestor_email: str):
    """
    Send notification when update request status changes
    """
    subject = f"Update Request {status}: {request_type}"
    body = f"""
Hello,

Your update request has been {status.lower()}:

Request Type: {request_type}
Status: {status}
Request ID: {request_id}

Please log in to Controllership Central to view details.

Thank you,
Controllership Central System
"""
    
    sent = send_email(requestor_email, subject, body)
    
    return {"status": "success", "sent": sent}

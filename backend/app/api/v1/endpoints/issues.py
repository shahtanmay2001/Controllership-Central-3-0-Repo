"""
Issues API Endpoint
CRUD operations for Issue Log - matches Power Apps Issue Log structure
"""
import logging
from typing import Optional
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.issue import IssueLog
from app.schemas import APIResponse

router = APIRouter()
logger = logging.getLogger(__name__)

# Issue type options from Power Apps
ISSUE_TYPES = [
    "Activity Deferred",
    "Activity No Longer Needed",
    "Activity Not Performed to Expectation",
    "Activity Reassignment",
    "Duplicate",
    "Prioritization (Level Load) issue",
    "Resource Availability",
    "SOP/Process Issues"
]

# Severity options
SEVERITY_OPTIONS = ["High", "Low"]

# Activity phase options
ACTIVITY_PHASES = ["Guided", "SOP Hand Off/Observation"]

# Status options
STATUS_OPTIONS = ["Open", "In Progress", "Completed"]


@router.get("/options")
async def get_issue_options(
    current_user=Depends(get_current_user),
):
    """Get dropdown options for issue form"""
    return {
        "success": True,
        "data": {
            "issue_types": ISSUE_TYPES,
            "severity_options": SEVERITY_OPTIONS,
            "activity_phases": ACTIVITY_PHASES,
            "status_options": STATUS_OPTIONS,
        }
    }


@router.get("/")
async def list_issues(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=1000),
    search: Optional[str] = Query(None),
    issue_type: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    priority: Optional[str] = Query(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get paginated list of issues with filters"""

    query = select(IssueLog)

    # Apply filters
    if search:
        search_filter = or_(
            IssueLog.issue_number.ilike(f"%{search}%"),
            IssueLog.issue_title.ilike(f"%{search}%"),
            IssueLog.issue_description.ilike(f"%{search}%"),
            IssueLog.reported_by.ilike(f"%{search}%"),
            IssueLog.assigned_to.ilike(f"%{search}%"),
            IssueLog.affected_site.ilike(f"%{search}%"),
            IssueLog.activity_details.ilike(f"%{search}%"),
            IssueLog.project_name.ilike(f"%{search}%"),
            IssueLog.site.ilike(f"%{search}%"),
            IssueLog.requestor.ilike(f"%{search}%"),
            IssueLog.trainer_name.ilike(f"%{search}%"),
            IssueLog.trainee_name.ilike(f"%{search}%"),
            IssueLog.resolution_owner.ilike(f"%{search}%"),
        )
        query = query.where(search_filter)

    if issue_type:
        query = query.where(IssueLog.issue_type == issue_type)
    if severity:
        query = query.where(IssueLog.severity == severity)
    if status_filter:
        query = query.where(IssueLog.status == status_filter)
    if priority:
        query = query.where(IssueLog.priority == priority)

    # Total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Pagination
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size).order_by(IssueLog.id.desc())

    result = await db.execute(query)
    issues = result.scalars().all()

    items = []
    for i in issues:
        items.append({
            "id": i.id,
            "issue_number": i.issue_number,
            "issue_title": i.issue_title,
            "issue_description": i.issue_description,
            "issue_type": i.issue_type,
            "priority": i.priority,
            "severity": i.severity,
            "activity_phase": i.activity_phase,
            # Power Apps fields
            "central_repository_id": i.central_repository_id,
            "activity_details": i.activity_details,
            "project_name": i.project_name,
            "site": i.site,
            "segment": i.segment,
            "region": i.region,
            "requestor": i.requestor,
            "trainer_id": i.trainer_id,
            "trainer_name": i.trainer_name,
            "trainee_id": i.trainee_id,
            "trainee_name": i.trainee_name,
            "project_manager_name": i.project_manager_name,
            "transition_manager_name": i.transition_manager_name,
            "resolution_owner_id": i.resolution_owner_id,
            "resolution_owner": i.resolution_owner,
            # Legacy fields
            "affected_site": i.affected_site,
            "affected_process": i.affected_process,
            "reported_by": i.reported_by,
            "reported_by_email": i.reported_by_email,
            "assigned_to": i.assigned_to,
            "assigned_to_email": i.assigned_to_email,
            "status": i.status,
            "resolution_description": i.resolution_description,
            "reported_date": str(i.reported_date) if i.reported_date else None,
            "created_at": str(i.created_at) if i.created_at else None,
        })

    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return {
        "success": True,
        "data": {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_previous": page > 1,
        }
    }


@router.get("/summary")
async def get_issue_summary(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get issue statistics summary"""
    total = (await db.execute(select(func.count(IssueLog.id)))).scalar() or 0
    open_count = (await db.execute(
        select(func.count(IssueLog.id)).where(IssueLog.status == "Open")
    )).scalar() or 0
    in_progress = (await db.execute(
        select(func.count(IssueLog.id)).where(IssueLog.status == "In Progress")
    )).scalar() or 0
    completed = (await db.execute(
        select(func.count(IssueLog.id)).where(IssueLog.status == "Completed")
    )).scalar() or 0

    # By severity
    high = (await db.execute(
        select(func.count(IssueLog.id)).where(IssueLog.severity == "High")
    )).scalar() or 0
    low = (await db.execute(
        select(func.count(IssueLog.id)).where(IssueLog.severity == "Low")
    )).scalar() or 0

    return {
        "success": True,
        "data": {
            "total": total,
            "open": open_count,
            "in_progress": in_progress,
            "completed": completed,
            "by_severity": {"High": high, "Low": low},
        }
    }


@router.get("/{issue_id}")
async def get_issue(
    issue_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get single issue by ID"""
    result = await db.execute(
        select(IssueLog).where(IssueLog.id == issue_id)
    )
    issue = result.scalar_one_or_none()

    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    return {
        "success": True,
        "data": {
            "id": issue.id,
            "issue_number": issue.issue_number,
            "issue_title": issue.issue_title,
            "issue_description": issue.issue_description,
            "issue_type": issue.issue_type,
            "priority": issue.priority,
            "severity": issue.severity,
            "activity_phase": issue.activity_phase,
            # Power Apps fields
            "central_repository_id": issue.central_repository_id,
            "activity_details": issue.activity_details,
            "project_name": issue.project_name,
            "project_id": issue.project_id,
            "site": issue.site,
            "segment": issue.segment,
            "region": issue.region,
            "requestor": issue.requestor,
            "trainer_id": issue.trainer_id,
            "trainer_name": issue.trainer_name,
            "trainee_id": issue.trainee_id,
            "trainee_name": issue.trainee_name,
            "project_manager_id": issue.project_manager_id,
            "project_manager_name": issue.project_manager_name,
            "transition_manager_id": issue.transition_manager_id,
            "transition_manager_name": issue.transition_manager_name,
            "pm_tm_comments": issue.pm_tm_comments,
            "resolution_owner_id": issue.resolution_owner_id,
            "resolution_owner": issue.resolution_owner,
            "resolution_owner_comments": issue.resolution_owner_comments,
            # Legacy fields
            "affected_activity": issue.affected_activity,
            "affected_site": issue.affected_site,
            "affected_process": issue.affected_process,
            "reported_by": issue.reported_by,
            "reported_by_email": issue.reported_by_email,
            "assigned_to": issue.assigned_to,
            "assigned_to_email": issue.assigned_to_email,
            "status": issue.status,
            "resolution_status": issue.resolution_status,
            "resolution_description": issue.resolution_description,
            "reported_date": str(issue.reported_date) if issue.reported_date else None,
            "target_resolution_date": str(issue.target_resolution_date) if issue.target_resolution_date else None,
            "actual_resolution_date": str(issue.actual_resolution_date) if issue.actual_resolution_date else None,
            "business_impact": issue.business_impact,
            "root_cause": issue.root_cause,
            "corrective_action": issue.corrective_action,
            "preventive_action": issue.preventive_action,
            "is_escalated": issue.is_escalated,
            "is_recurring": issue.is_recurring,
            "created_by": issue.created_by,
            "created_at": str(issue.created_at) if issue.created_at else None,
            "updated_by": issue.updated_by,
            "updated_at": str(issue.updated_at) if issue.updated_at else None,
        }
    }


@router.post("/")
async def create_issue(
    issue_data: dict,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new issue - supports Power Apps fields"""
    # Generate issue number
    count_result = await db.execute(select(func.count(IssueLog.id)))
    count = count_result.scalar() or 0
    issue_number = f"ISS{count + 1:05d}"
    
    # Validate required fields
    issue_type = issue_data.get("issue_type")
    issue_description = issue_data.get("issue_description")
    severity = issue_data.get("severity")
    
    if not issue_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Issue type is required"
        )
    if not issue_description:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Issue description is required"
        )
    if not severity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Severity is required"
        )

    issue = IssueLog(
        issue_number=issue_number,
        issue_title=issue_data.get("issue_title"),
        issue_description=issue_description,
        issue_type=issue_type,
        severity=severity,
        activity_phase=issue_data.get("activity_phase"),
        priority=issue_data.get("priority", "Medium"),
        # Power Apps fields
        central_repository_id=issue_data.get("central_repository_id"),
        activity_details=issue_data.get("activity_details"),
        project_name=issue_data.get("project_name"),
        project_id=issue_data.get("project_id"),
        site=issue_data.get("site"),
        segment=issue_data.get("segment"),
        region=issue_data.get("region"),
        requestor=issue_data.get("requestor") or current_user.employee_email,
        trainer_id=issue_data.get("trainer_id"),
        trainer_name=issue_data.get("trainer_name"),
        trainee_id=issue_data.get("trainee_id"),
        trainee_name=issue_data.get("trainee_name"),
        project_manager_id=issue_data.get("project_manager_id"),
        project_manager_name=issue_data.get("project_manager_name"),
        transition_manager_id=issue_data.get("transition_manager_id"),
        transition_manager_name=issue_data.get("transition_manager_name"),
        resolution_owner_id=issue_data.get("resolution_owner_id"),
        resolution_owner=issue_data.get("resolution_owner"),
        # Legacy fields (for backward compatibility)
        affected_site=issue_data.get("affected_site") or issue_data.get("site"),
        affected_process=issue_data.get("affected_process"),
        reported_by=current_user.employee_name,
        reported_by_email=current_user.employee_email,
        assigned_to=issue_data.get("assigned_to") or issue_data.get("resolution_owner"),
        assigned_to_email=issue_data.get("assigned_to_email"),
        status="Open",
        reported_date=datetime.now(),
        created_by=current_user.employee_email,
    )
    db.add(issue)
    await db.commit()
    await db.refresh(issue)

    logger.info(f"Issue {issue_number} created by {current_user.employee_email}")

    return {
        "success": True,
        "data": {"id": issue.id, "issue_number": issue.issue_number},
        "message": "Issue created successfully"
    }


@router.put("/{issue_id}")
async def update_issue(
    issue_id: int,
    issue_data: dict,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update an existing issue - supports Power Apps fields"""
    result = await db.execute(
        select(IssueLog).where(IssueLog.id == issue_id)
    )
    issue = result.scalar_one_or_none()

    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    # Update allowed fields - includes Power Apps fields
    allowed_fields = [
        # Basic fields
        "issue_title", "issue_description", "issue_type", "priority", "severity",
        "activity_phase", "status",
        # Power Apps fields
        "central_repository_id", "activity_details", "project_name", "project_id",
        "site", "segment", "region", "requestor",
        "trainer_id", "trainer_name", "trainee_id", "trainee_name",
        "project_manager_id", "project_manager_name",
        "transition_manager_id", "transition_manager_name",
        "pm_tm_comments",
        "resolution_owner_id", "resolution_owner", "resolution_owner_comments",
        # Legacy fields
        "affected_site", "affected_process", "assigned_to", "assigned_to_email",
        "resolution_description", "root_cause", "corrective_action",
        "preventive_action", "is_escalated", "business_impact",
    ]
    for field in allowed_fields:
        if field in issue_data:
            setattr(issue, field, issue_data[field])

    # Handle status changes
    if issue_data.get("status") == "Completed" and not issue.actual_resolution_date:
        issue.actual_resolution_date = datetime.now()
        issue.resolved_by = current_user.employee_email
        issue.resolved_at = datetime.now()

    issue.updated_by = current_user.employee_email

    await db.commit()

    logger.info(f"Issue {issue.issue_number} updated by {current_user.employee_email}")

    return {"success": True, "message": "Issue updated successfully"}

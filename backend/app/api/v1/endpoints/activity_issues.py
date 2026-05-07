"""
Activity Issues API
Handles issue reporting from the Activities page.
Creates entries in both issue_log AND cr_update_requests for unified tracking.
"""
import os
import json
import uuid
import logging
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Form, File, UploadFile, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, and_, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.issue import IssueLog
from app.models.request import CentralRepositoryUpdateRequest
from app.models.activity import ActivityCentralRepository
from app.models.employee import Employee

logger = logging.getLogger(__name__)

router = APIRouter()

# Upload directory
UPLOADS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))), "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)


def generate_issue_number() -> str:
    """Generate unique issue number: ISS-YYYY-XXXXX"""
    return f"ISS-{datetime.now().year}-{uuid.uuid4().hex[:5].upper()}"


def generate_request_number() -> str:
    """Generate unique request number: RUR-YYYY-XXXXX"""
    return f"RUR-{datetime.now().year}-{uuid.uuid4().hex[:5].upper()}"


@router.post("/report")
async def report_activity_issue(
    activity_id: int = Form(...),
    request_category: str = Form(...),
    priority: str = Form("Normal"),
    fields_to_update: str = Form(""),
    current_value: str = Form(""),
    expected_value: str = Form(""),
    issue_description: str = Form(...),
    line_number: str = Form(""),
    activity_name: str = Form(""),
    activity_type: str = Form(""),
    activity_details: str = Form(""),
    site: str = Form(""),
    site_code: str = Form(""),
    region: str = Form(""),
    segment: str = Form(""),
    employee_id: str = Form(""),
    first_owner: str = Form(""),
    control_id: str = Form(""),
    crm_id: str = Form(""),
    file: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Report an issue for an activity.
    
    This creates:
    1. An entry in issue_log (visible in Issue Log page)
    2. An entry in cr_update_requests (visible in Update Requests page)
    
    Both entries are linked by request_number for unified tracking.
    """
    try:
        # Generate unique numbers for linking
        issue_number = generate_issue_number()
        request_number = generate_request_number()
        now = datetime.now()
        
        # Handle file upload if present
        file_path = None
        if file and file.filename:
            ext = os.path.splitext(file.filename)[1].lower()
            if ext not in ['.csv', '.xlsx', '.xls', '.png', '.jpg', '.jpeg', '.pdf']:
                raise HTTPException(status_code=400, detail="Invalid file type")
            
            safe_filename = f"{request_number}_{uuid.uuid4().hex[:8]}{ext}"
            file_path = os.path.join(UPLOADS_DIR, safe_filename)
            
            contents = await file.read()
            if len(contents) > 5 * 1024 * 1024:  # 5MB limit
                raise HTTPException(status_code=400, detail="File too large (max 5MB)")
            
            with open(file_path, 'wb') as f:
                f.write(contents)
            
            file_path = safe_filename  # Store relative path
        
        # Parse JSON fields (sent as JSON strings from frontend)
        parsed_fields = []
        parsed_current = {}
        parsed_expected = {}
        
        if fields_to_update:
            try:
                parsed_fields = json.loads(fields_to_update)
            except (json.JSONDecodeError, TypeError):
                # Fallback: comma-separated string (backward compat)
                parsed_fields = [f.strip() for f in fields_to_update.split(",") if f.strip()]
        
        if current_value:
            try:
                parsed_current = json.loads(current_value)
            except (json.JSONDecodeError, TypeError):
                parsed_current = {"_raw": current_value}
        
        if expected_value:
            try:
                parsed_expected = json.loads(expected_value)
            except (json.JSONDecodeError, TypeError):
                parsed_expected = {"_raw": expected_value}
        
        # Build description with per-field details
        full_description = f"Category: {request_category}\n"
        if parsed_fields:
            full_description += f"Fields to Update: {', '.join(parsed_fields)}\n\n"
            for field in parsed_fields:
                label = field.replace('_', ' ').title()
                curr = parsed_current.get(field, '') if isinstance(parsed_current, dict) else ''
                exp = parsed_expected.get(field, '') if isinstance(parsed_expected, dict) else ''
                full_description += f"• {label}: \"{curr}\" → \"{exp}\"\n"
            full_description += "\n"
        full_description += f"Description:\n{issue_description}"
        
        # Create Issue Log entry
        issue = IssueLog(
            issue_number=issue_number,
            issue_title=f"[{request_category}] {activity_name or line_number or activity_id}",
            issue_description=full_description,
            issue_type=request_category,
            severity="High" if priority in ["Urgent", "High"] else "Low",
            priority=priority,
            central_repository_id=activity_id,
            activity_details=activity_name[:500] if activity_name else (activity_details[:500] if activity_details else None),
            site=site,
            segment=segment,
            region=region,
            requestor="system@eaton.com",  # TODO: Get from auth
            reported_by="System User",  # Required field
            reported_by_email="system@eaton.com",  # TODO: Get from auth
            created_by="System User",  # Required field
            status="Open",
            reported_date=now,
        )
        db.add(issue)
        
        # Build requested changes JSON - include all activity primary key/reference fields
        requested_changes = {
            "category": request_category,
            "fields_to_update": parsed_fields,
            "current_value": parsed_current,
            "expected_value": parsed_expected,
            "linked_issue_number": issue_number,
            # Activity primary keys and identifiers for mapping
            "activity_id": activity_id,
            "line_number": line_number,
            "activity_name": activity_name,
            "activity_type": activity_type,
            "site_code": site_code,
            "site_name": site,
            "region": region,
            "segment": segment,
            "employee_id": employee_id,
            "first_owner": first_owner,
            "control_id": control_id,
            "crm_id": crm_id
        }
        
        # Create Central Repository Update Request
        cr_request = CentralRepositoryUpdateRequest(
            request_number=request_number,
            request_type=request_category,
            line_number=line_number if line_number else None,
            activity_id=activity_id,
            requested_changes=requested_changes,
            reason_for_change=full_description,
            requested_by="System User",  # TODO: Get from auth
            requested_by_email="system@eaton.com",  # TODO: Get from auth
            request_date=now,
            status="Pending",
            priority=priority,
            uploaded_file_path=file_path,
        )
        db.add(cr_request)
        
        await db.commit()
        
        logger.info(f"Created activity issue: {issue_number} with request: {request_number}")
        
        return {
            "success": True,
            "message": f"Issue reported successfully",
            "data": {
                "issue_number": issue_number,
                "request_number": request_number,
                "activity_id": activity_id,
                "category": request_category,
                "status": "Pending"
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error reporting activity issue: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def get_activity_issues(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100000),
    status: Optional[str] = None,
    category: Optional[str] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all activity issues with their linked update requests.
    This combines data from issue_log and cr_update_requests.
    """
    try:
        # Build query for CR update requests (primary source for activity-reported issues)
        query = select(CentralRepositoryUpdateRequest).order_by(
            CentralRepositoryUpdateRequest.request_date.desc()
        )
        
        # Apply filters
        conditions = []
        if status:
            conditions.append(CentralRepositoryUpdateRequest.status == status)
        if category:
            conditions.append(CentralRepositoryUpdateRequest.request_type == category)
        if priority:
            conditions.append(CentralRepositoryUpdateRequest.priority == priority)
        if search:
            search_term = f"%{search}%"
            conditions.append(
                or_(
                    CentralRepositoryUpdateRequest.request_number.ilike(search_term),
                    CentralRepositoryUpdateRequest.reason_for_change.ilike(search_term),
                    CentralRepositoryUpdateRequest.line_number.ilike(search_term),
                )
            )
        
        if conditions:
            query = query.where(and_(*conditions))
        
        # Count total
        count_query = select(func.count(CentralRepositoryUpdateRequest.id))
        if conditions:
            count_query = count_query.where(and_(*conditions))
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Apply pagination
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await db.execute(query)
        requests = result.scalars().all()
        
        # Collect all linked issue numbers to batch-fetch resolution owner info
        all_issue_numbers = []
        for req in requests:
            rc = req.requested_changes if req.requested_changes and isinstance(req.requested_changes, dict) else {}
            linked_iss = rc.get("linked_issue_number")
            if linked_iss:
                all_issue_numbers.append(linked_iss)

        # Batch fetch linked issues to get resolution_owner info
        issue_map = {}
        if all_issue_numbers:
            issue_result = await db.execute(
                select(IssueLog).where(IssueLog.issue_number.in_(all_issue_numbers))
            )
            for iss in issue_result.scalars().all():
                issue_map[iss.issue_number] = iss

        # Format response
        items = []
        for req in requests:
            # Extract data from requested_changes
            rc = req.requested_changes if req.requested_changes and isinstance(req.requested_changes, dict) else {}
            linked_issue_number = rc.get("linked_issue_number")
            linked_issue = issue_map.get(linked_issue_number) if linked_issue_number else None

            items.append({
                "id": req.id,
                "request_number": req.request_number,
                "linked_issue_number": linked_issue_number,
                "request_type": req.request_type,
                "activity_id": req.activity_id,
                "line_number": req.line_number,
                "reason_for_change": req.reason_for_change,
                "requested_by": req.requested_by,
                "requested_by_email": req.requested_by_email,
                "request_date": req.request_date.isoformat() if req.request_date else None,
                "status": req.status,
                "priority": req.priority,
                "approver_email": req.approver_email,
                "approved_by": req.approved_by,
                "approved_at": req.approved_at.isoformat() if req.approved_at else None,
                "approval_comments": req.approval_comments,
                "implemented_by": req.implemented_by,
                "implemented_at": req.implemented_at.isoformat() if req.implemented_at else None,
                "uploaded_file_path": req.uploaded_file_path,
                "fields_to_update": rc.get("fields_to_update", []),
                "current_value": rc.get("current_value"),
                "expected_value": rc.get("expected_value"),
                # Resolution owner from linked issue
                "resolution_owner": linked_issue.resolution_owner if linked_issue else None,
                "resolution_owner_id": linked_issue.resolution_owner_id if linked_issue else None,
                # Activity reference/primary key fields for mapping
                "activity_name": rc.get("activity_name"),
                "activity_type": rc.get("activity_type"),
                "site_code": rc.get("site_code"),
                "site_name": rc.get("site_name"),
                "region": rc.get("region"),
                "segment": rc.get("segment"),
                "employee_id": rc.get("employee_id"),
                "first_owner": rc.get("first_owner"),
                "control_id": rc.get("control_id"),
                "crm_id": rc.get("crm_id"),
            })
        
        return {
            "success": True,
            "data": {
                "items": items,
                "total": total,
                "page": page,
                "page_size": page_size,
                "total_pages": (total + page_size - 1) // page_size
            }
        }
        
    except Exception as e:
        logger.error(f"Error fetching activity issues: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{request_id}")
async def get_activity_issue(
    request_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a single activity issue by ID."""
    try:
        result = await db.execute(
            select(CentralRepositoryUpdateRequest).where(
                CentralRepositoryUpdateRequest.id == request_id
            )
        )
        req = result.scalar_one_or_none()
        
        if not req:
            raise HTTPException(status_code=404, detail="Request not found")
        
        # Get linked issue if exists
        linked_issue = None
        linked_issue_number = None
        if req.requested_changes and isinstance(req.requested_changes, dict):
            linked_issue_number = req.requested_changes.get("linked_issue_number")
            if linked_issue_number:
                issue_result = await db.execute(
                    select(IssueLog).where(IssueLog.issue_number == linked_issue_number)
                )
                linked_issue = issue_result.scalar_one_or_none()
        
        # Get activity details
        activity = None
        if req.activity_id:
            activity_result = await db.execute(
                select(ActivityCentralRepository).where(
                    ActivityCentralRepository.id == req.activity_id
                )
            )
            activity = activity_result.scalar_one_or_none()
        
        return {
            "success": True,
            "data": {
                "request": {
                    "id": req.id,
                    "request_number": req.request_number,
                    "request_type": req.request_type,
                    "activity_id": req.activity_id,
                    "line_number": req.line_number,
                    "reason_for_change": req.reason_for_change,
                    "requested_by": req.requested_by,
                    "requested_by_email": req.requested_by_email,
                    "request_date": req.request_date.isoformat() if req.request_date else None,
                    "status": req.status,
                    "priority": req.priority,
                    "approver_email": req.approver_email,
                    "approved_by": req.approved_by,
                    "approved_at": req.approved_at.isoformat() if req.approved_at else None,
                    "approval_comments": req.approval_comments,
                    "implemented_by": req.implemented_by,
                    "implemented_at": req.implemented_at.isoformat() if req.implemented_at else None,
                    "uploaded_file_path": req.uploaded_file_path,
                    "requested_changes": req.requested_changes,
                },
                "linked_issue": {
                    "issue_number": linked_issue.issue_number,
                    "status": linked_issue.status,
                    "resolution_owner": linked_issue.resolution_owner,
                    "resolution_owner_id": linked_issue.resolution_owner_id,
                    "resolution_owner_comments": linked_issue.resolution_owner_comments,
                } if linked_issue else None,
                "activity": {
                    "id": activity.id,
                    "line_number": activity.line_number,
                    "activity_description": activity.activity_description,
                    "site_name": activity.site_name,
                    "region": activity.region,
                    "first_owner": activity.first_owner,
                    "status": activity.status,
                } if activity else None
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching activity issue: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{request_id}/action")
async def process_activity_issue(
    request_id: int,
    action: str = Form(...),  # "approve", "reject", "implement", "assign_resolution_owner"
    resolution_owner_id: Optional[int] = Form(None),
    resolution_owner_name: Optional[str] = Form(None),
    comments: str = Form(""),
    db: AsyncSession = Depends(get_db)
):
    """
    Process an activity issue/update request.
    
    Actions:
    - approve: Mark as approved (waiting implementation)
    - reject: Reject the request
    - implement: Mark as implemented (changes applied)
    - assign_resolution_owner: Assign someone to resolve
    - close: Close the request
    """
    try:
        # Get the request
        result = await db.execute(
            select(CentralRepositoryUpdateRequest).where(
                CentralRepositoryUpdateRequest.id == request_id
            )
        )
        req = result.scalar_one_or_none()
        
        if not req:
            raise HTTPException(status_code=404, detail="Request not found")
        
        now = datetime.now()
        admin_user = "Admin"  # TODO: Get from auth
        
        # Get linked issue
        linked_issue = None
        linked_issue_number = None
        if req.requested_changes and isinstance(req.requested_changes, dict):
            linked_issue_number = req.requested_changes.get("linked_issue_number")
            if linked_issue_number:
                issue_result = await db.execute(
                    select(IssueLog).where(IssueLog.issue_number == linked_issue_number)
                )
                linked_issue = issue_result.scalar_one_or_none()
        
        if action == "approve":
            req.status = "Approved"
            req.approved_by = admin_user
            req.approved_at = now
            req.approval_comments = comments
            if linked_issue:
                linked_issue.status = "In Progress"
                linked_issue.pm_tm_comments = f"[Approved] {comments}" if comments else "[Approved]"
                
        elif action == "reject":
            req.status = "Rejected"
            req.approved_by = admin_user
            req.approved_at = now
            req.approval_comments = comments
            if linked_issue:
                linked_issue.status = "Completed"
                linked_issue.pm_tm_comments = f"[Rejected] {comments}" if comments else "[Rejected]"
                linked_issue.actual_resolution_date = now
                
        elif action == "implement":
            req.status = "Implemented"
            req.implemented_by = admin_user
            req.implemented_at = now
            req.implementation_notes = comments
            if linked_issue:
                linked_issue.status = "Completed"
                linked_issue.resolution_owner_comments = f"[Implemented] {comments}" if comments else "[Implemented]"
                linked_issue.actual_resolution_date = now
                
        elif action == "assign_resolution_owner":
            if not resolution_owner_id:
                raise HTTPException(status_code=400, detail="Resolution owner ID required")
            req.approver_email = f"assigned_to_{resolution_owner_id}"  # Track assignment
            if linked_issue:
                linked_issue.resolution_owner_id = resolution_owner_id
                linked_issue.resolution_owner = resolution_owner_name
                linked_issue.status = "In Progress"
                
        elif action == "close":
            req.status = "Cancelled"
            if linked_issue:
                linked_issue.status = "Completed"
                linked_issue.resolution_owner_comments = comments
                linked_issue.actual_resolution_date = now
                
        else:
            raise HTTPException(status_code=400, detail=f"Invalid action: {action}")
        
        await db.commit()
        
        logger.info(f"Processed activity issue {req.request_number}: {action}")
        
        return {
            "success": True,
            "message": f"Request {action}d successfully",
            "data": {
                "request_number": req.request_number,
                "new_status": req.status,
                "action": action
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error processing activity issue: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/summary")
async def get_activity_issues_summary(
    db: AsyncSession = Depends(get_db)
):
    """Get summary statistics for activity issues."""
    try:
        # Count by status
        status_counts = {}
        for status in ["Pending", "Approved", "Rejected", "Implemented", "Cancelled"]:
            result = await db.execute(
                select(func.count(CentralRepositoryUpdateRequest.id)).where(
                    CentralRepositoryUpdateRequest.status == status
                )
            )
            status_counts[status.lower()] = result.scalar() or 0
        
        # Count by priority
        priority_counts = {}
        for priority in ["Urgent", "High", "Normal", "Low"]:
            result = await db.execute(
                select(func.count(CentralRepositoryUpdateRequest.id)).where(
                    CentralRepositoryUpdateRequest.priority == priority
                )
            )
            priority_counts[priority.lower()] = result.scalar() or 0
        
        # Total count
        total_result = await db.execute(
            select(func.count(CentralRepositoryUpdateRequest.id))
        )
        total = total_result.scalar() or 0
        
        return {
            "success": True,
            "data": {
                "total": total,
                "by_status": status_counts,
                "by_priority": priority_counts,
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting activity issues summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

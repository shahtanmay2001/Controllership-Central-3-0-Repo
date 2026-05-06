"""
Work Transitions API Endpoint (v1)
Full CRUD, summary stats, phase updates, SOP workflow, WT-specific issues
"""
import logging
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.work_transition import WorkTransition
from app.models.issue_note import IssueLogWT

router = APIRouter()
logger = logging.getLogger(__name__)

PHASE_STATUSES = ["Not Started", "In Progress", "On Hold", "Completed", "Blocked"]


# ──────────────────────────────────────────────────
# SERVER-SIDE DATATABLES
# ──────────────────────────────────────────────────
@router.get("/dt")
async def work_transitions_datatable(
    draw: int = Query(1),
    start: int = Query(0),
    length: int = Query(50),
    search: Optional[str] = Query(None, alias="search[value]"),
    region: Optional[str] = Query(None),
    cross_training: Optional[str] = Query(None),
    guided: Optional[str] = Query(None),
    unguided: Optional[str] = Query(None),
    sop_status: Optional[str] = Query(None),
    order_col: int = Query(0, alias="order[0][column]"),
    order_dir: str = Query("desc", alias="order[0][dir]"),
    db: AsyncSession = Depends(get_db),
):
    """Server-side DataTables endpoint for work transitions"""
    base = select(WorkTransition).where(WorkTransition.is_active == True)

    if region:
        base = base.where(WorkTransition.region == region)
    if cross_training:
        base = base.where(WorkTransition.cross_training_status == cross_training)
    if guided:
        base = base.where(WorkTransition.guided_status == guided)
    if unguided:
        base = base.where(WorkTransition.unguided_status == unguided)
    if sop_status:
        base = base.where(WorkTransition.sop_status == sop_status)

    total_q = select(func.count()).select_from(
        select(WorkTransition).where(WorkTransition.is_active == True).subquery()
    )
    total = (await db.execute(total_q)).scalar() or 0

    if search:
        s = f"%{search}%"
        base = base.where(or_(
            WorkTransition.line_number.ilike(s),
            WorkTransition.activity_description.ilike(s),
            WorkTransition.from_owner.ilike(s),
            WorkTransition.to_owner.ilike(s),
            WorkTransition.site_name.ilike(s),
            WorkTransition.process.ilike(s),
            WorkTransition.subprocess.ilike(s),
            WorkTransition.current_team_owner.ilike(s),
        ))

    filtered_q = select(func.count()).select_from(base.subquery())
    filtered = (await db.execute(filtered_q)).scalar() or 0

    col_map = {
        0: WorkTransition.id, 1: WorkTransition.line_number,
        2: WorkTransition.activity_description, 3: WorkTransition.site_name,
        4: WorkTransition.region, 5: WorkTransition.from_owner,
        6: WorkTransition.cross_training_status, 7: WorkTransition.sop_status,
    }
    order_column = col_map.get(order_col, WorkTransition.id)
    base = base.order_by(order_column.desc() if order_dir == "desc" else order_column.asc())
    base = base.offset(start).limit(length)

    result = await db.execute(base)
    rows = result.scalars().all()

    data = []
    for t in rows:
        data.append({
            "id": t.id, "activity_id": t.activity_id,
            "line_number": t.line_number or "",
            "activity_description": t.activity_description or "",
            "site_name": t.site_name or "", "region": t.region or "",
            "segment": t.segment or "",
            "from_owner": t.from_owner or "", "to_owner": t.to_owner or "",
            "current_team_owner": t.current_team_owner or "",
            "future_team_owner": t.future_team_owner or "",
            "process": t.process or "", "subprocess": t.subprocess or "",
            "cross_training_status": t.cross_training_status or "Not Started",
            "guided_status": t.guided_status or "Not Started",
            "unguided_status": t.unguided_status or "Not Started",
            "sop_status": t.sop_status or "Not Started",
            "sop_link": t.sop_link or "",
            "sprint": t.sprint or "", "project_name": t.project_name or "",
            "completion_percentage": t.completion_percentage or 0,
            "is_on_schedule": t.is_on_schedule if t.is_on_schedule is not None else True,
        })

    return {"draw": draw, "recordsTotal": total, "recordsFiltered": filtered, "data": data}


# ──────────────────────────────────────────────────
# SUMMARY
# ──────────────────────────────────────────────────
@router.get("/summary")
async def get_transition_summary(db: AsyncSession = Depends(get_db)):
    """Work transition KPI summary"""
    active = WorkTransition.is_active == True
    total = (await db.execute(select(func.count(WorkTransition.id)).where(active))).scalar() or 0
    ct_active = (await db.execute(select(func.count(WorkTransition.id)).where(active, WorkTransition.cross_training_status == "In Progress"))).scalar() or 0
    gd_active = (await db.execute(select(func.count(WorkTransition.id)).where(active, WorkTransition.guided_status == "In Progress"))).scalar() or 0
    ug_active = (await db.execute(select(func.count(WorkTransition.id)).where(active, WorkTransition.unguided_status == "In Progress"))).scalar() or 0
    completed = (await db.execute(select(func.count(WorkTransition.id)).where(active, WorkTransition.cross_training_status == "Completed", WorkTransition.guided_status == "Completed", WorkTransition.unguided_status == "Completed"))).scalar() or 0
    sop_pending = (await db.execute(select(func.count(WorkTransition.id)).where(active, WorkTransition.sop_status.in_(["Submitted", "In Progress"])))).scalar() or 0

    regions_q = await db.execute(select(WorkTransition.region).where(active, WorkTransition.region.isnot(None)).distinct().order_by(WorkTransition.region))
    regions = [r[0] for r in regions_q.fetchall() if r[0]]

    return {"success": True, "data": {
        "total": total, "cross_training_active": ct_active,
        "guided_active": gd_active, "unguided_active": ug_active,
        "completed": completed, "sop_pending": sop_pending, "regions": regions,
    }}


# ──────────────────────────────────────────────────
# GET DETAIL
# ──────────────────────────────────────────────────
@router.get("/{transition_id}")
async def get_work_transition(transition_id: int, db: AsyncSession = Depends(get_db)):
    """Get full work transition details + issues"""
    result = await db.execute(select(WorkTransition).where(WorkTransition.id == transition_id))
    t = result.scalar_one_or_none()
    if not t:
        raise HTTPException(404, "Work transition not found")

    issues_result = await db.execute(
        select(IssueLogWT).where(IssueLogWT.work_transition_id == transition_id).order_by(IssueLogWT.id.desc())
    )
    issues = issues_result.scalars().all()
    issues_data = [{"id": i.id, "issue_type": i.issue_type, "issue_description": i.issue_description,
                    "severity": i.severity, "issue_status": i.issue_status, "requestor_name": i.requestor_name,
                    "resolution_notes": i.resolution_notes,
                    "created_at": i.created_at.isoformat() if i.created_at else None} for i in issues]

    return {"success": True, "data": {**t.to_dict(), "issues": issues_data}}


# ──────────────────────────────────────────────────
# UPDATE (phases, ownership, SOP, etc.)
# ──────────────────────────────────────────────────
@router.put("/{transition_id}")
async def update_work_transition(transition_id: int, payload: dict = Body(...), db: AsyncSession = Depends(get_db)):
    """Update work transition fields"""
    result = await db.execute(select(WorkTransition).where(WorkTransition.id == transition_id))
    t = result.scalar_one_or_none()
    if not t:
        raise HTTPException(404, "Work transition not found")

    updatable = {
        "cross_training_status", "guided_status", "unguided_status",
        "sop_status", "sop_link", "to_owner", "to_owner_email",
        "future_team_owner", "future_sop_approver_name", "future_sop_approver_email",
        "project_id", "project_name", "sprint", "process", "subprocess",
        "phase_comments", "blockers", "next_steps", "is_escalated",
    }

    changed = []
    for field, value in payload.items():
        if field in updatable and hasattr(t, field):
            old_val = getattr(t, field)
            setattr(t, field, value)
            if old_val != value:
                changed.append(field)

    # Auto-compute completion
    phase_map = {"Not Started": 0, "In Progress": 50, "Completed": 100, "On Hold": 25, "Blocked": 25}
    ct = phase_map.get(t.cross_training_status, 0)
    gd = phase_map.get(t.guided_status, 0)
    ug = phase_map.get(t.unguided_status, 0)
    t.completion_percentage = round((ct + gd + ug) / 3)

    if t.unguided_status == "In Progress":
        t.phase = "Unguided Phase"
        t.phase_status = "In Progress"
    elif t.guided_status == "In Progress":
        t.phase = "Guided Phase"
        t.phase_status = "In Progress"
    elif t.cross_training_status == "In Progress":
        t.phase = "Cross Training"
        t.phase_status = "In Progress"
    elif ct == 100 and gd == 100 and ug == 100:
        t.phase = "Completed"
        t.phase_status = "Completed"
    else:
        t.phase_status = "Not Started"

    t.updated_by = payload.get("updated_by", "user")
    t.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(t)

    return {"success": True, "message": f"Updated {len(changed)} field(s)", "data": t.to_dict()}


# ──────────────────────────────────────────────────
# SOP APPROVE / REJECT
# ──────────────────────────────────────────────────
@router.post("/{transition_id}/sop-action")
async def sop_action(transition_id: int, payload: dict = Body(...), db: AsyncSession = Depends(get_db)):
    """SOP approval workflow: { action: "approve"|"reject", comments: "..." }"""
    result = await db.execute(select(WorkTransition).where(WorkTransition.id == transition_id))
    t = result.scalar_one_or_none()
    if not t:
        raise HTTPException(404, "Work transition not found")

    action = payload.get("action", "").lower()
    comments = payload.get("comments", "")
    if action == "approve":
        t.sop_status = "Approved"
        t.approved_by = payload.get("approved_by", "approver")
        t.approved_at = datetime.utcnow()
        t.approval_comments = comments
        msg = "SOP approved"
    elif action == "reject":
        t.sop_status = "Rejected"
        t.approval_comments = comments
        msg = "SOP rejected"
    else:
        raise HTTPException(400, "action must be 'approve' or 'reject'")

    t.updated_at = datetime.utcnow()
    await db.commit()
    return {"success": True, "message": msg}


# ──────────────────────────────────────────────────
# WT-SPECIFIC ISSUES
# ──────────────────────────────────────────────────
@router.get("/{transition_id}/issues")
async def list_transition_issues(transition_id: int, db: AsyncSession = Depends(get_db)):
    """List issues linked to a work transition"""
    result = await db.execute(
        select(IssueLogWT).where(IssueLogWT.work_transition_id == transition_id).order_by(IssueLogWT.id.desc())
    )
    issues = result.scalars().all()
    return {"success": True, "data": [{"id": i.id, "issue_type": i.issue_type,
        "issue_description": i.issue_description, "severity": i.severity,
        "issue_status": i.issue_status, "requestor_name": i.requestor_name,
        "resolution_owner_email": i.resolution_owner_email, "resolution_notes": i.resolution_notes,
        "created_at": i.created_at.isoformat() if i.created_at else None} for i in issues]}


@router.post("/{transition_id}/issues")
async def create_transition_issue(transition_id: int, payload: dict = Body(...), db: AsyncSession = Depends(get_db)):
    """Create an issue linked to a work transition"""
    result = await db.execute(select(WorkTransition).where(WorkTransition.id == transition_id))
    t = result.scalar_one_or_none()
    if not t:
        raise HTTPException(404, "Work transition not found")

    issue = IssueLogWT(
        work_transition_id=transition_id, activity_id=t.activity_id,
        issue_type=payload.get("issue_type", "General"),
        issue_description=payload.get("issue_description", ""),
        severity=payload.get("severity", "Medium"), issue_status="Submitted",
        requestor_email=payload.get("requestor_email", "user@eaton.com"),
        requestor_name=payload.get("requestor_name", "User"),
        resolution_owner_id=payload.get("resolution_owner_id", 1),
        resolution_owner_email=payload.get("resolution_owner_email", "admin@eaton.com"),
    )
    db.add(issue)
    await db.commit()
    await db.refresh(issue)
    return {"success": True, "message": "Issue created", "data": {"id": issue.id}}

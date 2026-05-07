"""
Controllership Central - Main FastAPI Application
Entry point for the web application
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import time

from app.core.config import settings
from app.core.database import init_db, close_db

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle manager for startup and shutdown events
    """
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Environment: {settings.APP_ENV}")
    
    try:
        await init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    await close_db()
    logger.info("Application shutdown complete")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Modern web application for Eaton's Global Financial Shared Services",
    docs_url="/api/docs" if settings.DEBUG else None,
    redoc_url="/api/redoc" if settings.DEBUG else None,
    lifespan=lifespan,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# GZip Compression
app.add_middleware(GZipMiddleware, minimum_size=1000)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add X-Process-Time header to responses"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    
    # Log slow requests
    if process_time > (settings.SLOW_QUERY_THRESHOLD_MS / 1000):
        logger.warning(f"Slow request: {request.method} {request.url.path} took {process_time:.2f}s")
    
    return response


# Exception handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "success": False,
            "error": {
                "code": "NOT_FOUND",
                "message": "Resource not found"
            }
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    logger.error(f"Internal server error: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "Internal server error" if not settings.DEBUG else str(exc)
            }
        }
    )


# API Routes - Define BEFORE static mounts
from app.api.v1.endpoints import auth, activities, issues, work_transitions, admin, activity_issues

# ---- IMPORTS FOR INLINE ENDPOINTS ----
from sqlalchemy import select, func, or_
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.activity import ActivityCentralRepository
from app.models.issue import IssueLog
from app.models.work_transition import WorkTransition
from app.models.employee import Employee as EmployeeModel
from app.models.site import Site
from app.models.support import Project, Control, Team, Role, GeneralRequest, MonthEndChecklistStatus
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, Query
from typing import Optional


# ---- SERVER-SIDE DATATABLES ENDPOINT FOR ACTIVITIES ----
# MUST be registered BEFORE the activities router so /activities/dt
# is matched before /{activity_id} (which expects an int).
@app.get("/api/v1/activities/dt", tags=["Activities"])
async def activities_datatable(
    draw: int = Query(1),
    start: int = Query(0, ge=0),
    length: int = Query(50, ge=1, le=100000),
    search_value: Optional[str] = Query(None, alias="search[value]"),
    order_column: int = Query(0, alias="order[0][column]"),
    order_dir: str = Query("desc", alias="order[0][dir]"),
    # Custom filters
    site_code: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    is_critical: Optional[str] = Query(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    DataTables server-side processing endpoint for activities.
    Returns data in the format DataTables expects for server-side mode.
    Handles 69k+ rows efficiently with pagination, search, and ordering.
    """
    orderable_cols = {
        0: ActivityCentralRepository.id,
        1: ActivityCentralRepository.line_number,
        2: ActivityCentralRepository.activity_type,
        3: ActivityCentralRepository.sub_activity,
        4: ActivityCentralRepository.site_name,
        5: ActivityCentralRepository.region,
        6: ActivityCentralRepository.first_owner,
        7: ActivityCentralRepository.status,
        8: ActivityCentralRepository.is_critical,
    }

    base = select(ActivityCentralRepository).where(
        ActivityCentralRepository.is_deleted == False
    )
    if site_code:
        base = base.where(ActivityCentralRepository.site_code == site_code)
    if region:
        base = base.where(ActivityCentralRepository.region == region)
    if is_critical is not None and is_critical != "":
        if is_critical.lower() in ("true", "1"):
            base = base.where(ActivityCentralRepository.is_critical == True)
        elif is_critical.lower() in ("false", "0"):
            base = base.where(ActivityCentralRepository.is_critical == False)

    total_count = (await db.execute(
        select(func.count()).select_from(base.subquery())
    )).scalar() or 0

    filtered_query = base
    if search_value and search_value.strip():
        sv = f"%{search_value.strip()}%"
        filtered_query = base.where(or_(
            ActivityCentralRepository.line_number.ilike(sv),
            ActivityCentralRepository.activity_type.ilike(sv),
            ActivityCentralRepository.sub_activity.ilike(sv),
            ActivityCentralRepository.site_name.ilike(sv),
            ActivityCentralRepository.site_code.ilike(sv),
            ActivityCentralRepository.region.ilike(sv),
            ActivityCentralRepository.first_owner.ilike(sv),
            ActivityCentralRepository.status.ilike(sv),
            ActivityCentralRepository.activity_description.ilike(sv),
            ActivityCentralRepository.segment.ilike(sv),
        ))

    filtered_count = (await db.execute(
        select(func.count()).select_from(filtered_query.subquery())
    )).scalar() or 0

    order_col = orderable_cols.get(order_column, ActivityCentralRepository.id)
    if order_dir == "asc":
        filtered_query = filtered_query.order_by(order_col.asc())
    else:
        filtered_query = filtered_query.order_by(order_col.desc())

    filtered_query = filtered_query.offset(start).limit(length)
    result = await db.execute(filtered_query)
    activities = result.scalars().all()

    data = []
    for a in activities:
        data.append({
            "id": a.id,
            "line_number": a.line_number or "",
            "activity_type": a.activity_type or "",
            "sub_activity": a.sub_activity or "",
            "site_name": a.site_name or "",
            "site_code": a.site_code or "",
            "region": a.region or "",
            "segment": a.segment or "",
            "first_owner": a.first_owner or "",
            "first_owner_email": a.first_owner_email or "",
            "status": a.status or "",
            "current_phase": a.current_phase or "",
            "is_critical": a.is_critical if a.is_critical is not None else False,
            "is_month_end": a.is_month_end if a.is_month_end is not None else False,
            "frequency": a.frequency or "",
            "due_date": str(a.due_date) if a.due_date else "",
        })

    return {
        "draw": draw,
        "recordsTotal": total_count,
        "recordsFiltered": filtered_count,
        "data": data,
    }


# ---- SERVER-SIDE DATATABLES ENDPOINT FOR MEC ----
@app.get("/api/v1/mec/dt", tags=["MEC"])
async def mec_datatable(
    draw: int = Query(1),
    start: int = Query(0, ge=0),
    length: int = Query(50, ge=1, le=100000),
    search_value: Optional[str] = Query(None, alias="search[value]"),
    order_column: int = Query(0, alias="order[0][column]"),
    order_dir: str = Query("asc", alias="order[0][dir]"),
    # Custom filters
    region: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    DataTables server-side processing for MEC activities.
    Queries activities_central_repository WHERE is_month_end=True.
    Any change to an activity in the Central Repository is automatically
    reflected here since MEC is a live filtered view, not a separate table.
    """
    orderable_cols = {
        0: ActivityCentralRepository.line_number,
        1: ActivityCentralRepository.activity_type,
        2: ActivityCentralRepository.sub_activity,
        3: ActivityCentralRepository.site_name,
        4: ActivityCentralRepository.region,
        5: ActivityCentralRepository.first_owner,
        6: ActivityCentralRepository.status,
        7: ActivityCentralRepository.is_critical,
    }

    # Base query: only MEC-flagged, non-deleted activities
    base = select(ActivityCentralRepository).where(
        ActivityCentralRepository.is_deleted == False,
        ActivityCentralRepository.is_month_end == True,
    )
    if region:
        base = base.where(ActivityCentralRepository.region == region)
    if status:
        base = base.where(ActivityCentralRepository.status == status)

    # Total records (before search)
    total_count = (await db.execute(
        select(func.count()).select_from(base.subquery())
    )).scalar() or 0

    # Search filter
    filtered_query = base
    if search_value and search_value.strip():
        sv = f"%{search_value.strip()}%"
        filtered_query = base.where(or_(
            ActivityCentralRepository.line_number.ilike(sv),
            ActivityCentralRepository.activity_type.ilike(sv),
            ActivityCentralRepository.sub_activity.ilike(sv),
            ActivityCentralRepository.site_name.ilike(sv),
            ActivityCentralRepository.site_code.ilike(sv),
            ActivityCentralRepository.region.ilike(sv),
            ActivityCentralRepository.first_owner.ilike(sv),
            ActivityCentralRepository.segment.ilike(sv),
        ))

    filtered_count = (await db.execute(
        select(func.count()).select_from(filtered_query.subquery())
    )).scalar() or 0

    # Ordering
    order_col = orderable_cols.get(order_column, ActivityCentralRepository.line_number)
    if order_dir == "desc":
        filtered_query = filtered_query.order_by(order_col.desc())
    else:
        filtered_query = filtered_query.order_by(order_col.asc())

    # Pagination
    filtered_query = filtered_query.offset(start).limit(length)
    result = await db.execute(filtered_query)
    activities = result.scalars().all()

    data = []
    for a in activities:
        data.append({
            "id": a.id,
            "line_number": a.line_number or "",
            "activity_type": a.activity_type or "",
            "sub_activity": a.sub_activity or "",
            "site_name": a.site_name or "",
            "site_code": a.site_code or "",
            "region": a.region or "",
            "segment": a.segment or "",
            "first_owner": a.first_owner or "",
            "first_owner_email": a.first_owner_email or "",
            "status": a.status or "",
            "current_phase": a.current_phase or "",
            "frequency": a.frequency or "",
            "due_date": str(a.due_date) if a.due_date else "",
            "is_critical": a.is_critical if a.is_critical is not None else False,
            "is_month_end": True,
            # Extended fields for detail view
            "sequential_number": a.sequential_number or "",
            "fin_statement_category": a.fin_statement_category or "",
            "in_optimization_scope": a.in_optimization_scope or "",
            "responsible_name": a.responsible_name or "",
            "crm_name": a.crm_name or "",
            "normalized_activity_name": a.normalized_activity_name or "",
            "activity_description": a.activity_description or "",
            "workday_kpi": a.workday_kpi or "",
            "month": a.month or "",
            "current_team_owner": a.current_team_owner or "",
            "in_transition_scope": a.in_transition_scope or "",
        })

    return {
        "draw": draw,
        "recordsTotal": total_count,
        "recordsFiltered": filtered_count,
        "data": data,
    }


app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(activities.router, prefix="/api/v1/activities", tags=["Activities"])
app.include_router(work_transitions.router, prefix="/api/v1/work-transitions", tags=["Work Transitions"])
app.include_router(issues.router, prefix="/api/v1/issues", tags=["Issues"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin Operations"])
app.include_router(activity_issues.router, prefix="/api/v1/activity-issues", tags=["Activity Issues"])


# ---- DASHBOARD & LOOKUP ENDPOINTS ----

@app.get("/api/v1/dashboard/stats", tags=["Dashboard"])
async def dashboard_stats(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Dashboard KPI statistics"""
    total_activities = (await db.execute(
        select(func.count(ActivityCentralRepository.id)).where(
            ActivityCentralRepository.is_deleted == False
        )
    )).scalar() or 0

    active_activities = (await db.execute(
        select(func.count(ActivityCentralRepository.id)).where(
            ActivityCentralRepository.is_deleted == False,
            ActivityCentralRepository.status == "Active"
        )
    )).scalar() or 0

    total_issues = (await db.execute(
        select(func.count(IssueLog.id))
    )).scalar() or 0

    open_issues = (await db.execute(
        select(func.count(IssueLog.id)).where(IssueLog.status == "Open")
    )).scalar() or 0

    total_transitions = (await db.execute(
        select(func.count(WorkTransition.id)).where(WorkTransition.is_active == True)
    )).scalar() or 0

    total_employees = (await db.execute(
        select(func.count(EmployeeModel.id)).where(EmployeeModel.is_active == True)
    )).scalar() or 0

    total_sites = (await db.execute(
        select(func.count(Site.id)).where(Site.is_active == True)
    )).scalar() or 0

    # Activities by region
    region_result = await db.execute(
        select(
            ActivityCentralRepository.region,
            func.count(ActivityCentralRepository.id)
        ).where(
            ActivityCentralRepository.is_deleted == False,
            ActivityCentralRepository.region.isnot(None)
        ).group_by(ActivityCentralRepository.region)
    )
    by_region = {r[0]: r[1] for r in region_result.all() if r[0]}

    # Activities by status
    status_result = await db.execute(
        select(
            ActivityCentralRepository.status,
            func.count(ActivityCentralRepository.id)
        ).where(
            ActivityCentralRepository.is_deleted == False,
        ).group_by(ActivityCentralRepository.status)
    )
    by_status = {r[0] or "Unknown": r[1] for r in status_result.all()}

    # Issues by severity
    sev_result = await db.execute(
        select(
            IssueLog.severity,
            func.count(IssueLog.id)
        ).group_by(IssueLog.severity)
    )
    issues_by_severity = {r[0] or "Unknown": r[1] for r in sev_result.all()}

    # Issues by status
    issue_status_result = await db.execute(
        select(
            IssueLog.status,
            func.count(IssueLog.id)
        ).group_by(IssueLog.status)
    )
    issues_by_status = {r[0] or "Unknown": r[1] for r in issue_status_result.all()}

    # Recent activities (last 10)
    recent = await db.execute(
        select(ActivityCentralRepository).where(
            ActivityCentralRepository.is_deleted == False
        ).order_by(ActivityCentralRepository.id.desc()).limit(10)
    )
    recent_items = [{
        "id": a.id,
        "line_number": a.line_number,
        "activity_type": a.activity_type,
        "site_name": a.site_name,
        "region": a.region,
        "status": a.status,
        "first_owner": a.first_owner,
    } for a in recent.scalars().all()]

    return {
        "success": True,
        "data": {
            "kpi": {
                "total_activities": total_activities,
                "active_activities": active_activities,
                "total_issues": total_issues,
                "open_issues": open_issues,
                "total_transitions": total_transitions,
                "total_employees": total_employees,
                "total_sites": total_sites,
            },
            "charts": {
                "activities_by_region": by_region,
                "activities_by_status": by_status,
                "issues_by_severity": issues_by_severity,
                "issues_by_status": issues_by_status,
            },
            "recent_activities": recent_items,
        }
    }


@app.get("/api/v1/employees", tags=["Lookup"])
async def list_employees(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=10000),
    search: Optional[str] = Query(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List employees"""
    from sqlalchemy import or_
    query = select(EmployeeModel).where(EmployeeModel.is_active == True)
    if search:
        query = query.where(or_(
            EmployeeModel.employee_name.ilike(f"%{search}%"),
            EmployeeModel.employee_email.ilike(f"%{search}%"),
            EmployeeModel.employee_number.ilike(f"%{search}%"),
        ))
    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar()
    offset = (page - 1) * page_size
    result = await db.execute(query.offset(offset).limit(page_size).order_by(EmployeeModel.id))
    employees = result.scalars().all()
    items = [{
        "id": e.id, "employee_number": e.employee_number,
        "employee_name": e.employee_name, "employee_email": e.employee_email,
        "user_type": e.user_type, "location": e.location, "is_active": e.is_active,
    } for e in employees]
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    return {"success": True, "data": {"items": items, "total": total, "page": page,
            "page_size": page_size, "total_pages": total_pages}}


@app.get("/api/v1/sites", tags=["Lookup"])
async def list_sites(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=10000),
    search: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List sites"""
    from sqlalchemy import or_
    query = select(Site).where(Site.is_active == True)
    if search:
        query = query.where(or_(
            Site.site_code.ilike(f"%{search}%"),
            Site.site_name.ilike(f"%{search}%"),
        ))
    if region:
        query = query.where(Site.region == region)
    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar()
    offset = (page - 1) * page_size
    result = await db.execute(query.offset(offset).limit(page_size).order_by(Site.id))
    sites = result.scalars().all()
    items = [{
        "id": s.id, "site_code": s.site_code, "site_name": s.site_name,
        "region": s.region, "segment": s.segment, "location": s.location,
        "site_controller_email": s.site_controller_email, "is_active": s.is_active,
    } for s in sites]
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    return {"success": True, "data": {"items": items, "total": total, "page": page,
            "page_size": page_size, "total_pages": total_pages}}


@app.get("/api/v1/projects", tags=["Lookup"])
async def list_projects(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all projects"""
    result = await db.execute(select(Project).where(Project.is_active == True))
    projects = result.scalars().all()
    items = [{
        "id": p.id, "project_code": p.project_code, "project_name": p.project_name,
        "status": p.status,
        "start_date": (p.start_date or '')[:10] if p.start_date else None,
        "target_end_date": (p.target_end_date or '')[:10] if p.target_end_date else None,
    } for p in projects]
    return {"success": True, "data": items}


@app.get("/api/v1/controls", tags=["Lookup"])
async def list_controls(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all controls"""
    result = await db.execute(select(Control).where(Control.is_active == True))
    controls = result.scalars().all()
    items = [{
        "id": c.id, "control_number": c.control_number, "control_name": c.control_name,
        "control_type": c.control_type, "frequency": c.frequency,
    } for c in controls]
    return {"success": True, "data": items}


# ---- WORK TRANSITIONS LIST (for master-data page) ----
@app.get("/api/v1/master-data/work-transitions", tags=["Master Data"])
async def list_work_transitions_paginated(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=10000),
    search: Optional[str] = Query(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List work transitions with pagination"""
    query = select(WorkTransition).where(WorkTransition.is_active == True)
    if search:
        query = query.where(or_(
            WorkTransition.line_number.ilike(f"%{search}%"),
            WorkTransition.to_owner.ilike(f"%{search}%"),
            WorkTransition.site_name.ilike(f"%{search}%"),
        ))
    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar()
    offset = (page - 1) * page_size
    result = await db.execute(query.offset(offset).limit(page_size).order_by(WorkTransition.id.desc()))
    transitions = result.scalars().all()
    items = [{
        "id": t.id, "line_number": t.line_number, "phase": t.phase,
        "phase_status": t.phase_status, "transition_type": t.transition_type,
        "from_owner": t.from_owner, "to_owner": t.to_owner,
        "site_code": t.site_code, "site_name": t.site_name,
        "region": t.region, "segment": t.segment,
        "process": t.process, "subprocess": t.subprocess,
        "frequency": t.frequency, "project_name": t.project_name,
        "sprint": t.sprint, "cross_training_status": t.cross_training_status,
        "guided_status": t.guided_status, "unguided_status": t.unguided_status,
        "sop_status": t.sop_status,
    } for t in transitions]
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    return {"success": True, "data": {"items": items, "total": total, "page": page,
            "page_size": page_size, "total_pages": total_pages}}


# ---- MASTER DATA REQUEST ENDPOINT ----
from fastapi import UploadFile, File
import uuid
import os
from datetime import datetime

UPLOAD_DIR = Path(__file__).parent.parent / "uploads" / "master_data_requests"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@app.post("/api/v1/master-data/{category}/validate-bulk", tags=["Master Data"])
async def validate_bulk_file(
    category: str,
    operation: str = Form(...),  # "update", "add", "delete"
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Validate a bulk upload file against the database.
    Checks: column structure, ID existence, duplicates, choice field values.
    """
    import json
    import io

    # Map category to model and config (using top-level imports)
    config_map = {
        "employee": {
            "model": EmployeeModel,
            "id_field": "employee_number",
            "fields": ["employee_number", "employee_name", "employee_email", "user_type", "location", "manager_email"],
            "choice_fields": {
                "user_type": ["User", "Super User"],
            },
            "unique_fields": ["employee_number", "employee_email"],
        },
        "site": {
            "model": Site,
            "id_field": "site_code",
            "fields": ["site_code", "site_name", "site", "sector", "segment", "division", "region", "zone", "country", "location", "controller_id", "controller_name", "site_controller_email", "tm_email", "pm_email"],
            "choice_fields": {
                "region": ["Africa", "Asia Pac", "Europe", "Middle East", "N/A", "North America", "South America"],
                "sector": ["INDUSTRIAL_SECTOR", "ELECTRICAL_SECTOR", "CORPORATE"],
                "segment": ["MGNA", "AEROSPACE", "ES AMERICAS PCS", "ES AMERICAS ARS", "ES AMERICAS ESS", "ESA HQ", "GEIS", "CORPORATE", "ELECTRICAL GLOBAL", "VEHICLE", "eMOBILITY", "N/A", "ELECTRICAL AMERICAS", "ES AMERICAS", "HYDRAULICS"],
                "zone": ["N/A", "Northwest Zone", "Central Zone -PL/CZ", "Southwest Zone", "Central Zone", "Southeast Zone", "META Zone"],
            },
            "unique_fields": ["site_code"],
        },
        "project": {
            "model": Project,
            "id_field": "project_code",
            "fields": ["project_code", "project_name", "project_description", "project_type", "project_manager_email", "sponsor_email", "start_date", "target_end_date", "status", "project_location", "transition_manager"],
            "choice_fields": {
                "status": ["Active", "Completed", "On Hold"],
            },
            "unique_fields": ["project_code"],
        },
        "control": {
            "model": Control,
            "id_field": "control_number",
            "fields": ["control_number", "control_name", "control_description", "control_type", "control_category", "frequency", "control_owner_email", "process", "north_star_ownership", "arcs_related"],
            "choice_fields": {
                "control_type": ["Preventive"],
                "control_category": ["GCC", "HR", "INV", "OTC", "PPE", "PTP", "RTR"],
                "frequency": ["Annual", "Daily/Weekly/Monthly/Quarterly", "Monthly", "Monthly/Quarterly (Depends on Risk Rating)", "On Demand", "Quarterly", "Quinquennial"],
                "arcs_related": ["ARCS", "NON ARCS"],
            },
            "unique_fields": ["control_number"],
        },
        "wt": {
            "model": WorkTransition,
            "id_field": "line_number",
            "fields": ["line_number", "phase", "phase_status", "transition_type", "from_owner", "to_owner", "site_code", "site_name", "region", "segment", "process", "subprocess", "frequency", "project_name", "sprint"],
            "choice_fields": {
                "phase": ["Cross Training", "Guided Phase"],
                "phase_status": ["In Progress", "Not Started"],
                "transition_type": ["New"],
                "region": ["Africa", "Asia Pac", "Europe", "Middle East", "N/A", "North America", "South America"],
                "segment": ["MGNA", "AEROSPACE", "ES AMERICAS PCS", "ES AMERICAS ARS", "ES AMERICAS ESS", "ESA HQ", "GEIS", "CORPORATE", "ELECTRICAL GLOBAL", "VEHICLE", "eMOBILITY", "N/A", "ELECTRICAL AMERICAS", "ES AMERICAS", "HYDRAULICS"],
            },
            "unique_fields": ["line_number"],
        },
    }

    cfg = config_map.get(category)
    if not cfg:
        raise HTTPException(status_code=400, detail=f"Unknown category: {category}")

    # Read file content
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        return {"success": False, "data": {"valid": False, "message": "File too large. Maximum 10MB allowed.", "errors": []}}

    # Parse file (CSV or Excel)
    try:
        ext = Path(file.filename).suffix.lower()
        if ext in (".xlsx", ".xls"):
            import openpyxl
            wb = openpyxl.load_workbook(io.BytesIO(content), read_only=True)
            ws = wb.active
            rows = list(ws.iter_rows(values_only=True))
            if len(rows) < 2:
                return {"success": True, "data": {"valid": False, "message": "File must have at least a header row and one data row.", "errors": []}}
            headers = [str(h).strip().lower() if h else "" for h in rows[0]]
            data_rows = [[str(c).strip() if c is not None else "" for c in row] for row in rows[1:] if any(c is not None and str(c).strip() for c in row)]
        else:
            text = content.decode("utf-8-sig")
            lines = text.strip().split("\n")
            if len(lines) < 2:
                return {"success": True, "data": {"valid": False, "message": "File must have at least a header row and one data row.", "errors": []}}
            # Simple CSV parse
            import csv
            reader = csv.reader(io.StringIO(text))
            all_rows = list(reader)
            headers = [h.strip().lower() for h in all_rows[0]]
            data_rows = [[c.strip() for c in row] for row in all_rows[1:] if any(c.strip() for c in row)]
    except Exception as e:
        return {"success": True, "data": {"valid": False, "message": f"Failed to parse file: {str(e)}", "errors": []}}

    if not data_rows:
        return {"success": True, "data": {"valid": False, "message": "No data rows found in file.", "errors": []}}

    errors = []
    warnings = []
    model = cfg["model"]
    id_field = cfg["id_field"]
    id_col_idx = None

    # Normalize headers for matching
    header_map = {}  # normalized_name -> column index
    for idx, h in enumerate(headers):
        header_map[h.replace(" ", "_").lower()] = idx

    # Find ID column
    id_field_lower = id_field.lower()
    for h, idx in header_map.items():
        if h == id_field_lower or h == "id" or h == id_field_lower.replace("_", ""):
            id_col_idx = idx
            break

    # ═══ VALIDATION BY OPERATION TYPE ═══

    if operation == "update":
        # Mass Update: Must have ID column + at least one other column
        if id_col_idx is None:
            errors.append(f"Missing required ID column: '{id_field}'. This column is needed to identify which records to update.")
            return {"success": True, "data": {"valid": False, "message": "Validation failed", "errors": errors, "warnings": warnings, "row_count": len(data_rows)}}

        non_id_cols = [h for h in headers if header_map.get(h.replace(" ", "_").lower(), -1) != id_col_idx and h]
        if len(non_id_cols) == 0:
            errors.append("File must contain at least one column besides the ID column to specify what to update.")

        # Check all IDs exist in database
        file_ids = []
        for row_idx, row in enumerate(data_rows):
            val = row[id_col_idx] if id_col_idx < len(row) else ""
            if not val:
                errors.append(f"Row {row_idx + 2}: ID column '{id_field}' is empty.")
            else:
                file_ids.append(val)

        if file_ids:
            # Query DB for existing IDs
            id_column = getattr(model, id_field)
            result = await db.execute(select(id_column).where(id_column.in_(file_ids)))
            existing_ids = set(str(r[0]) for r in result.fetchall())
            missing_ids = [fid for fid in file_ids if fid not in existing_ids]
            if missing_ids:
                sample = missing_ids[:5]
                errors.append(f"{len(missing_ids)} ID(s) not found in database: {', '.join(sample)}{'...' if len(missing_ids) > 5 else ''}")

        # Check duplicates within file
        id_counts = {}
        for fid in file_ids:
            id_counts[fid] = id_counts.get(fid, 0) + 1
        dups = [k for k, v in id_counts.items() if v > 1]
        if dups:
            errors.append(f"Duplicate IDs in file: {', '.join(dups[:5])}{'...' if len(dups) > 5 else ''}")

    elif operation == "add":
        # Bulk Add: Must have all required fields, check for duplicates
        required_fields = cfg["fields"]
        # Check required columns present
        present_cols = set(header_map.keys())
        missing_cols = []
        for rf in required_fields:
            rf_lower = rf.lower()
            if rf_lower not in present_cols and rf_lower.replace("_", "") not in present_cols:
                missing_cols.append(rf)
        if missing_cols:
            errors.append(f"Missing required columns for new records: {', '.join(missing_cols)}")

        # Check all rows have values in all columns
        for row_idx, row in enumerate(data_rows):
            empty_fields = []
            for rf in required_fields:
                rf_lower = rf.lower()
                col_idx = header_map.get(rf_lower, header_map.get(rf_lower.replace("_", ""), None))
                if col_idx is not None:
                    val = row[col_idx] if col_idx < len(row) else ""
                    if not val:
                        empty_fields.append(rf)
            if empty_fields:
                if row_idx < 5:  # Only report first 5 rows in detail
                    errors.append(f"Row {row_idx + 2}: Empty required fields: {', '.join(empty_fields)}")
                elif row_idx == 5:
                    errors.append("...more rows with empty fields (fix first rows and re-validate)")

        # Check for duplicates against database
        unique_fields = cfg["unique_fields"]
        for uf in unique_fields:
            uf_lower = uf.lower()
            col_idx = header_map.get(uf_lower, header_map.get(uf_lower.replace("_", ""), None))
            if col_idx is not None:
                file_vals = [row[col_idx] for row in data_rows if col_idx < len(row) and row[col_idx]]
                if file_vals:
                    # Check against DB
                    db_col = getattr(model, uf)
                    result = await db.execute(select(db_col).where(db_col.in_(file_vals)))
                    existing = set(str(r[0]) for r in result.fetchall())
                    db_dups = [v for v in file_vals if v in existing]
                    if db_dups:
                        sample = list(set(db_dups))[:5]
                        errors.append(f"'{uf}' values already exist in database: {', '.join(sample)}{'...' if len(set(db_dups)) > 5 else ''}")

                    # Check within file duplicates
                    seen = set()
                    file_dups = set()
                    for v in file_vals:
                        if v in seen:
                            file_dups.add(v)
                        seen.add(v)
                    if file_dups:
                        sample = list(file_dups)[:5]
                        errors.append(f"Duplicate '{uf}' values within file: {', '.join(sample)}{'...' if len(file_dups) > 5 else ''}")

    elif operation == "delete":
        # Bulk Delete: Must have ID column only, all IDs must exist
        if id_col_idx is None:
            errors.append(f"Missing required ID column: '{id_field}'. This column is needed to identify records to delete.")
            return {"success": True, "data": {"valid": False, "message": "Validation failed", "errors": errors, "warnings": warnings, "row_count": len(data_rows)}}

        file_ids = []
        for row_idx, row in enumerate(data_rows):
            val = row[id_col_idx] if id_col_idx < len(row) else ""
            if not val:
                errors.append(f"Row {row_idx + 2}: ID column '{id_field}' is empty.")
            else:
                file_ids.append(val)

        if file_ids:
            id_column = getattr(model, id_field)
            result = await db.execute(select(id_column).where(id_column.in_(file_ids)))
            existing_ids = set(str(r[0]) for r in result.fetchall())
            missing_ids = [fid for fid in file_ids if fid not in existing_ids]
            if missing_ids:
                sample = missing_ids[:5]
                errors.append(f"{len(missing_ids)} ID(s) not found in database (cannot delete non-existent records): {', '.join(sample)}{'...' if len(missing_ids) > 5 else ''}")

        # Check duplicates
        id_counts = {}
        for fid in file_ids:
            id_counts[fid] = id_counts.get(fid, 0) + 1
        dups = [k for k, v in id_counts.items() if v > 1]
        if dups:
            warnings.append(f"Duplicate IDs in file (will be de-duplicated): {', '.join(dups[:5])}")

    # ═══ CHOICE FIELD VALIDATION (all operations except delete) ═══
    if operation != "delete":
        choice_fields = cfg.get("choice_fields", {})
        for field_name, allowed_values in choice_fields.items():
            fn_lower = field_name.lower()
            col_idx = header_map.get(fn_lower, header_map.get(fn_lower.replace("_", ""), None))
            if col_idx is not None:
                allowed_lower = [v.lower() for v in allowed_values]
                invalid_rows = []
                for row_idx, row in enumerate(data_rows):
                    val = row[col_idx] if col_idx < len(row) else ""
                    if val and val.lower() not in allowed_lower:
                        invalid_rows.append((row_idx + 2, val))
                if invalid_rows:
                    sample = invalid_rows[:3]
                    sample_text = "; ".join([f"Row {r}: '{v}'" for r, v in sample])
                    errors.append(f"Invalid values for '{field_name}': {sample_text}. Allowed: {', '.join(allowed_values)}")

    # ═══ EMAIL FORMAT VALIDATION ═══
    import re
    email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    email_fields = [f for f in cfg["fields"] if "email" in f.lower()]
    if operation != "delete":
        for ef in email_fields:
            ef_lower = ef.lower()
            col_idx = header_map.get(ef_lower, header_map.get(ef_lower.replace("_", ""), None))
            if col_idx is not None:
                invalid_emails = []
                for row_idx, row in enumerate(data_rows):
                    val = row[col_idx] if col_idx < len(row) else ""
                    if val and not email_pattern.match(val):
                        invalid_emails.append((row_idx + 2, val))
                if invalid_emails:
                    sample = invalid_emails[:3]
                    sample_text = "; ".join([f"Row {r}: '{v}'" for r, v in sample])
                    warnings.append(f"Invalid email format in '{ef}': {sample_text}")

    # Build result
    is_valid = len(errors) == 0
    col_info = [h for h in headers if h]

    return {
        "success": True,
        "data": {
            "valid": is_valid,
            "message": "File validated successfully — ready to submit" if is_valid else "Validation failed — please fix errors before submitting",
            "errors": errors,
            "warnings": warnings,
            "row_count": len(data_rows),
            "columns_found": col_info,
            "operation": operation,
            "category": category,
        }
    }


@app.post("/api/v1/master-data/{category}/request-update", tags=["Master Data"])
async def submit_master_data_request(
    category: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    entity_type: str = Form(...),
    request_type: str = Form(...),
    priority: str = Form("Normal"),
    reason: str = Form(...),
    record_id: Optional[str] = Form(None),
    record_code: Optional[str] = Form(None),
    fields_to_update: Optional[str] = Form(None),
    current_value: Optional[str] = Form(None),
    expected_value: Optional[str] = Form(None),
    new_record_data: Optional[str] = Form(None),
    operation: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
):
    """
    Submit update/add/delete/bulk request for any master data entity.
    All requests go through approval workflow.
    """
    import json
    from app.models.request import (
        WorkTransitionUpdateRequest, EmployeeUpdateRequest,
        SiteUpdateRequest, ProjectUpdateRequest, ControlUpdateRequest,
    )

    model_map = {
        "wt": WorkTransitionUpdateRequest,
        "employee": EmployeeUpdateRequest,
        "site": SiteUpdateRequest,
        "project": ProjectUpdateRequest,
        "control": ControlUpdateRequest,
    }

    model = model_map.get(category)
    if not model:
        raise HTTPException(status_code=400, detail=f"Unknown category: {category}")

    # Generate request number
    prefix_map = {"wt": "WT", "employee": "EMP", "site": "SITE", "project": "PROJ", "control": "CTRL"}
    prefix = prefix_map.get(category, "REQ")
    count_result = await db.execute(select(func.count(model.id)))
    count = (count_result.scalar() or 0) + 1
    request_number = f"{prefix}-{count:05d}"

    # Save file if uploaded
    uploaded_file_path = None
    if file and file.filename:
        # Validate file size (10MB max)
        content = await file.read()
        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File too large. Maximum 10MB allowed.")
        ext = Path(file.filename).suffix.lower()
        allowed = {'.csv', '.xlsx', '.xls', '.pdf', '.png', '.jpg', '.jpeg', '.docx'}
        if ext not in allowed:
            raise HTTPException(status_code=400, detail=f"File type {ext} not allowed.")
        safe_name = f"{request_number}_{uuid.uuid4().hex[:8]}{ext}"
        file_path = UPLOAD_DIR / safe_name
        with open(file_path, "wb") as f:
            f.write(content)
        uploaded_file_path = safe_name

    # Build requested_changes JSON
    requested_changes = {
        "request_type": request_type,
        "fields_to_update": json.loads(fields_to_update) if fields_to_update else [],
        "current_value": current_value or "",
        "expected_value": expected_value or "",
        "new_record_data": json.loads(new_record_data) if new_record_data else None,
        "operation": operation,
    }
    if record_id:
        requested_changes["record_id"] = record_id
    if record_code:
        requested_changes["record_code"] = record_code

    # Create the request record
    new_request = model(
        request_number=request_number,
        request_type=request_type,
        requested_changes=requested_changes,
        reason_for_change=reason,
        requested_by=current_user.employee_name,
        requested_by_email=current_user.employee_email,
        request_date=datetime.utcnow(),
        status="Pending",
        priority=priority,
        uploaded_file_path=uploaded_file_path,
    )

    # Set entity-specific reference fields
    if category == "wt" and record_id:
        new_request.work_transition_id = int(record_id) if record_id.isdigit() else None
        new_request.line_number = record_code
    elif category == "employee" and record_id:
        new_request.employee_id = int(record_id) if record_id.isdigit() else None
        new_request.employee_number = record_code
    elif category == "site" and record_id:
        new_request.site_id = int(record_id) if record_id.isdigit() else None
        new_request.site_code = record_code
    elif category == "project" and record_id:
        new_request.project_id = int(record_id) if record_id.isdigit() else None
        new_request.project_code = record_code
    elif category == "control" and record_id:
        new_request.control_id = int(record_id) if record_id.isdigit() else None
        new_request.control_number = record_code

    db.add(new_request)
    await db.commit()
    await db.refresh(new_request)

    logger.info(f"Master data request {request_number} ({request_type}) submitted by {current_user.employee_email} for {category}")

    return {
        "success": True,
        "data": {
            "id": new_request.id,
            "request_number": request_number,
            "status": "Pending",
            "message": f"Your {request_type.lower()} request has been submitted and is awaiting admin approval."
        }
    }


@app.get("/api/v1/update-requests/{category}", tags=["Update Requests"])
async def list_update_requests(
    category: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=1000),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List update requests by category"""
    from app.models.request import (
        CentralRepositoryUpdateRequest, WorkTransitionUpdateRequest,
        EmployeeUpdateRequest, SiteUpdateRequest,
        ProjectUpdateRequest, ControlUpdateRequest,
    )
    model_map = {
        "central-repository": CentralRepositoryUpdateRequest,
        "work-transition": WorkTransitionUpdateRequest,
        "employee": EmployeeUpdateRequest,
        "site": SiteUpdateRequest,
        "project": ProjectUpdateRequest,
        "control": ControlUpdateRequest,
        # Short aliases used by frontend
        "cr": CentralRepositoryUpdateRequest,
        "wt": WorkTransitionUpdateRequest,
    }
    model = model_map.get(category)
    if not model:
        raise HTTPException(status_code=404, detail=f"Unknown category: {category}")

    query = select(model)
    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar()
    offset = (page - 1) * page_size
    result = await db.execute(query.offset(offset).limit(page_size).order_by(model.id.desc()))
    requests = result.scalars().all()
    items = [{
        "id": r.id, "request_number": r.request_number, "request_type": r.request_type,
        "requested_by": r.requested_by, "requested_by_email": r.requested_by_email,
        "status": r.status, "request_date": str(r.request_date) if r.request_date else None,
        "reason_for_change": getattr(r, 'reason_for_change', None),
        "priority": getattr(r, 'priority', 'Normal'),
        "uploaded_file_path": getattr(r, 'uploaded_file_path', None),
        "requested_changes": getattr(r, 'requested_changes', None),
        "approved_by": getattr(r, 'approved_by', None),
        "approved_at": str(r.approved_at) if getattr(r, 'approved_at', None) else None,
        "approval_comments": getattr(r, 'approval_comments', None),
        "implemented_by": getattr(r, 'implemented_by', None),
        "implemented_at": str(r.implemented_at) if getattr(r, 'implemented_at', None) else None,
    } for r in requests]
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    return {"success": True, "data": {"items": items, "total": total, "page": page,
            "page_size": page_size, "total_pages": total_pages}}


@app.get("/api/v1/update-requests/{category}/{request_id}", tags=["Update Requests"])
async def get_update_request_detail(
    category: str,
    request_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a single update request with full details"""
    from app.models.request import (
        CentralRepositoryUpdateRequest, WorkTransitionUpdateRequest,
        EmployeeUpdateRequest, SiteUpdateRequest,
        ProjectUpdateRequest, ControlUpdateRequest,
    )
    model_map = {
        "central-repository": CentralRepositoryUpdateRequest,
        "work-transition": WorkTransitionUpdateRequest,
        "employee": EmployeeUpdateRequest,
        "site": SiteUpdateRequest,
        "project": ProjectUpdateRequest,
        "control": ControlUpdateRequest,
        "cr": CentralRepositoryUpdateRequest,
        "wt": WorkTransitionUpdateRequest,
    }
    model = model_map.get(category)
    if not model:
        raise HTTPException(status_code=404, detail=f"Unknown category: {category}")

    result = await db.execute(select(model).where(model.id == request_id))
    req = result.scalar_one_or_none()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")

    return {
        "success": True,
        "data": {
            "id": req.id,
            "request_number": req.request_number,
            "request_type": req.request_type,
            "requested_by": req.requested_by,
            "requested_by_email": req.requested_by_email,
            "status": req.status,
            "request_date": str(req.request_date) if req.request_date else None,
            "reason_for_change": getattr(req, 'reason_for_change', None),
            "priority": getattr(req, 'priority', 'Normal'),
            "uploaded_file_path": getattr(req, 'uploaded_file_path', None),
            "requested_changes": getattr(req, 'requested_changes', None),
            "approved_by": getattr(req, 'approved_by', None),
            "approved_at": str(req.approved_at) if getattr(req, 'approved_at', None) else None,
            "approval_comments": getattr(req, 'approval_comments', None),
            "implemented_by": getattr(req, 'implemented_by', None),
            "implemented_at": str(req.implemented_at) if getattr(req, 'implemented_at', None) else None,
        }
    }


@app.put("/api/v1/update-requests/{category}/{request_id}/action", tags=["Update Requests"])
async def process_update_request(
    category: str,
    request_id: int,
    action: str = Form(...),  # "approve", "reject", "implement", "close"
    comments: str = Form(""),
    resolution_owner_id: Optional[int] = Form(None),
    resolution_owner_name: Optional[str] = Form(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Process an update request action for any category.
    
    Categories: cr, wt, employee, site, project, control
    Actions: approve, reject, implement, close
    """
    from datetime import datetime
    from app.models.request import (
        CentralRepositoryUpdateRequest, WorkTransitionUpdateRequest,
        EmployeeUpdateRequest, SiteUpdateRequest,
        ProjectUpdateRequest, ControlUpdateRequest,
    )
    
    model_map = {
        "cr": CentralRepositoryUpdateRequest,
        "wt": WorkTransitionUpdateRequest,
        "employee": EmployeeUpdateRequest,
        "site": SiteUpdateRequest,
        "project": ProjectUpdateRequest,
        "control": ControlUpdateRequest,
    }
    
    model = model_map.get(category)
    if not model:
        raise HTTPException(status_code=404, detail=f"Unknown category: {category}")
    
    # Get the request
    result = await db.execute(select(model).where(model.id == request_id))
    req = result.scalar_one_or_none()
    
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    
    now = datetime.now()
    admin_user = current_user.get("name", "Admin") if isinstance(current_user, dict) else "Admin"
    
    # Process the action
    if action == "approve":
        req.status = "Approved"
        req.approved_by = admin_user
        req.approved_at = now
        if hasattr(req, 'approval_comments'):
            req.approval_comments = comments
            
    elif action == "reject":
        req.status = "Rejected"
        req.approved_by = admin_user
        req.approved_at = now
        if hasattr(req, 'approval_comments'):
            req.approval_comments = comments
            
    elif action == "implement":
        req.status = "Implemented"
        if hasattr(req, 'implemented_by'):
            req.implemented_by = admin_user
        if hasattr(req, 'implemented_at'):
            req.implemented_at = now
        if hasattr(req, 'implementation_notes'):
            req.implementation_notes = comments
        # Fall back to approved_by if implemented fields don't exist
        else:
            req.approved_by = admin_user
            req.approved_at = now
            
    elif action == "close" or action == "cancel":
        req.status = "Cancelled"
        req.approved_by = admin_user
        req.approved_at = now
        
    elif action == "assign_resolution_owner":
        if not resolution_owner_id:
            raise HTTPException(status_code=400, detail="Resolution owner ID required")
        if hasattr(req, 'approver_email'):
            req.approver_email = f"assigned_to_{resolution_owner_id}"
    else:
        raise HTTPException(status_code=400, detail=f"Unknown action: {action}")
    
    await db.commit()
    await db.refresh(req)
    
    return {
        "success": True,
        "message": f"Request {action}d successfully",
        "data": {
            "request_number": req.request_number,
            "new_status": req.status,
            "action": action
        }
    }


@app.get("/api/v1/mec/activities", tags=["MEC"])
async def mec_activities(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    site_code: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List activities flagged for month-end checklist"""
    from sqlalchemy import or_
    query = select(ActivityCentralRepository).where(
        ActivityCentralRepository.is_deleted == False,
        ActivityCentralRepository.is_month_end == True
    )
    if search:
        query = query.where(or_(
            ActivityCentralRepository.line_number.ilike(f"%{search}%"),
            ActivityCentralRepository.activity_type.ilike(f"%{search}%"),
            ActivityCentralRepository.sub_activity.ilike(f"%{search}%"),
            ActivityCentralRepository.site_name.ilike(f"%{search}%"),
            ActivityCentralRepository.first_owner.ilike(f"%{search}%"),
        ))
    if region:
        query = query.where(ActivityCentralRepository.region == region)
    if site_code:
        query = query.where(ActivityCentralRepository.site_code == site_code)
    if status:
        query = query.where(ActivityCentralRepository.status == status)

    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar()
    offset = (page - 1) * page_size
    result = await db.execute(query.offset(offset).limit(page_size).order_by(ActivityCentralRepository.id))
    activities = result.scalars().all()
    items = [{
        "id": a.id, "line_number": a.line_number, "activity_type": a.activity_type,
        "sub_activity": a.sub_activity, "site_code": a.site_code, "site_name": a.site_name,
        "region": a.region, "segment": a.segment, "first_owner": a.first_owner,
        "first_owner_email": a.first_owner_email, "status": a.status,
        "current_phase": a.current_phase, "frequency": a.frequency,
        "due_date": str(a.due_date) if a.due_date else None,
        "is_critical": a.is_critical,
    } for a in activities]
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    return {"success": True, "data": {"items": items, "total": total, "page": page,
            "page_size": page_size, "total_pages": total_pages}}


@app.get("/api/v1/mec/summary", tags=["MEC"])
async def mec_summary(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """MEC summary statistics"""
    total_mec = (await db.execute(
        select(func.count(ActivityCentralRepository.id)).where(
            ActivityCentralRepository.is_deleted == False,
            ActivityCentralRepository.is_month_end == True
        )
    )).scalar() or 0

    active_mec = (await db.execute(
        select(func.count(ActivityCentralRepository.id)).where(
            ActivityCentralRepository.is_deleted == False,
            ActivityCentralRepository.is_month_end == True,
            ActivityCentralRepository.status == "Active"
        )
    )).scalar() or 0

    critical_mec = (await db.execute(
        select(func.count(ActivityCentralRepository.id)).where(
            ActivityCentralRepository.is_deleted == False,
            ActivityCentralRepository.is_month_end == True,
            ActivityCentralRepository.is_critical == True
        )
    )).scalar() or 0

    # By region
    reg = await db.execute(
        select(ActivityCentralRepository.region, func.count(ActivityCentralRepository.id)).where(
            ActivityCentralRepository.is_deleted == False,
            ActivityCentralRepository.is_month_end == True,
            ActivityCentralRepository.region.isnot(None)
        ).group_by(ActivityCentralRepository.region)
    )
    by_region = {r[0]: r[1] for r in reg.all() if r[0]}

    # By status
    st = await db.execute(
        select(ActivityCentralRepository.status, func.count(ActivityCentralRepository.id)).where(
            ActivityCentralRepository.is_deleted == False,
            ActivityCentralRepository.is_month_end == True,
        ).group_by(ActivityCentralRepository.status)
    )
    by_status = {r[0] or "Unknown": r[1] for r in st.all()}

    return {"success": True, "data": {
        "total": total_mec, "active": active_mec, "critical": critical_mec,
        "by_region": by_region, "by_status": by_status,
    }}


# ════════════════════════════════════════════════════════════════
# ─── ADVANCED ANALYTICS / PROMPT-DRIVEN REPORTS ENGINE ─────────
# ════════════════════════════════════════════════════════════════

@app.post("/api/v1/analytics/query", tags=["Analytics"])
async def analytics_query(
    prompt: str = Form(...),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Prompt-driven analytics engine.
    Parses natural language prompt, maps to query templates, executes, and returns
    chart data + insights.
    """
    import re
    from datetime import datetime, timedelta
    from collections import Counter

    prompt_lower = prompt.lower().strip()

    # ═══ KEYWORD DETECTION ═══
    # Entity detection
    entity = None
    if any(w in prompt_lower for w in ["activit", "central repository", "task"]):
        entity = "activities"
    elif any(w in prompt_lower for w in ["issue", "problem", "incident", "bug"]):
        entity = "issues"
    elif any(w in prompt_lower for w in ["transition", "work transition", "wt "]):
        entity = "transitions"
    elif any(w in prompt_lower for w in ["employee", "user", "people", "headcount", "staff"]):
        entity = "employees"
    elif any(w in prompt_lower for w in ["site", "location", "plant", "facility"]):
        entity = "sites"
    elif any(w in prompt_lower for w in ["project"]):
        entity = "projects"
    elif any(w in prompt_lower for w in ["control", "compliance"]):
        entity = "controls"
    elif any(w in prompt_lower for w in ["request", "pending", "approval"]):
        entity = "requests"
    elif any(w in prompt_lower for w in ["month end", "mec", "checklist"]):
        entity = "mec"
    elif any(w in prompt_lower for w in ["overview", "summary", "dashboard", "overall"]):
        entity = "overview"

    # Grouping detection
    group_by = None
    if any(w in prompt_lower for w in ["by region", "region"]):
        group_by = "region"
    elif any(w in prompt_lower for w in ["by status", "status"]):
        group_by = "status"
    elif any(w in prompt_lower for w in ["by site", "site"]):
        group_by = "site"
    elif any(w in prompt_lower for w in ["by segment", "segment"]):
        group_by = "segment"
    elif any(w in prompt_lower for w in ["by type", "type", "category"]):
        group_by = "type"
    elif any(w in prompt_lower for w in ["by owner", "owner", "workload"]):
        group_by = "owner"
    elif any(w in prompt_lower for w in ["by frequency", "frequency"]):
        group_by = "frequency"
    elif any(w in prompt_lower for w in ["by severity", "severity"]):
        group_by = "severity"
    elif any(w in prompt_lower for w in ["by phase", "phase"]):
        group_by = "phase"
    elif any(w in prompt_lower for w in ["by location", "location"]):
        group_by = "location"
    elif any(w in prompt_lower for w in ["by zone", "zone"]):
        group_by = "zone"

    # Trend detection
    is_trend = any(w in prompt_lower for w in ["trend", "over time", "monthly", "weekly", "progress", "growth", "decline", "trajectory", "last", "month", "quarter"])

    # Comparison detection
    is_comparison = any(w in prompt_lower for w in ["compare", "vs", "versus", "comparison"])

    # Top/Bottom detection
    top_n = None
    top_match = re.search(r'top\s*(\d+)', prompt_lower)
    bottom_match = re.search(r'bottom\s*(\d+)', prompt_lower)
    if top_match:
        top_n = int(top_match.group(1))
    elif bottom_match:
        top_n = -int(bottom_match.group(1))
    elif "top" in prompt_lower:
        top_n = 10

    # Critical filter
    is_critical = "critical" in prompt_lower

    # ═══ QUERY EXECUTION ═══
    charts = []
    insights = []
    kpis = []

    # Helper: generate insight bullets from data
    def generate_insights(data_dict, entity_name, group_name):
        if not data_dict:
            return []
        total = sum(data_dict.values())
        sorted_items = sorted(data_dict.items(), key=lambda x: x[1], reverse=True)
        bullets = []
        if sorted_items:
            top_item = sorted_items[0]
            top_pct = (top_item[1] / total * 100) if total > 0 else 0
            bullets.append(f"{top_item[0]} leads with {top_item[1]:,} {entity_name} ({top_pct:.1f}% of total)")
        if len(sorted_items) > 1:
            bottom_item = sorted_items[-1]
            bullets.append(f"{bottom_item[0]} has the lowest count at {bottom_item[1]:,}")
        if total > 0:
            avg = total / len(data_dict)
            above_avg = [k for k, v in data_dict.items() if v > avg]
            bullets.append(f"Average per {group_name}: {avg:,.0f} | {len(above_avg)} of {len(data_dict)} above average")
        return bullets

    # ─── ACTIVITIES QUERIES ───
    if entity == "activities" or (entity is None and group_by in ["region", "status", "site", "segment", "owner", "frequency"]):
        if entity is None:
            entity = "activities"

        if group_by == "region" or (group_by is None and not is_trend):
            result = await db.execute(
                select(ActivityCentralRepository.region, func.count(ActivityCentralRepository.id))
                .where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.region.isnot(None))
                .group_by(ActivityCentralRepository.region)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            if top_n and top_n > 0:
                data = dict(sorted(data.items(), key=lambda x: x[1], reverse=True)[:top_n])
            elif top_n and top_n < 0:
                data = dict(sorted(data.items(), key=lambda x: x[1])[:abs(top_n)])
            charts.append({"id": "act_region", "title": "Activities by Region", "type": "bar", "labels": list(data.keys()), "datasets": [{"label": "Activities", "data": list(data.values())}]})
            insights = generate_insights(data, "activities", "region")

            # Also add status breakdown
            if group_by is None:
                result2 = await db.execute(
                    select(ActivityCentralRepository.status, func.count(ActivityCentralRepository.id))
                    .where(ActivityCentralRepository.is_deleted == False)
                    .group_by(ActivityCentralRepository.status)
                )
                status_data = {r[0] or "Unknown": r[1] for r in result2.all()}
                charts.append({"id": "act_status", "title": "Activities by Status", "type": "doughnut", "labels": list(status_data.keys()), "datasets": [{"label": "Activities", "data": list(status_data.values())}]})

        elif group_by == "status":
            result = await db.execute(
                select(ActivityCentralRepository.status, func.count(ActivityCentralRepository.id))
                .where(ActivityCentralRepository.is_deleted == False)
                .group_by(ActivityCentralRepository.status)
            )
            data = {r[0] or "Unknown": r[1] for r in result.all()}
            charts.append({"id": "act_status", "title": "Activities by Status", "type": "doughnut", "labels": list(data.keys()), "datasets": [{"label": "Activities", "data": list(data.values())}]})
            insights = generate_insights(data, "activities", "status")

        elif group_by == "site":
            limit = top_n if top_n and top_n > 0 else 15
            result = await db.execute(
                select(ActivityCentralRepository.site_name, func.count(ActivityCentralRepository.id).label("cnt"))
                .where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.site_name.isnot(None))
                .group_by(ActivityCentralRepository.site_name)
                .order_by(func.count(ActivityCentralRepository.id).desc())
                .limit(limit)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "act_site", "title": f"Top {limit} Sites by Activity Count", "type": "horizontalBar", "labels": list(data.keys()), "datasets": [{"label": "Activities", "data": list(data.values())}]})
            insights = generate_insights(data, "activities", "site")

        elif group_by == "segment":
            result = await db.execute(
                select(ActivityCentralRepository.segment, func.count(ActivityCentralRepository.id))
                .where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.segment.isnot(None))
                .group_by(ActivityCentralRepository.segment)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "act_segment", "title": "Activities by Segment", "type": "bar", "labels": list(data.keys()), "datasets": [{"label": "Activities", "data": list(data.values())}]})
            insights = generate_insights(data, "activities", "segment")

        elif group_by == "owner":
            result = await db.execute(
                select(ActivityCentralRepository.first_owner, func.count(ActivityCentralRepository.id).label("cnt"))
                .where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.first_owner.isnot(None))
                .group_by(ActivityCentralRepository.first_owner)
                .order_by(func.count(ActivityCentralRepository.id).desc())
                .limit(top_n if top_n and top_n > 0 else 10)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "act_owner", "title": "Top Activity Owners (Workload)", "type": "horizontalBar", "labels": list(data.keys()), "datasets": [{"label": "Activities", "data": list(data.values())}]})
            insights = generate_insights(data, "activities", "owner")

        elif group_by == "frequency":
            result = await db.execute(
                select(ActivityCentralRepository.frequency, func.count(ActivityCentralRepository.id))
                .where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.frequency.isnot(None))
                .group_by(ActivityCentralRepository.frequency)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "act_freq", "title": "Activities by Frequency", "type": "doughnut", "labels": list(data.keys()), "datasets": [{"label": "Activities", "data": list(data.values())}]})
            insights = generate_insights(data, "activities", "frequency")

        elif group_by == "type":
            result = await db.execute(
                select(ActivityCentralRepository.activity_type, func.count(ActivityCentralRepository.id))
                .where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.activity_type.isnot(None))
                .group_by(ActivityCentralRepository.activity_type)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "act_type", "title": "Activities by Type", "type": "bar", "labels": list(data.keys()), "datasets": [{"label": "Activities", "data": list(data.values())}]})
            insights = generate_insights(data, "activities", "type")

        # Add KPIs for activities
        total_act = (await db.execute(select(func.count(ActivityCentralRepository.id)).where(ActivityCentralRepository.is_deleted == False))).scalar() or 0
        critical_act = (await db.execute(select(func.count(ActivityCentralRepository.id)).where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.is_critical == True))).scalar() or 0
        mec_act = (await db.execute(select(func.count(ActivityCentralRepository.id)).where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.is_month_end == True))).scalar() or 0
        kpis = [
            {"label": "Total Activities", "value": total_act, "icon": "tasks", "color": "indigo"},
            {"label": "Critical", "value": critical_act, "icon": "bolt", "color": "red"},
            {"label": "Month-End", "value": mec_act, "icon": "calendar-check", "color": "amber"},
        ]

    # ─── ISSUES QUERIES ───
    elif entity == "issues":
        if group_by == "severity" or (group_by is None and not is_trend):
            result = await db.execute(
                select(IssueLog.severity, func.count(IssueLog.id)).group_by(IssueLog.severity)
            )
            data = {r[0] or "Unknown": r[1] for r in result.all()}
            charts.append({"id": "issue_sev", "title": "Issues by Severity", "type": "doughnut", "labels": list(data.keys()), "datasets": [{"label": "Issues", "data": list(data.values())}]})
            insights = generate_insights(data, "issues", "severity")

        if group_by == "status" or group_by is None:
            result = await db.execute(
                select(IssueLog.status, func.count(IssueLog.id)).group_by(IssueLog.status)
            )
            data = {r[0] or "Unknown": r[1] for r in result.all()}
            chart_type = "bar" if group_by == "status" else "bar"
            charts.append({"id": "issue_status", "title": "Issues by Status", "type": chart_type, "labels": list(data.keys()), "datasets": [{"label": "Issues", "data": list(data.values())}]})
            if group_by == "status":
                insights = generate_insights(data, "issues", "status")

        if group_by == "region":
            result = await db.execute(
                select(IssueLog.region, func.count(IssueLog.id))
                .where(IssueLog.region.isnot(None))
                .group_by(IssueLog.region)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "issue_region", "title": "Issues by Region", "type": "bar", "labels": list(data.keys()), "datasets": [{"label": "Issues", "data": list(data.values())}]})
            insights = generate_insights(data, "issues", "region")

        # Issue KPIs
        total_issues = (await db.execute(select(func.count(IssueLog.id)))).scalar() or 0
        open_issues = (await db.execute(select(func.count(IssueLog.id)).where(IssueLog.status == "Open"))).scalar() or 0
        closed_issues = (await db.execute(select(func.count(IssueLog.id)).where(IssueLog.status == "Closed"))).scalar() or 0
        kpis = [
            {"label": "Total Issues", "value": total_issues, "icon": "exclamation-circle", "color": "pink"},
            {"label": "Open", "value": open_issues, "icon": "circle-exclamation", "color": "red"},
            {"label": "Closed", "value": closed_issues, "icon": "check-circle", "color": "emerald"},
        ]

    # ─── TRANSITIONS QUERIES ───
    elif entity == "transitions":
        if group_by == "phase" or group_by is None:
            result = await db.execute(
                select(WorkTransition.phase, func.count(WorkTransition.id))
                .where(WorkTransition.is_active == True)
                .group_by(WorkTransition.phase)
            )
            data = {r[0] or "Unknown": r[1] for r in result.all()}
            charts.append({"id": "wt_phase", "title": "Transitions by Phase", "type": "doughnut", "labels": list(data.keys()), "datasets": [{"label": "Transitions", "data": list(data.values())}]})
            insights = generate_insights(data, "transitions", "phase")

        if group_by == "status" or group_by is None:
            result = await db.execute(
                select(WorkTransition.phase_status, func.count(WorkTransition.id))
                .where(WorkTransition.is_active == True)
                .group_by(WorkTransition.phase_status)
            )
            data = {r[0] or "Unknown": r[1] for r in result.all()}
            charts.append({"id": "wt_status", "title": "Transitions by Status", "type": "bar", "labels": list(data.keys()), "datasets": [{"label": "Transitions", "data": list(data.values())}]})
            if group_by == "status":
                insights = generate_insights(data, "transitions", "status")

        if group_by == "region":
            result = await db.execute(
                select(WorkTransition.region, func.count(WorkTransition.id))
                .where(WorkTransition.is_active == True, WorkTransition.region.isnot(None))
                .group_by(WorkTransition.region)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "wt_region", "title": "Transitions by Region", "type": "bar", "labels": list(data.keys()), "datasets": [{"label": "Transitions", "data": list(data.values())}]})
            insights = generate_insights(data, "transitions", "region")

        if group_by == "segment":
            result = await db.execute(
                select(WorkTransition.segment, func.count(WorkTransition.id))
                .where(WorkTransition.is_active == True, WorkTransition.segment.isnot(None))
                .group_by(WorkTransition.segment)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "wt_segment", "title": "Transitions by Segment", "type": "horizontalBar", "labels": list(data.keys()), "datasets": [{"label": "Transitions", "data": list(data.values())}]})
            insights = generate_insights(data, "transitions", "segment")

        # Transition KPIs
        total_wt = (await db.execute(select(func.count(WorkTransition.id)).where(WorkTransition.is_active == True))).scalar() or 0
        in_progress_wt = (await db.execute(select(func.count(WorkTransition.id)).where(WorkTransition.is_active == True, WorkTransition.phase_status == "In Progress"))).scalar() or 0
        kpis = [
            {"label": "Total Transitions", "value": total_wt, "icon": "right-left", "color": "indigo"},
            {"label": "In Progress", "value": in_progress_wt, "icon": "spinner", "color": "amber"},
        ]

    # ─── EMPLOYEES QUERIES ───
    elif entity == "employees":
        if group_by == "location" or group_by is None:
            result = await db.execute(
                select(EmployeeModel.location, func.count(EmployeeModel.id))
                .where(EmployeeModel.is_active == True, EmployeeModel.location.isnot(None))
                .group_by(EmployeeModel.location)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "emp_loc", "title": "Employees by Location", "type": "bar", "labels": list(data.keys()), "datasets": [{"label": "Employees", "data": list(data.values())}]})
            insights = generate_insights(data, "employees", "location")

        if group_by == "type" or group_by is None:
            result = await db.execute(
                select(EmployeeModel.user_type, func.count(EmployeeModel.id))
                .where(EmployeeModel.is_active == True)
                .group_by(EmployeeModel.user_type)
            )
            data = {r[0] or "Standard": r[1] for r in result.all()}
            charts.append({"id": "emp_type", "title": "Employees by Type", "type": "doughnut", "labels": list(data.keys()), "datasets": [{"label": "Employees", "data": list(data.values())}]})
            if group_by == "type":
                insights = generate_insights(data, "employees", "type")

        total_emp = (await db.execute(select(func.count(EmployeeModel.id)).where(EmployeeModel.is_active == True))).scalar() or 0
        kpis = [{"label": "Total Employees", "value": total_emp, "icon": "users", "color": "indigo"}]

    # ─── SITES QUERIES ───
    elif entity == "sites":
        if group_by == "region" or group_by is None:
            result = await db.execute(
                select(Site.region, func.count(Site.id))
                .where(Site.is_active == True, Site.region.isnot(None))
                .group_by(Site.region)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "site_region", "title": "Sites by Region", "type": "bar", "labels": list(data.keys()), "datasets": [{"label": "Sites", "data": list(data.values())}]})
            insights = generate_insights(data, "sites", "region")

        if group_by == "segment" or (group_by is None):
            result = await db.execute(
                select(Site.segment, func.count(Site.id))
                .where(Site.is_active == True, Site.segment.isnot(None))
                .group_by(Site.segment)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "site_segment", "title": "Sites by Segment", "type": "doughnut", "labels": list(data.keys()), "datasets": [{"label": "Sites", "data": list(data.values())}]})
            if group_by == "segment":
                insights = generate_insights(data, "sites", "segment")

        if group_by == "zone":
            result = await db.execute(
                select(Site.zone, func.count(Site.id))
                .where(Site.is_active == True, Site.zone.isnot(None))
                .group_by(Site.zone)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "site_zone", "title": "Sites by Zone", "type": "bar", "labels": list(data.keys()), "datasets": [{"label": "Sites", "data": list(data.values())}]})
            insights = generate_insights(data, "sites", "zone")

        total_sites = (await db.execute(select(func.count(Site.id)).where(Site.is_active == True))).scalar() or 0
        kpis = [{"label": "Total Sites", "value": total_sites, "icon": "building", "color": "indigo"}]

    # ─── PROJECTS QUERIES ───
    elif entity == "projects":
        result = await db.execute(
            select(Project.status, func.count(Project.id))
            .where(Project.is_active == True)
            .group_by(Project.status)
        )
        data = {r[0] or "Unknown": r[1] for r in result.all()}
        charts.append({"id": "proj_status", "title": "Projects by Status", "type": "doughnut", "labels": list(data.keys()), "datasets": [{"label": "Projects", "data": list(data.values())}]})
        insights = generate_insights(data, "projects", "status")
        total_proj = (await db.execute(select(func.count(Project.id)).where(Project.is_active == True))).scalar() or 0
        kpis = [{"label": "Total Projects", "value": total_proj, "icon": "diagram-project", "color": "indigo"}]

    # ─── CONTROLS QUERIES ───
    elif entity == "controls":
        if group_by == "type" or group_by == "category" or group_by is None:
            result = await db.execute(
                select(Control.control_category, func.count(Control.id))
                .where(Control.is_active == True, Control.control_category.isnot(None))
                .group_by(Control.control_category)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "ctrl_cat", "title": "Controls by Category", "type": "doughnut", "labels": list(data.keys()), "datasets": [{"label": "Controls", "data": list(data.values())}]})
            insights = generate_insights(data, "controls", "category")

        if group_by == "frequency" or group_by is None:
            result = await db.execute(
                select(Control.frequency, func.count(Control.id))
                .where(Control.is_active == True, Control.frequency.isnot(None))
                .group_by(Control.frequency)
            )
            data = {r[0]: r[1] for r in result.all() if r[0]}
            charts.append({"id": "ctrl_freq", "title": "Controls by Frequency", "type": "bar", "labels": list(data.keys()), "datasets": [{"label": "Controls", "data": list(data.values())}]})
            if group_by == "frequency":
                insights = generate_insights(data, "controls", "frequency")

        total_ctrl = (await db.execute(select(func.count(Control.id)).where(Control.is_active == True))).scalar() or 0
        kpis = [{"label": "Total Controls", "value": total_ctrl, "icon": "shield-halved", "color": "indigo"}]

    # ─── MEC QUERIES ───
    elif entity == "mec":
        result = await db.execute(
            select(ActivityCentralRepository.region, func.count(ActivityCentralRepository.id))
            .where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.is_month_end == True, ActivityCentralRepository.region.isnot(None))
            .group_by(ActivityCentralRepository.region)
        )
        data = {r[0]: r[1] for r in result.all() if r[0]}
        charts.append({"id": "mec_region", "title": "Month-End Activities by Region", "type": "bar", "labels": list(data.keys()), "datasets": [{"label": "MEC Activities", "data": list(data.values())}]})
        insights = generate_insights(data, "MEC activities", "region")

        # MEC status breakdown
        result2 = await db.execute(
            select(ActivityCentralRepository.status, func.count(ActivityCentralRepository.id))
            .where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.is_month_end == True)
            .group_by(ActivityCentralRepository.status)
        )
        status_data = {r[0] or "Unknown": r[1] for r in result2.all()}
        charts.append({"id": "mec_status", "title": "MEC by Status", "type": "doughnut", "labels": list(status_data.keys()), "datasets": [{"label": "MEC", "data": list(status_data.values())}]})

        total_mec = (await db.execute(select(func.count(ActivityCentralRepository.id)).where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.is_month_end == True))).scalar() or 0
        critical_mec = (await db.execute(select(func.count(ActivityCentralRepository.id)).where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.is_month_end == True, ActivityCentralRepository.is_critical == True))).scalar() or 0
        kpis = [
            {"label": "MEC Total", "value": total_mec, "icon": "calendar-check", "color": "amber"},
            {"label": "MEC Critical", "value": critical_mec, "icon": "bolt", "color": "red"},
        ]

    # ─── OVERVIEW / SUMMARY ───
    elif entity == "overview":
        total_act = (await db.execute(select(func.count(ActivityCentralRepository.id)).where(ActivityCentralRepository.is_deleted == False))).scalar() or 0
        total_issues = (await db.execute(select(func.count(IssueLog.id)))).scalar() or 0
        open_issues = (await db.execute(select(func.count(IssueLog.id)).where(IssueLog.status == "Open"))).scalar() or 0
        total_wt = (await db.execute(select(func.count(WorkTransition.id)).where(WorkTransition.is_active == True))).scalar() or 0
        total_emp = (await db.execute(select(func.count(EmployeeModel.id)).where(EmployeeModel.is_active == True))).scalar() or 0
        total_sites = (await db.execute(select(func.count(Site.id)).where(Site.is_active == True))).scalar() or 0
        total_proj = (await db.execute(select(func.count(Project.id)).where(Project.is_active == True))).scalar() or 0
        total_ctrl = (await db.execute(select(func.count(Control.id)).where(Control.is_active == True))).scalar() or 0

        kpis = [
            {"label": "Activities", "value": total_act, "icon": "tasks", "color": "indigo"},
            {"label": "Issues", "value": total_issues, "icon": "exclamation-circle", "color": "pink"},
            {"label": "Open Issues", "value": open_issues, "icon": "circle-exclamation", "color": "red"},
            {"label": "Transitions", "value": total_wt, "icon": "right-left", "color": "cyan"},
            {"label": "Employees", "value": total_emp, "icon": "users", "color": "emerald"},
            {"label": "Sites", "value": total_sites, "icon": "building", "color": "blue"},
            {"label": "Projects", "value": total_proj, "icon": "diagram-project", "color": "amber"},
            {"label": "Controls", "value": total_ctrl, "icon": "shield-halved", "color": "purple"},
        ]

        # Region chart
        result = await db.execute(
            select(ActivityCentralRepository.region, func.count(ActivityCentralRepository.id))
            .where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.region.isnot(None))
            .group_by(ActivityCentralRepository.region)
        )
        data = {r[0]: r[1] for r in result.all() if r[0]}
        charts.append({"id": "overview_region", "title": "Activities by Region", "type": "bar", "labels": list(data.keys()), "datasets": [{"label": "Activities", "data": list(data.values())}]})

        # Issues by status
        result2 = await db.execute(
            select(IssueLog.status, func.count(IssueLog.id)).group_by(IssueLog.status)
        )
        idata = {r[0] or "Unknown": r[1] for r in result2.all()}
        charts.append({"id": "overview_issues", "title": "Issues by Status", "type": "doughnut", "labels": list(idata.keys()), "datasets": [{"label": "Issues", "data": list(idata.values())}]})

        insights = [
            f"Total operational footprint: {total_act:,} activities across {total_sites} sites",
            f"Issue resolution: {open_issues} open out of {total_issues} total ({(open_issues/total_issues*100):.1f}% open rate)" if total_issues > 0 else "No issues logged",
            f"Active workforce: {total_emp:,} employees managing {total_ctrl} controls",
        ]

    # ─── FALLBACK ───
    if not charts and not kpis:
        # Try a general activities overview as fallback
        total_act = (await db.execute(select(func.count(ActivityCentralRepository.id)).where(ActivityCentralRepository.is_deleted == False))).scalar() or 0
        result = await db.execute(
            select(ActivityCentralRepository.region, func.count(ActivityCentralRepository.id))
            .where(ActivityCentralRepository.is_deleted == False, ActivityCentralRepository.region.isnot(None))
            .group_by(ActivityCentralRepository.region)
        )
        data = {r[0]: r[1] for r in result.all() if r[0]}
        charts.append({"id": "fallback", "title": "Activities by Region", "type": "bar", "labels": list(data.keys()), "datasets": [{"label": "Activities", "data": list(data.values())}]})
        kpis = [{"label": "Total Activities", "value": total_act, "icon": "tasks", "color": "indigo"}]
        insights = ["Could not fully interpret your query. Showing activities overview.", "Try: 'activities by region', 'issues by severity', 'transitions by phase'"]

    # ─── TREND DATA (append if trend detected) ───
    trend_data = None
    if is_trend:
        # Generate monthly trend from request_date or created_at fields
        if entity == "issues":
            result = await db.execute(
                select(IssueLog.reported_date, IssueLog.status).order_by(IssueLog.reported_date)
            )
            all_issues = result.all()
            # Group by month
            monthly = {}
            for row in all_issues:
                if row[0]:
                    month_key = str(row[0])[:7]  # YYYY-MM
                    if month_key not in monthly:
                        monthly[month_key] = {"opened": 0, "closed": 0}
                    monthly[month_key]["opened"] += 1
                    if row[1] == "Closed":
                        monthly[month_key]["closed"] += 1
            if monthly:
                sorted_months = sorted(monthly.keys())[-6:]  # last 6 months
                trend_data = {
                    "title": "Issue Trend (Monthly)",
                    "labels": sorted_months,
                    "datasets": [
                        {"label": "Opened", "data": [monthly[m]["opened"] for m in sorted_months]},
                        {"label": "Closed", "data": [monthly[m]["closed"] for m in sorted_months]},
                    ],
                    "type": "line"
                }
                # Trend insights
                if len(sorted_months) >= 2:
                    current_month = monthly[sorted_months[-1]]["opened"]
                    prev_month = monthly[sorted_months[-2]]["opened"]
                    if prev_month > 0:
                        change_pct = ((current_month - prev_month) / prev_month) * 100
                        direction = "▲" if change_pct > 0 else "▼"
                        insights.append(f"Issues {direction} {abs(change_pct):.0f}% month-over-month ({prev_month} → {current_month})")
        elif entity in ["activities", None]:
            # Activities don't have timestamps easily, but show region comparison as "trend"
            pass

    return {
        "success": True,
        "data": {
            "charts": charts,
            "kpis": kpis,
            "insights": insights,
            "trend": trend_data,
            "query_interpreted": {
                "entity": entity,
                "group_by": group_by,
                "is_trend": is_trend,
                "is_comparison": is_comparison,
                "top_n": top_n,
            },
            "prompt": prompt,
        }
    }


# System endpoints - Health check and metrics
@app.get("/api/health", tags=["System"])
async def health_check():
    """System health check"""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV
    }


@app.get("/api/metrics", tags=["System"])
async def metrics():
    """Application metrics"""
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        # Add more metrics as needed
    }


# Mount static files and frontend - AFTER API routes
frontend_path = Path(__file__).parent.parent.parent / "frontend"
static_path = frontend_path / "static"

# Mount specific directories
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

# Mount CSS and JS directories if they exist in frontend root
css_path = frontend_path / "css"
if css_path.exists():
    app.mount("/css", StaticFiles(directory=str(css_path)), name="css")

js_path = frontend_path / "js"
if js_path.exists():
    app.mount("/js", StaticFiles(directory=str(js_path)), name="js")

assets_path = frontend_path / "assets"
if assets_path.exists():
    app.mount("/assets", StaticFiles(directory=str(assets_path)), name="assets")

# Define explicit routes for HTML pages
@app.get("/", include_in_schema=False)
async def index():
    """Serve index.html"""
    return FileResponse(frontend_path / "index.html")

@app.get("/login", include_in_schema=False)
@app.get("/login.html", include_in_schema=False)
async def login_page():
    """Serve login page"""
    return FileResponse(frontend_path / "login.html")

@app.get("/dashboard", include_in_schema=False)
@app.get("/dashboard.html", include_in_schema=False)
async def dashboard():
    """Serve dashboard page"""
    return FileResponse(frontend_path / "dashboard.html")

@app.get("/activities", include_in_schema=False)
@app.get("/activities.html", include_in_schema=False)
async def activities_page():
    """Serve activities page"""
    return FileResponse(frontend_path / "activities.html")

@app.get("/master-data", include_in_schema=False)
@app.get("/master-data.html", include_in_schema=False)
async def master_data_page():
    """Serve master data management page"""
    return FileResponse(frontend_path / "master-data.html")

@app.get("/issues", include_in_schema=False)
@app.get("/issues.html", include_in_schema=False)
async def issues_page():
    """Serve issues page"""
    return FileResponse(frontend_path / "issues.html")

@app.get("/work-transitions", include_in_schema=False)
@app.get("/work-transitions.html", include_in_schema=False)
async def work_transitions_page():
    """Serve work transitions page"""
    return FileResponse(frontend_path / "work-transitions.html")

@app.get("/mec", include_in_schema=False)
@app.get("/mec.html", include_in_schema=False)
async def mec_page():
    """Serve month end checklist page"""
    return FileResponse(frontend_path / "mec.html")

@app.get("/requests", include_in_schema=False)
@app.get("/requests.html", include_in_schema=False)
async def requests_page():
    """Serve requests page"""
    return FileResponse(frontend_path / "requests.html")

@app.get("/reports", include_in_schema=False)
@app.get("/reports.html", include_in_schema=False)
async def reports_page():
    """Serve reports page"""
    return FileResponse(frontend_path / "reports.html")

@app.get("/admin", include_in_schema=False)
@app.get("/admin.html", include_in_schema=False)
async def admin_page():
    """Serve admin operations page"""
    return FileResponse(frontend_path / "admin.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.RELOAD,
        log_level=settings.LOG_LEVEL.lower()
    )

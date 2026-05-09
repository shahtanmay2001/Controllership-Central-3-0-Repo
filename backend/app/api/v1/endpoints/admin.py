"""
Admin & Operations API
Unified endpoint replacing all 55 Power Automate flows:
  - Entity CRUD (Add/Edit Employee, Site, Project, Control)
  - Bulk Upload/Edit (Mass operations via CSV)
  - Record Update Requests (CR, WT, Employee, Site, Project, Control RUR processing)
  - Activity Operations (MEC toggle, Transition scope, copy between tables)
  - General Support Requests
"""
import csv
import io
import json
import logging
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy import select, func, or_, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.activity import ActivityCentralRepository
from app.models.employee import Employee
from app.models.site import Site
from app.models.work_transition import WorkTransition
from app.models.issue import IssueLog
from app.models.support import (
    Project, Control, Team, Role, GeneralRequest,
    MonthEndChecklist, MonthEndChecklistStatus,
    AuditLog, ActivityNote,
)
from app.models.request import (
    CentralRepositoryUpdateRequest,
    WorkTransitionUpdateRequest,
    EmployeeUpdateRequest,
    SiteUpdateRequest,
    ProjectUpdateRequest,
    ControlUpdateRequest,
)
from app.utils.column_mapper import (
    map_csv_row_to_db_fields,
    validate_csv_headers,
    validate_choice_value,
    get_choice_values,
    CHOICE_FIELDS,
)

logger = logging.getLogger(__name__)
router = APIRouter()


# ============================================================
# HELPER: Audit logging
# ============================================================
async def log_audit(db: AsyncSession, table: str, record_id: int,
                    action: str, user_email: str,
                    old_values: dict = None, new_values: dict = None,
                    changed_fields: str = None):
    """Write an entry to the audit log (mirrors Power Automate's implicit SP versioning)."""
    entry = AuditLog(
        table_name=table,
        record_id=record_id,
        action=action,
        old_values=json.dumps(old_values) if old_values else None,
        new_values=json.dumps(new_values) if new_values else None,
        changed_fields=changed_fields,
        user_email=user_email,
    )
    db.add(entry)


def _gen_request_number(prefix: str) -> str:
    return f"{prefix}-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"


# ============================================================
# HELPER: File storage for uploads
# ============================================================
UPLOADS_DIR = Path(__file__).parent.parent.parent.parent.parent / "uploads"


def _save_uploaded_file(content: bytes, original_filename: str, request_number: str, entity: str) -> str:
    """
    Save uploaded file to uploads directory with organized structure.
    Returns the relative path to the saved file.
    """
    # Create subdirectory structure: uploads/{entity}/{YYYY-MM}/
    date_folder = datetime.utcnow().strftime("%Y-%m")
    entity_folder = UPLOADS_DIR / entity / date_folder
    entity_folder.mkdir(parents=True, exist_ok=True)
    
    # Generate unique filename: {request_number}_{original_filename}
    safe_filename = "".join(c for c in original_filename if c.isalnum() or c in "._-")
    filename = f"{request_number}_{safe_filename}"
    filepath = entity_folder / filename
    
    # Write file
    with open(filepath, "wb") as f:
        f.write(content)
    
    # Return relative path from uploads root
    return str(filepath.relative_to(UPLOADS_DIR))


# ============================================================
# 1. EMPLOYEE CRUD  (replaces AOAddNewUser, AOEditUser flows)
# ============================================================
@router.post("/employees", tags=["Admin - Employees"])
async def create_employee(
    employee_number: str = Form(...),
    employee_name: str = Form(...),
    employee_email: str = Form(...),
    user_type: str = Form("User"),
    location: str = Form(None),
    manager_email: str = Form(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a single employee (replaces AOAddNewUser flow)."""
    existing = await db.execute(
        select(Employee).where(
            or_(Employee.employee_number == employee_number,
                Employee.employee_email == employee_email)
        )
    )
    if existing.scalars().first():
        raise HTTPException(400, "Employee with this number or email already exists")

    emp = Employee(
        employee_number=employee_number,
        employee_name=employee_name,
        employee_email=employee_email,
        user_type=user_type,
        location=location,
        manager_email=manager_email,
        is_active=True,
    )
    db.add(emp)
    await db.flush()
    await log_audit(db, "employees", emp.id, "CREATE",
                    current_user.employee_email, new_values=emp.to_dict())
    await db.commit()
    return {"success": True, "data": emp.to_dict(), "message": "Employee created"}


@router.put("/employees/{employee_id}", tags=["Admin - Employees"])
async def update_employee(
    employee_id: int,
    employee_name: str = Form(None),
    employee_email: str = Form(None),
    user_type: str = Form(None),
    location: str = Form(None),
    manager_email: str = Form(None),
    is_active: bool = Form(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a single employee (replaces AOEditUser flow)."""
    result = await db.execute(select(Employee).where(Employee.id == employee_id))
    emp = result.scalars().first()
    if not emp:
        raise HTTPException(404, "Employee not found")
    old = emp.to_dict()
    changed = []
    for field, val in [("employee_name", employee_name), ("employee_email", employee_email),
                       ("user_type", user_type), ("location", location),
                       ("manager_email", manager_email), ("is_active", is_active)]:
        if val is not None:
            setattr(emp, field, val)
            changed.append(field)
    await log_audit(db, "employees", emp.id, "UPDATE",
                    current_user.employee_email, old, emp.to_dict(), ",".join(changed))
    await db.commit()
    return {"success": True, "data": emp.to_dict(), "message": "Employee updated"}


@router.delete("/employees/{employee_id}", tags=["Admin - Employees"])
async def deactivate_employee(
    employee_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Deactivate employee (replaces offboard flows)."""
    result = await db.execute(select(Employee).where(Employee.id == employee_id))
    emp = result.scalars().first()
    if not emp:
        raise HTTPException(404, "Employee not found")
    emp.is_active = False
    await log_audit(db, "employees", emp.id, "DELETE",
                    current_user.employee_email, old_values={"is_active": True})
    await db.commit()
    return {"success": True, "message": "Employee deactivated"}


# ============================================================
# 2. SITE CRUD  (replaces AOAddSite, AOEditSite flows)
# ============================================================
@router.post("/sites", tags=["Admin - Sites"])
async def create_site(
    site_code: str = Form(...),
    site_name: str = Form(...),
    site: str = Form(None),
    sector: str = Form(None),
    segment: str = Form(None),
    division: str = Form(None),
    region: str = Form(None),
    zone: str = Form(None),
    country: str = Form(None),
    location: str = Form(None),
    controller_id: str = Form(None),
    controller_name: str = Form(None),
    site_controller_email: str = Form(None),
    tm_email: str = Form(None),
    pm_email: str = Form(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a single site (replaces AOAddSite flow)."""
    existing = await db.execute(select(Site).where(Site.site_code == site_code))
    if existing.scalars().first():
        raise HTTPException(400, "Site code already exists")
    new_site = Site(
        site_code=site_code, site_name=site_name, site=site,
        sector=sector, segment=segment, division=division,
        region=region, zone=zone, country=country, location=location,
        controller_id=controller_id, controller_name=controller_name,
        site_controller_email=site_controller_email,
        tm_email=tm_email, pm_email=pm_email, is_active=True,
    )
    db.add(new_site)
    await db.flush()
    await log_audit(db, "sites", new_site.id, "CREATE",
                    current_user.employee_email, new_values=new_site.to_dict())
    await db.commit()
    return {"success": True, "data": new_site.to_dict(), "message": "Site created"}


@router.put("/sites/{site_id}", tags=["Admin - Sites"])
async def update_site(
    site_id: int,
    site_name: str = Form(None),
    site: str = Form(None),
    sector: str = Form(None),
    segment: str = Form(None),
    division: str = Form(None),
    region: str = Form(None),
    zone: str = Form(None),
    country: str = Form(None),
    location: str = Form(None),
    controller_id: str = Form(None),
    controller_name: str = Form(None),
    site_controller_email: str = Form(None),
    tm_email: str = Form(None),
    pm_email: str = Form(None),
    is_active: bool = Form(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a single site (replaces AOEditSite flow)."""
    result = await db.execute(select(Site).where(Site.id == site_id))
    site_obj = result.scalars().first()
    if not site_obj:
        raise HTTPException(404, "Site not found")
    old = site_obj.to_dict()
    changed = []
    for field, val in [("site_name", site_name), ("site", site), ("sector", sector),
                       ("segment", segment), ("division", division), ("region", region),
                       ("zone", zone), ("country", country), ("location", location),
                       ("controller_id", controller_id), ("controller_name", controller_name),
                       ("site_controller_email", site_controller_email),
                       ("tm_email", tm_email), ("pm_email", pm_email), ("is_active", is_active)]:
        if val is not None:
            setattr(site_obj, field, val)
            changed.append(field)
    await log_audit(db, "sites", site_obj.id, "UPDATE",
                    current_user.employee_email, old, site_obj.to_dict(), ",".join(changed))
    await db.commit()
    return {"success": True, "data": site_obj.to_dict(), "message": "Site updated"}


@router.delete("/sites/{site_id}", tags=["Admin - Sites"])
async def deactivate_site(
    site_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Deactivate site (replaces offboard flows)."""
    result = await db.execute(select(Site).where(Site.id == site_id))
    site = result.scalars().first()
    if not site:
        raise HTTPException(404, "Site not found")
    site.is_active = False
    await log_audit(db, "sites", site.id, "DELETE", current_user.employee_email)
    await db.commit()
    return {"success": True, "message": "Site deactivated"}


# ============================================================
# 3. PROJECT CRUD  (replaces AOAddProject, AOEditProject flows)
# ============================================================
@router.get("/projects", tags=["Admin - Projects"])
async def list_projects(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = Query(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all projects with optional search filter."""
    query = select(Project)
    
    if search:
        search_filter = or_(
            Project.project_name.ilike(f"%{search}%"),
            Project.project_code.ilike(f"%{search}%"),
        )
        query = query.where(search_filter)
    
    # Count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    # Paginate
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size).order_by(Project.project_name)
    
    result = await db.execute(query)
    projects = result.scalars().all()
    
    items = [p.to_dict() if hasattr(p, 'to_dict') else {
        "id": p.id,
        "project_code": p.project_code,
        "project_name": p.project_name,
        "project_type": p.project_type,
        "project_manager_email": p.project_manager_email,
        "project_manager_id": getattr(p, 'project_manager_id', None),
        "transition_manager": getattr(p, 'transition_manager', None),
        "transition_manager_id": getattr(p, 'transition_manager_id', None),
        "project_location": getattr(p, 'project_location', None),
        "start_date": p.start_date,
        "target_end_date": p.target_end_date,
        "status": p.status,
    } for p in projects]
    
    return {
        "success": True,
        "data": {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    }


@router.post("/projects", tags=["Admin - Projects"])
async def create_project(
    project_code: str = Form(...),
    project_name: str = Form(...),
    project_description: str = Form(None),
    project_type: str = Form(None),
    project_manager_email: str = Form(None),
    project_manager_id: str = Form(None),
    transition_manager: str = Form(None),
    transition_manager_id: str = Form(None),
    project_location: str = Form(None),
    status: str = Form("Active"),
    start_date: str = Form(None),
    target_end_date: str = Form(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a project (replaces AOAddProject flow)."""
    existing = await db.execute(select(Project).where(Project.project_code == project_code))
    if existing.scalars().first():
        raise HTTPException(400, "Project code already exists")
    proj = Project(
        project_code=project_code, project_name=project_name,
        project_description=project_description, project_type=project_type,
        project_manager_email=project_manager_email,
        project_manager_id=project_manager_id,
        transition_manager=transition_manager,
        transition_manager_id=transition_manager_id,
        project_location=project_location,
        status=status, is_active=True,
    )
    if start_date:
        proj.start_date = start_date
    if target_end_date:
        proj.target_end_date = target_end_date
    db.add(proj)
    await db.flush()
    await log_audit(db, "projects", proj.id, "CREATE", current_user.employee_email)
    await db.commit()
    return {"success": True, "data": {"id": proj.id, "project_code": proj.project_code,
            "project_name": proj.project_name, "status": proj.status}, "message": "Project created"}


@router.put("/projects/{project_id}", tags=["Admin - Projects"])
async def update_project(
    project_id: int,
    project_name: str = Form(None),
    project_description: str = Form(None),
    project_type: str = Form(None),
    project_manager_email: str = Form(None),
    project_manager_id: str = Form(None),
    transition_manager: str = Form(None),
    transition_manager_id: str = Form(None),
    project_location: str = Form(None),
    status: str = Form(None),
    is_active: bool = Form(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a project (replaces AOEditProject flow)."""
    result = await db.execute(select(Project).where(Project.id == project_id))
    proj = result.scalars().first()
    if not proj:
        raise HTTPException(404, "Project not found")
    for field, val in [("project_name", project_name), ("project_description", project_description),
                       ("project_type", project_type), ("project_manager_email", project_manager_email),
                       ("project_manager_id", project_manager_id),
                       ("transition_manager", transition_manager),
                       ("transition_manager_id", transition_manager_id),
                       ("project_location", project_location),
                       ("status", status), ("is_active", is_active)]:
        if val is not None:
            setattr(proj, field, val)
    await log_audit(db, "projects", proj.id, "UPDATE", current_user.employee_email)
    await db.commit()
    return {"success": True, "message": "Project updated"}


@router.delete("/projects/{project_id}", tags=["Admin - Projects"])
async def deactivate_project(
    project_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Project).where(Project.id == project_id))
    proj = result.scalars().first()
    if not proj:
        raise HTTPException(404, "Project not found")
    proj.is_active = False
    proj.status = "Inactive"
    await log_audit(db, "projects", proj.id, "DELETE", current_user.employee_email)
    await db.commit()
    return {"success": True, "message": "Project deactivated"}


# ============================================================
# 4. CONTROL CRUD  (replaces AOAddControl, AOEditControl flows)
# ============================================================
@router.get("/controls", tags=["Admin - Controls"])
async def list_controls(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = Query(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all controls with optional search filter."""
    query = select(Control)
    
    if search:
        search_filter = or_(
            Control.control_name.ilike(f"%{search}%"),
            Control.control_number.ilike(f"%{search}%"),
            Control.control_type.ilike(f"%{search}%"),
        )
        query = query.where(search_filter)
    
    # Count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    # Paginate
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size).order_by(Control.control_name)
    
    result = await db.execute(query)
    controls = result.scalars().all()
    
    items = [{
        "id": c.id,
        "control_number": c.control_number,
        "control_name": c.control_name,
        "control_description": c.control_description,
        "process": c.process,
        "control_type": c.control_type,
        "control_category": c.control_category,
        "frequency": c.frequency,
        "north_star_ownership": c.north_star_ownership,
        "arcs_related": c.arcs_related,
        "control_owner_email": c.control_owner_email,
        "is_sox_control": c.is_sox_control,
        "is_key_control": c.is_key_control,
        "status": c.status,
        "is_active": c.is_active,
    } for c in controls]
    
    return {
        "success": True,
        "data": {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    }


@router.post("/controls", tags=["Admin - Controls"])
async def create_control(
    control_number: str = Form(...),
    control_name: str = Form(...),
    control_description: str = Form(None),
    process: str = Form(None),
    control_type: str = Form(None),
    control_category: str = Form(None),
    frequency: str = Form(None),
    north_star_ownership: str = Form(None),
    arcs_related: str = Form(None),
    control_owner_email: str = Form(None),
    is_sox_control: bool = Form(False),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a control (replaces AOAddControl flow)."""
    existing = await db.execute(select(Control).where(Control.control_number == control_number))
    if existing.scalars().first():
        raise HTTPException(400, "Control number already exists")
    ctrl = Control(
        control_number=control_number, control_name=control_name,
        control_description=control_description, process=process,
        control_type=control_type, control_category=control_category,
        frequency=frequency, north_star_ownership=north_star_ownership,
        arcs_related=arcs_related, control_owner_email=control_owner_email,
        is_sox_control=is_sox_control, is_active=True,
    )
    db.add(ctrl)
    await db.flush()
    await log_audit(db, "controls", ctrl.id, "CREATE", current_user.employee_email)
    await db.commit()
    return {"success": True, "data": {"id": ctrl.id, "control_number": ctrl.control_number,
            "control_name": ctrl.control_name}, "message": "Control created"}


@router.put("/controls/{control_id}", tags=["Admin - Controls"])
async def update_control(
    control_id: int,
    control_name: str = Form(None),
    control_description: str = Form(None),
    process: str = Form(None),
    control_type: str = Form(None),
    control_category: str = Form(None),
    frequency: str = Form(None),
    north_star_ownership: str = Form(None),
    arcs_related: str = Form(None),
    control_owner_email: str = Form(None),
    is_sox_control: bool = Form(None),
    is_active: bool = Form(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a control (replaces AOEditControl flow)."""
    result = await db.execute(select(Control).where(Control.id == control_id))
    ctrl = result.scalars().first()
    if not ctrl:
        raise HTTPException(404, "Control not found")
    for field, val in [("control_name", control_name), ("control_description", control_description),
                       ("process", process), ("control_type", control_type),
                       ("control_category", control_category),
                       ("frequency", frequency), ("north_star_ownership", north_star_ownership),
                       ("arcs_related", arcs_related), ("control_owner_email", control_owner_email),
                       ("is_sox_control", is_sox_control), ("is_active", is_active)]:
        if val is not None:
            setattr(ctrl, field, val)
    await log_audit(db, "controls", ctrl.id, "UPDATE", current_user.employee_email)
    await db.commit()
    return {"success": True, "message": "Control updated"}


@router.delete("/controls/{control_id}", tags=["Admin - Controls"])
async def deactivate_control(
    control_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Control).where(Control.id == control_id))
    ctrl = result.scalars().first()
    if not ctrl:
        raise HTTPException(404, "Control not found")
    ctrl.is_active = False
    await log_audit(db, "controls", ctrl.id, "DELETE", current_user.employee_email)
    await db.commit()
    return {"success": True, "message": "Control deactivated"}


# ============================================================
# 5. BULK UPLOAD / EDIT  (replaces 8 AOMassive* flows)
# ============================================================
@router.post("/bulk/{entity}", tags=["Admin - Bulk Operations"])
async def bulk_upload(
    entity: str,
    operation: str = Form("create"),  # "create" or "update"
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Bulk create/update entities from CSV upload.
    Replaces: AOMassiveUserUpload, AOMassiveUserEdit, AOMassiveSiteUpload,
              AOMassiveSiteEdit, AOMassiveProjectUpload, AOMassiveProjectEdit,
              AOMassiveControlUpload, AOMassiveControlEdit
    
    Accepts CSV with headers matching entity fields.
    """
    if entity not in ("employees", "sites", "projects", "controls"):
        raise HTTPException(400, f"Unknown entity: {entity}")

    content = await file.read()
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = content.decode("latin-1")

    reader = csv.DictReader(io.StringIO(text))
    rows = list(reader)
    if not rows:
        raise HTTPException(400, "CSV file is empty")

    created = 0
    updated = 0
    errors = []
    user_email = current_user.employee_email

    for idx, row in enumerate(rows, start=2):
        try:
            row = {k.strip(): (v.strip() if v else None) for k, v in row.items() if k}
            if entity == "employees":
                await _bulk_employee(db, row, operation, user_email)
            elif entity == "sites":
                await _bulk_site(db, row, operation, user_email)
            elif entity == "projects":
                await _bulk_project(db, row, operation, user_email)
            elif entity == "controls":
                await _bulk_control(db, row, operation, user_email)

            if operation == "create":
                created += 1
            else:
                updated += 1
        except Exception as e:
            errors.append({"row": idx, "error": str(e)})

    await db.commit()
    return {
        "success": True,
        "data": {
            "total_rows": len(rows),
            "created": created,
            "updated": updated,
            "errors": errors[:50],
        },
        "message": f"Bulk {operation} completed: {created + updated} succeeded, {len(errors)} failed"
    }


async def _bulk_employee(db, row, operation, user_email):
    emp_num = row.get("employee_number") or row.get("EmployeeNumber") or row.get("ID")
    emp_name = row.get("employee_name") or row.get("EmployeeName") or row.get("Name")
    emp_email = row.get("employee_email") or row.get("EmployeeEmail") or row.get("Email")

    if operation == "update":
        result = await db.execute(select(Employee).where(Employee.employee_number == emp_num))
        emp = result.scalars().first()
        if not emp:
            raise ValueError(f"Employee {emp_num} not found")
        if emp_name:
            emp.employee_name = emp_name
        if emp_email:
            emp.employee_email = emp_email
        for k in ("user_type", "location", "manager_email"):
            v = row.get(k) or row.get(k.replace("_", "").title())
            if v:
                setattr(emp, k, v)
    else:
        if not emp_num or not emp_name:
            raise ValueError("employee_number and employee_name are required")
        emp = Employee(
            employee_number=emp_num, employee_name=emp_name,
            employee_email=emp_email or f"{emp_num}@placeholder.com",
            user_type=row.get("user_type") or "User",
            location=row.get("location"),
            manager_email=row.get("manager_email"),
            is_active=True,
        )
        db.add(emp)


async def _bulk_site(db, row, operation, user_email):
    code = row.get("site_code") or row.get("SiteCode") or row.get("EntityID") or row.get("Entity ID")
    name = row.get("site_name") or row.get("SiteName") or row.get("Site Name") or row.get("Title")

    if operation == "update":
        result = await db.execute(select(Site).where(Site.site_code == code))
        site = result.scalars().first()
        if not site:
            raise ValueError(f"Site {code} not found")
        for k in ("site_name", "site", "sector", "segment", "division", "region",
                   "zone", "country", "location", "controller_id", "controller_name",
                   "site_controller_email", "tm_email", "pm_email"):
            v = row.get(k) or row.get(k.replace("_", "").title())
            if v:
                setattr(site, k, v)
    else:
        if not code or not name:
            raise ValueError("site_code and site_name are required")
        site = Site(
            site_code=code, site_name=name,
            site=row.get("site") or row.get("Site"),
            sector=row.get("sector") or row.get("Sector"),
            segment=row.get("segment") or row.get("Segment"),
            division=row.get("division") or row.get("Division"),
            region=row.get("region") or row.get("Region"),
            zone=row.get("zone") or row.get("Zone"),
            country=row.get("country") or row.get("Country"),
            location=row.get("location"),
            controller_id=row.get("controller_id") or row.get("Controller ID"),
            controller_name=row.get("controller_name") or row.get("Controller Name"),
            site_controller_email=row.get("site_controller_email") or row.get("Controller Email"),
            tm_email=row.get("tm_email"), pm_email=row.get("pm_email"),
            is_active=True,
        )
        db.add(site)


async def _bulk_project(db, row, operation, user_email):
    code = row.get("project_code") or row.get("ProjectCode")
    name = row.get("project_name") or row.get("ProjectName") or row.get("Project Name") or row.get("Title")

    if operation == "update":
        result = await db.execute(select(Project).where(Project.project_code == code))
        proj = result.scalars().first()
        if not proj:
            raise ValueError(f"Project {code} not found")
        for k in ("project_name", "project_description", "project_type",
                   "project_manager_email", "project_manager_id",
                   "transition_manager", "transition_manager_id",
                   "project_location", "status"):
            v = row.get(k)
            if v:
                setattr(proj, k, v)
    else:
        if not code or not name:
            raise ValueError("project_code and project_name are required")
        proj = Project(
            project_code=code, project_name=name,
            project_description=row.get("project_description"),
            project_type=row.get("project_type"),
            project_manager_email=row.get("project_manager_email") or row.get("Project Manager"),
            project_manager_id=row.get("project_manager_id") or row.get("Project Manager ID"),
            transition_manager=row.get("transition_manager") or row.get("Transition Manager"),
            transition_manager_id=row.get("transition_manager_id") or row.get("Transition Manager ID"),
            project_location=row.get("project_location") or row.get("Project Location"),
            status=row.get("status", "Active"), is_active=True,
        )
        db.add(proj)


async def _bulk_control(db, row, operation, user_email):
    num = row.get("control_number") or row.get("ControlNumber")
    name = row.get("control_name") or row.get("ControlName") or row.get("Control Name") or row.get("Title")

    if operation == "update":
        result = await db.execute(select(Control).where(Control.control_number == num))
        ctrl = result.scalars().first()
        if not ctrl:
            raise ValueError(f"Control {num} not found")
        for k in ("control_name", "control_description", "process", "control_type",
                   "control_category", "frequency", "north_star_ownership",
                   "arcs_related", "control_owner_email"):
            v = row.get(k)
            if v:
                setattr(ctrl, k, v)
    else:
        if not num or not name:
            raise ValueError("control_number and control_name are required")
        ctrl = Control(
            control_number=num, control_name=name,
            control_description=row.get("control_description") or row.get("Control Description"),
            process=row.get("process") or row.get("Process"),
            control_type=row.get("control_type"),
            control_category=row.get("control_category"),
            frequency=row.get("frequency") or row.get("Frequency"),
            north_star_ownership=row.get("north_star_ownership") or row.get("North Star Ownership"),
            arcs_related=row.get("arcs_related") or row.get("ARCS Related"),
            control_owner_email=row.get("control_owner_email"),
            is_active=True,
        )
        db.add(ctrl)


# ============================================================
# 6. RECORD UPDATE REQUESTS - Create & Process
# (replaces all 30 CRRUR + Entity RUR flows)
# ============================================================

@router.get("/update-requests/config", tags=["Admin - Update Requests"])
async def get_rur_configuration():
    """
    Get the Record Update Request configuration including:
    - Entity types and their request categories
    - Accepted column names for CSV uploads
    - Valid choice values for dropdown fields
    
    This endpoint provides all the metadata needed for the frontend
    to build dynamic forms and validate CSV uploads.
    """
    from app.utils.column_mapper import ENTITY_ALIAS_MAPS, CHOICE_FIELDS
    
    config = {}
    for entity, alias_map in ENTITY_ALIAS_MAPS.items():
        entity_config = {
            "fields": {},
            "choiceFields": CHOICE_FIELDS.get(entity, {}),
        }
        for db_field, aliases in alias_map.items():
            entity_config["fields"][db_field] = {
                "dbField": db_field,
                "displayName": aliases[1] if len(aliases) > 1 else db_field,
                "acceptedNames": aliases,
            }
        config[entity] = entity_config
    
    return {
        "success": True,
        "data": config,
        "message": "RUR configuration loaded"
    }


# Map of all TypeOfRequest values from the Power Automate CRRUR flows to target fields
# Keys MUST match the exact TypeOfRequest values used in the original SP list
CRRUR_FIELD_MAP = {
    # Location-related flows
    "Activity Location": ["activity_location"],
    "Region": ["region"],
    "Segment": ["segment"],
    "Site ID": ["site_code", "site_name"],
    # Ownership flows
    "CRM": ["crm_id", "crm_name"],
    "Current Owner": ["first_owner", "first_owner_email", "employee_id"],
    "Responsible": ["responsible_id", "responsible_name"],
    "Current Team": ["current_team_owner"],
    # Month End flows
    "In Month End Check List": ["is_month_end"],
    # Sequence
    "Sequential Number": ["sequential_number"],
    # Process/Subprocess flows
    "Process and Subprocess": ["activity_type", "sub_activity"],
    "Process": ["activity_type"],
    "Subprocess": ["sub_activity"],
    # SOP flows
    "SOP Exist": ["sop_exist"],
    "SOP Link": ["sop_link"],
    # Classification flows
    "North Star": ["north_star"],
    "WorkDay KPI": ["workday_kpi", "time_kpi", "week", "total_estimated_time", "est_time"],
    "Control": ["control_id"],
    "Update Fin Category": ["fin_statement_category", "gfa_fsc"],
    # Transition scope
    "In Work Transition": ["in_transition_scope"],
    # New activities (handled separately in _process_cr_rur)
    "New Activities": [],
    # Offboard (handled separately in _process_cr_rur)
    "OffboardActivities": ["status", "is_deleted"],
}


@router.post("/update-requests/create", tags=["Admin - Update Requests"])
async def create_update_request(
    target_entity: str = Form(...),
    request_type: str = Form(...),
    reason: str = Form(...),
    requested_by: str = Form(None),
    requested_by_email: str = Form(None),
    file: UploadFile = File(None),
    changes_json: str = Form(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create an update request and optionally auto-process it.
    Replaces all 30 CRRUR + Entity RUR auto-triggered flows.

    target_entity: central-repository, work-transition, employee, site, project, control
    request_type: one of the TypeOfRequest values or 'general'
    file: optional CSV with rows to update
    changes_json: optional JSON string for single-item changes
    """
    requester = requested_by or current_user.employee_name
    requester_email = requested_by_email or current_user.employee_email
    req_num = _gen_request_number(target_entity[:2].upper() + "R")

    model_map = {
        "central-repository": CentralRepositoryUpdateRequest,
        "work-transition": WorkTransitionUpdateRequest,
        "employee": EmployeeUpdateRequest,
        "site": SiteUpdateRequest,
        "project": ProjectUpdateRequest,
        "control": ControlUpdateRequest,
    }
    model = model_map.get(target_entity)
    if not model:
        raise HTTPException(400, f"Unknown target entity: {target_entity}")

    changes = None
    if changes_json:
        try:
            changes = json.loads(changes_json)
        except json.JSONDecodeError:
            raise HTTPException(400, "Invalid changes_json format")

    # Parse CSV if provided
    csv_rows = []
    file_content = None
    uploaded_file_path = None
    
    if file:
        file_content = await file.read()
        try:
            text = file_content.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = file_content.decode("latin-1")
        reader = csv.DictReader(io.StringIO(text))
        # Parse raw rows first
        raw_rows = [{k.strip(): v.strip() if v else None for k, v in r.items() if k}
                    for r in reader]
        # Map CSV column names to database field names using the column mapper
        csv_rows = [map_csv_row_to_db_fields(target_entity, row) for row in raw_rows]
        
        # Save uploaded file for audit trail
        uploaded_file_path = _save_uploaded_file(
            file_content, 
            file.filename or "upload.csv", 
            req_num, 
            target_entity
        )

    req = model(
        request_number=req_num,
        request_type=request_type,
        reason_for_change=reason,
        requested_by=requester,
        requested_by_email=requester_email,
        request_date=datetime.utcnow(),
        status="Processing",
        requested_changes=changes or {"csv_rows": len(csv_rows)},
        uploaded_file_path=uploaded_file_path,
    )
    db.add(req)
    await db.flush()

    # Auto-process the request (replaces the SP polling → flow trigger pattern)
    result_summary = await _process_update_request(
        db, target_entity, request_type, csv_rows, changes, requester_email
    )

    req.status = "Implemented" if not result_summary.get("errors") else "Partial"
    req.implemented_by = requester_email if hasattr(req, "implemented_by") else None
    if hasattr(req, "implemented_at"):
        req.implemented_at = datetime.utcnow()

    await db.commit()
    return {
        "success": True,
        "data": {
            "request_number": req_num,
            "status": req.status,
            "processing_result": result_summary,
        },
        "message": f"Update request {req_num} created and processed"
    }


async def _process_update_request(db, entity, rtype, csv_rows, changes, user_email):
    """
    Process update requests by applying changes to target tables.
    This replaces the core logic of all 30 CRRUR + Entity RUR Power Automate flows.
    """
    processed = 0
    errors = []

    if entity == "central-repository":
        return await _process_cr_rur(db, rtype, csv_rows, changes, user_email)
    elif entity == "work-transition":
        return await _process_wt_rur(db, rtype, csv_rows, changes, user_email)
    elif entity == "employee":
        return await _process_entity_rur(db, Employee, "employee_number", csv_rows, changes, user_email)
    elif entity == "site":
        return await _process_entity_rur(db, Site, "site_code", csv_rows, changes, user_email)
    elif entity == "project":
        return await _process_entity_rur(db, Project, "project_code", csv_rows, changes, user_email)
    elif entity == "control":
        return await _process_entity_rur(db, Control, "control_number", csv_rows, changes, user_email)

    return {"processed": processed, "errors": errors}


async def _process_cr_rur(db, rtype, csv_rows, changes, user_email):
    """
    Process Central Repository Record Update Request.
    Replicates the 11 CRRUR flow patterns:
    - Read CSV rows
    - For each row, find matching activity by line_number
    - Update the specific fields based on TypeOfRequest
    - For 'NewActivitiesUpload', create new activities
    """
    processed = 0
    errors = []

    if rtype == "NewActivitiesUpload":
        # CRRURNewActivitiesUpload: Create new activity records
        for idx, row in enumerate(csv_rows, 2):
            try:
                activity = ActivityCentralRepository(
                    line_number=row.get("line_number") or row.get("ID") or f"NEW-{uuid.uuid4().hex[:8]}",
                    activity_type=row.get("activity_type") or row.get("Process") or "TBD",
                    sub_activity=row.get("sub_activity") or row.get("SubProcess"),
                    activity_description=row.get("activity_description") or row.get("ActivityDetails"),
                    site_code=row.get("site_code") or row.get("EntityID") or "UNKNOWN",
                    site_name=row.get("site_name") or row.get("Site"),
                    region=row.get("region") or "North America",
                    segment=row.get("segment"),
                    frequency=row.get("frequency") or row.get("Frequency"),
                    first_owner=row.get("first_owner") or row.get("ActivityCurrentOwner"),
                    first_owner_email=row.get("first_owner_email") or row.get("ActivityOwnerEmail"),
                    status="Active",
                    is_month_end=str(row.get("is_month_end", "")).lower() in ("true", "yes", "1"),
                    is_deleted=False,
                    created_by=user_email,
                )
                db.add(activity)
                await db.flush()  # Get the ID for audit log
                
                # Log audit entry for new activity creation
                await log_audit(
                    db,
                    "activities_central_repository",
                    activity.id,
                    "CREATE",
                    user_email,
                    new_values={
                        "line_number": activity.line_number,
                        "activity_type": activity.activity_type,
                        "site_code": activity.site_code,
                        "region": activity.region,
                    }
                )
                processed += 1
            except Exception as e:
                errors.append({"row": idx, "error": str(e)})
    elif rtype == "OffboardActivities":
        # CRRUROffboardActivities: Soft-delete activities
        for idx, row in enumerate(csv_rows, 2):
            try:
                ln = row.get("line_number") or row.get("ID")
                if not ln:
                    raise ValueError("line_number/ID required")
                result = await db.execute(
                    select(ActivityCentralRepository).where(
                        ActivityCentralRepository.line_number == str(ln)
                    )
                )
                act = result.scalars().first()
                if act:
                    old_status = act.status
                    act.status = "Inactive"
                    act.is_deleted = True
                    act.deleted_by = user_email
                    act.deleted_at = datetime.utcnow()
                    
                    # Log audit entry for offboard/delete
                    await log_audit(
                        db,
                        "activities_central_repository",
                        act.id,
                        "DELETE",
                        user_email,
                        old_values={"status": old_status, "is_deleted": False},
                        new_values={"status": "Inactive", "is_deleted": True},
                        changed_fields="status,is_deleted"
                    )
                    processed += 1
                else:
                    errors.append({"row": idx, "error": f"Activity {ln} not found"})
            except Exception as e:
                errors.append({"row": idx, "error": str(e)})
    else:
        # All other CRRUR types: Update specific fields on matching activities
        # Note: CSV rows have already been mapped to db field names by the column mapper
        field_targets = CRRUR_FIELD_MAP.get(rtype, [])
        for idx, row in enumerate(csv_rows, 2):
            try:
                # Row keys are already normalized to db field names by column mapper
                ln = row.get("line_number") or row.get("id")
                if not ln:
                    raise ValueError("ID column required (accepts: ID, Line Number, Title)")
                    
                # Try to find by line_number first, then by id (numeric)
                result = await db.execute(
                    select(ActivityCentralRepository).where(
                        ActivityCentralRepository.line_number == str(ln)
                    )
                )
                act = result.scalars().first()
                
                # If not found by line_number, try by numeric id
                if not act:
                    try:
                        act_id = int(ln)
                        result = await db.execute(
                            select(ActivityCentralRepository).where(
                                ActivityCentralRepository.id == act_id
                            )
                        )
                        act = result.scalars().first()
                    except ValueError:
                        pass
                
                if not act:
                    errors.append({"row": idx, "error": f"Activity {ln} not found"})
                    continue

                # Capture old values for audit log
                old_values = {k: getattr(act, k) for k in field_targets if hasattr(act, k)}
                changed_fields = []

                # Apply mapped fields from the CSV row
                # Row keys are already mapped to db field names by column mapper
                for field in field_targets:
                    val = row.get(field)
                    if val and hasattr(act, field):
                        # Validate choice fields
                        is_valid, corrected = validate_choice_value("central-repository", field, str(val))
                        if not is_valid:
                            valid_choices = get_choice_values("central-repository", field)
                            errors.append({"row": idx, "error": f"Invalid value '{val}' for {field}. Valid options: {', '.join(valid_choices)}"})
                            continue
                        
                        old_val = getattr(act, field)
                        if field in ("is_month_end", "is_deleted", "is_critical"):
                            new_val = str(val).lower() in ("true", "yes", "1")
                            setattr(act, field, new_val)
                        else:
                            new_val = corrected if corrected else val
                            setattr(act, field, new_val)
                        
                        if str(old_val) != str(new_val):
                            changed_fields.append(field)

                # Also apply any extra columns that match model fields
                for k, v in row.items():
                    if v and hasattr(act, k) and k not in ("id", "line_number", "created_by", "created_at"):
                        # Validate choice fields
                        is_valid, corrected = validate_choice_value("central-repository", k, str(v))
                        if not is_valid:
                            continue  # Skip invalid choice values silently for extra columns
                        
                        old_val = getattr(act, k)
                        if k in ("is_month_end", "is_deleted", "is_critical"):
                            new_val = str(v).lower() in ("true", "yes", "1")
                            setattr(act, k, new_val)
                        else:
                            new_val = corrected if corrected else v
                            setattr(act, k, new_val)
                        
                        if str(old_val) != str(new_val) and k not in changed_fields:
                            changed_fields.append(k)

                act.updated_by = user_email
                processed += 1
                
                # Log audit entry for this record update
                if changed_fields:
                    new_values = {k: getattr(act, k) for k in changed_fields if hasattr(act, k)}
                    await log_audit(
                        db,
                        "activities_central_repository",
                        act.id,
                        "UPDATE",
                        user_email,
                        old_values={k: old_values.get(k) for k in changed_fields},
                        new_values=new_values,
                        changed_fields=",".join(changed_fields)
                    )
            except Exception as e:
                errors.append({"row": idx, "error": str(e)})

    # Handle single-item changes (from form, not CSV)
    if changes and not csv_rows:
        try:
            ln = changes.get("line_number") or changes.get("id")
            result = await db.execute(
                select(ActivityCentralRepository).where(
                    ActivityCentralRepository.line_number == str(ln)
                )
            )
            act = result.scalars().first()
            if act:
                for k, v in changes.items():
                    if hasattr(act, k) and k not in ("id", "line_number"):
                        setattr(act, k, v)
                act.updated_by = user_email
                processed += 1
            else:
                errors.append({"error": f"Activity {ln} not found"})
        except Exception as e:
            errors.append({"error": str(e)})

    return {"processed": processed, "errors": errors}


async def _process_wt_rur(db, rtype, csv_rows, changes, user_email):
    """
    Process Work Transition Record Update Request.
    Replicates: WTRURAddNew, WTRURPhaseStatus, WTRUROwnership,
                WTRURProcessSubprocess, WTRURSOP, WTRUROffboard
    """
    processed = 0
    errors = []

    if rtype == "AddNew":
        for idx, row in enumerate(csv_rows, 2):
            try:
                wt = WorkTransition(
                    line_number=row.get("line_number") or row.get("ID") or f"WT-{uuid.uuid4().hex[:8]}",
                    phase=row.get("phase") or "India Intake",
                    phase_status="Not Started",
                    transition_type=row.get("transition_type") or "New",
                    to_owner=row.get("to_owner") or row.get("FutureOwner"),
                    to_owner_email=row.get("to_owner_email"),
                    from_owner=row.get("from_owner") or row.get("CurrentOwner"),
                    from_owner_email=row.get("from_owner_email"),
                    site_code=row.get("site_code") or row.get("EntityID"),
                    site_name=row.get("site_name") or row.get("Site"),
                    region=row.get("region"),
                    is_active=True,
                    created_by=user_email,
                )
                db.add(wt)
                processed += 1
            except Exception as e:
                errors.append({"row": idx, "error": str(e)})
    elif rtype == "Offboard":
        for idx, row in enumerate(csv_rows, 2):
            try:
                row_lower = {k.lower(): v for k, v in row.items()}
                ln = row_lower.get("line_number") or row_lower.get("id")
                result = await db.execute(
                    select(WorkTransition).where(WorkTransition.line_number == str(ln))
                )
                wt = result.scalars().first()
                # Try by numeric id if not found
                if not wt:
                    try:
                        wt_id = int(ln)
                        result = await db.execute(
                            select(WorkTransition).where(WorkTransition.id == wt_id)
                        )
                        wt = result.scalars().first()
                    except ValueError:
                        pass
                if wt:
                    wt.is_active = False
                    wt.phase_status = "Completed"
                    processed += 1
                else:
                    errors.append({"row": idx, "error": f"WT {ln} not found"})
            except Exception as e:
                errors.append({"row": idx, "error": str(e)})
    else:
        # Generic update for PhaseStatus, Ownership, ProcessSubprocess, SOP
        for idx, row in enumerate(csv_rows, 2):
            try:
                row_lower = {k.lower(): v for k, v in row.items()}
                ln = row_lower.get("line_number") or row_lower.get("id")
                result = await db.execute(
                    select(WorkTransition).where(WorkTransition.line_number == str(ln))
                )
                wt = result.scalars().first()
                # Try by numeric id if not found
                if not wt:
                    try:
                        wt_id = int(ln)
                        result = await db.execute(
                            select(WorkTransition).where(WorkTransition.id == wt_id)
                        )
                        wt = result.scalars().first()
                    except ValueError:
                        pass
                if not wt:
                    errors.append({"row": idx, "error": f"WT {ln} not found"})
                    continue
                for k, v in row_lower.items():
                    if v and hasattr(wt, k) and k not in ("id", "line_number", "created_by", "created_at"):
                        setattr(wt, k, v)
                wt.updated_by = user_email
                processed += 1
            except Exception as e:
                errors.append({"row": idx, "error": str(e)})

    return {"processed": processed, "errors": errors}


async def _process_entity_rur(db, model_class, key_field, csv_rows, changes, user_email):
    """Generic processor for Employee/Site/Project/Control RUR flows."""
    processed = 0
    errors = []

    for idx, row in enumerate(csv_rows, 2):
        try:
            # Normalize keys to lowercase for case-insensitive matching
            row_lower = {k.lower(): v for k, v in row.items()}
            key_val = row_lower.get(key_field.lower()) or row_lower.get("id") or row_lower.get("title")
            if not key_val:
                raise ValueError(f"{key_field} required")
            result = await db.execute(
                select(model_class).where(getattr(model_class, key_field) == key_val)
            )
            entity = result.scalars().first()
            # Try by numeric id if not found
            if not entity:
                try:
                    ent_id = int(key_val)
                    result = await db.execute(
                        select(model_class).where(model_class.id == ent_id)
                    )
                    entity = result.scalars().first()
                except ValueError:
                    pass
            if not entity:
                errors.append({"row": idx, "error": f"{model_class.__name__} {key_val} not found"})
                continue
            for k, v in row_lower.items():
                if v and hasattr(entity, k) and k not in ("id", key_field.lower(), "created_at"):
                    if k in ("is_active",):
                        setattr(entity, k, str(v).lower() in ("true", "yes", "1"))
                    else:
                        setattr(entity, k, v)
            processed += 1
        except Exception as e:
            errors.append({"row": idx, "error": str(e)})

    return {"processed": processed, "errors": errors}


# ============================================================
# 7. ACTIVITY OPERATIONS
# (replaces MEC toggle, Transition scope, Copy flows)
# ============================================================

@router.post("/activities/{activity_id}/toggle-mec", tags=["Admin - Activity Ops"])
async def toggle_mec_scope(
    activity_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Toggle activity's Month-End Checklist scope flag.
    Replaces: CopyActivitiestoMECTable + DeleteActivitiesFromMEC flows.
    
    In the Power Platform, when InMonthCheckListScope changed to 'Yes',
    a separate flow copied the record to a MEC table. When changed to 'No',
    another flow deleted it. In the web app, we use the is_month_end flag
    directly on the activities table, so toggling is instant.
    """
    result = await db.execute(
        select(ActivityCentralRepository).where(ActivityCentralRepository.id == activity_id)
    )
    act = result.scalars().first()
    if not act:
        raise HTTPException(404, "Activity not found")
    
    old_val = act.is_month_end
    act.is_month_end = not old_val
    act.updated_by = current_user.employee_email
    
    await log_audit(db, "activities_central_repository", act.id, "UPDATE",
                    current_user.employee_email,
                    {"is_month_end": old_val},
                    {"is_month_end": act.is_month_end},
                    "is_month_end")
    await db.commit()
    
    action = "added to" if act.is_month_end else "removed from"
    return {
        "success": True,
        "data": {"id": act.id, "is_month_end": act.is_month_end},
        "message": f"Activity {act.line_number} {action} Month-End Checklist scope"
    }


@router.post("/activities/bulk-toggle-mec", tags=["Admin - Activity Ops"])
async def bulk_toggle_mec(
    activity_ids: str = Form(...),
    set_value: bool = Form(True),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Bulk toggle MEC scope for multiple activities."""
    ids = [int(x.strip()) for x in activity_ids.split(",") if x.strip()]
    if not ids:
        raise HTTPException(400, "No activity IDs provided")
    
    await db.execute(
        update(ActivityCentralRepository)
        .where(ActivityCentralRepository.id.in_(ids))
        .values(is_month_end=set_value, updated_by=current_user.employee_email)
    )
    await db.commit()
    action = "added to" if set_value else "removed from"
    return {"success": True, "message": f"{len(ids)} activities {action} MEC scope"}


@router.post("/activities/{activity_id}/copy-to-transition", tags=["Admin - Activity Ops"])
async def copy_to_work_transition(
    activity_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Copy activity to Work Transitions table.
    Replaces: CopyActivitiestoWorkTransitionsTable flow.
    
    Original flow triggered when InTransitionScope changed to 'Yes',
    created a WT record with 3 phases initialized to 'Not Started'.
    """
    result = await db.execute(
        select(ActivityCentralRepository).where(ActivityCentralRepository.id == activity_id)
    )
    act = result.scalars().first()
    if not act:
        raise HTTPException(404, "Activity not found")

    # Check if already has a WT record
    existing = await db.execute(
        select(WorkTransition).where(
            WorkTransition.activity_id == activity_id,
            WorkTransition.is_active == True
        )
    )
    if existing.scalars().first():
        raise HTTPException(400, "Activity already has an active work transition")

    wt = WorkTransition(
        activity_id=act.id,
        line_number=act.line_number,
        phase="Cross Training",
        phase_status="Not Started",
        transition_type="New",
        from_owner=act.first_owner,
        from_owner_email=act.first_owner_email,
        site_code=act.site_code,
        site_name=act.site_name,
        region=act.region,
        # Fields mapped from CopyActivitiestoWorkTransitionsTable flow
        segment=act.segment,
        activity_description=act.activity_description,
        current_team_owner=act.current_team_owner,
        current_owner_id=act.employee_id,
        process=act.activity_type,  # Process → FutureTeamProcess
        subprocess=act.sub_activity,  # Subprocess → FutureTeamSubProcess
        sop_link=act.sop_link,
        frequency=act.frequency,
        workday_kpi=act.workday_kpi,
        time_kpi=act.time_kpi,
        week_field=act.week,
        total_estimated_time=act.total_estimated_time,
        est_time=act.est_time,
        # Phase statuses initialized as "Not Started" per flow
        cross_training_status="Not Started",
        guided_status="Not Started",
        unguided_status="Not Started",
        is_active=True,
        created_by=current_user.employee_email,
    )
    db.add(wt)

    # Update activity's current_phase
    act.current_phase = "In Transition"
    act.updated_by = current_user.employee_email

    await db.flush()
    await log_audit(db, "work_transitions", wt.id, "CREATE",
                    current_user.employee_email,
                    new_values={"activity_id": act.id, "line_number": act.line_number})
    await db.commit()

    return {
        "success": True,
        "data": {"work_transition_id": wt.id, "activity_id": act.id},
        "message": f"Activity {act.line_number} copied to Work Transitions"
    }


@router.post("/activities/new-from-transition", tags=["Admin - Activity Ops"])
async def create_activity_from_transition(
    site_code: str = Form(...),
    activity_type: str = Form(...),
    sub_activity: str = Form(None),
    activity_description: str = Form(None),
    frequency: str = Form(None),
    first_owner: str = Form(None),
    first_owner_email: str = Form(None),
    region: str = Form("North America"),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new activity in the Central Repository (mirroring the
    CopyActivitiestocentralRepositoryTransitioned flow which copies
    from AO Data Gathering to Central Repository).
    """
    # Generate a unique line number
    max_id = (await db.execute(
        select(func.max(ActivityCentralRepository.id))
    )).scalar() or 0
    line_number = f"ACT-{max_id + 1:06d}"

    # Look up site for segment
    site_result = await db.execute(select(Site).where(Site.site_code == site_code))
    site = site_result.scalars().first()
    segment = site.segment if site else None
    site_name = site.site_name if site else None

    # Look up employee
    emp_id = None
    if first_owner_email:
        emp_result = await db.execute(
            select(Employee).where(Employee.employee_email == first_owner_email)
        )
        emp = emp_result.scalars().first()
        if emp:
            emp_id = emp.id

    activity = ActivityCentralRepository(
        line_number=line_number,
        activity_type=activity_type,
        sub_activity=sub_activity,
        activity_description=activity_description,
        site_code=site_code,
        site_name=site_name,
        region=region,
        segment=segment,
        frequency=frequency,
        first_owner=first_owner,
        first_owner_email=first_owner_email,
        status="Active",
        is_month_end=False,
        is_deleted=False,
        created_by=current_user.employee_email,
    )
    db.add(activity)
    await db.flush()
    await log_audit(db, "activities_central_repository", activity.id, "CREATE",
                    current_user.employee_email)
    await db.commit()

    return {
        "success": True,
        "data": {"id": activity.id, "line_number": line_number},
        "message": f"New activity {line_number} created"
    }


# ============================================================
# 8. GENERAL SUPPORT REQUESTS
# (replaces AOGeneralSupportRequest flow / MS Forms)
# ============================================================
@router.post("/general-requests", tags=["Admin - General Requests"])
async def create_general_request(
    request_title: str = Form(...),
    request_description: str = Form(None),
    request_category: str = Form(...),
    priority: str = Form("Normal"),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Submit a general support request.
    Replaces: AOGeneralSupportRequest flow (MS Forms → General Request Tracker).
    
    Categories (from original flow's 16 request types):
    - AddNewUser, EditUser, OffboardUser
    - AddNewSite, EditSite, OffboardSite
    - AddNewProject, EditProject, OffboardProject
    - AddNewControl, EditControl, OffboardControl
    - MassiveUpload, MassiveEdit
    - General, Other
    """
    req_num = _gen_request_number("GR")
    gr = GeneralRequest(
        request_number=req_num,
        request_title=request_title,
        request_description=request_description,
        request_category=request_category,
        priority=priority,
        requested_by=current_user.employee_name,
        requested_by_email=current_user.employee_email,
        status="New",
    )
    db.add(gr)
    await db.flush()
    await log_audit(db, "general_requests", gr.id, "CREATE", current_user.employee_email)
    await db.commit()

    return {
        "success": True,
        "data": {"request_number": req_num, "id": gr.id},
        "message": f"Support request {req_num} submitted"
    }


@router.get("/general-requests", tags=["Admin - General Requests"])
async def list_general_requests(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    status: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List general support requests."""
    query = select(GeneralRequest)
    if status:
        query = query.where(GeneralRequest.status == status)
    if category:
        query = query.where(GeneralRequest.request_category == category)

    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar()
    offset = (page - 1) * page_size
    result = await db.execute(query.offset(offset).limit(page_size).order_by(GeneralRequest.id.desc()))
    requests = result.scalars().all()
    items = [{
        "id": r.id, "request_number": r.request_number,
        "request_title": r.request_title, "request_description": r.request_description,
        "request_category": r.request_category, "priority": r.priority,
        "requested_by": r.requested_by, "requested_by_email": r.requested_by_email,
        "status": r.status,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    } for r in requests]
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    return {"success": True, "data": {"items": items, "total": total,
            "page": page, "page_size": page_size, "total_pages": total_pages}}


# ============================================================
# 9. AUDIT LOG viewing
# ============================================================
@router.get("/audit-log", tags=["Admin - Audit"])
async def list_audit_log(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    table_name: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """View audit log entries."""
    query = select(AuditLog)
    if table_name:
        query = query.where(AuditLog.table_name == table_name)
    if action:
        query = query.where(AuditLog.action == action)

    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar()
    offset = (page - 1) * page_size
    result = await db.execute(query.offset(offset).limit(page_size).order_by(AuditLog.id.desc()))
    logs = result.scalars().all()
    items = [{
        "id": l.id, "table_name": l.table_name, "record_id": l.record_id,
        "action": l.action, "changed_fields": l.changed_fields,
        "user_email": l.user_email,
        "timestamp": l.timestamp.isoformat() if l.timestamp else None,
    } for l in logs]
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    return {"success": True, "data": {"items": items, "total": total,
            "page": page, "page_size": page_size, "total_pages": total_pages}}


# ============================================================
# 10. SUMMARY STATS for the admin dashboard
# ============================================================
@router.get("/summary", tags=["Admin - Dashboard"])
async def admin_summary(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Admin dashboard summary statistics."""
    employees = (await db.execute(
        select(func.count(Employee.id)).where(Employee.is_active == True)
    )).scalar() or 0
    sites = (await db.execute(
        select(func.count(Site.id)).where(Site.is_active == True)
    )).scalar() or 0
    projects = (await db.execute(
        select(func.count(Project.id)).where(Project.is_active == True)
    )).scalar() or 0
    controls = (await db.execute(
        select(func.count(Control.id)).where(Control.is_active == True)
    )).scalar() or 0
    activities = (await db.execute(
        select(func.count(ActivityCentralRepository.id)).where(
            ActivityCentralRepository.is_deleted == False)
    )).scalar() or 0
    mec_count = (await db.execute(
        select(func.count(ActivityCentralRepository.id)).where(
            ActivityCentralRepository.is_deleted == False,
            ActivityCentralRepository.is_month_end == True)
    )).scalar() or 0
    transitions = (await db.execute(
        select(func.count(WorkTransition.id)).where(WorkTransition.is_active == True)
    )).scalar() or 0
    pending_rur = (await db.execute(
        select(func.count(CentralRepositoryUpdateRequest.id)).where(
            CentralRepositoryUpdateRequest.status.in_(["Pending", "Processing"]))
    )).scalar() or 0
    general_reqs = (await db.execute(
        select(func.count(GeneralRequest.id)).where(
            GeneralRequest.status.in_(["New", "In Progress"]))
    )).scalar() or 0
    audit_count = (await db.execute(select(func.count(AuditLog.id)))).scalar() or 0

    return {"success": True, "data": {
        "employees": employees, "sites": sites, "projects": projects,
        "controls": controls, "activities": activities, "mec_activities": mec_count,
        "transitions": transitions, "pending_requests": pending_rur,
        "open_general_requests": general_reqs, "audit_entries": audit_count,
    }}


# ============================================================
# 11. FILE DOWNLOAD for uploaded request files
# ============================================================
from fastapi.responses import FileResponse

@router.get("/uploads/{file_path:path}", tags=["Admin - Files"])
async def download_uploaded_file(
    file_path: str,
    current_user=Depends(get_current_user),
):
    """Download an uploaded file by its path."""
    full_path = UPLOADS_DIR / file_path
    
    if not full_path.exists():
        raise HTTPException(404, f"File not found: {file_path}")
    
    # Security check: ensure the path is within UPLOADS_DIR
    try:
        full_path.resolve().relative_to(UPLOADS_DIR.resolve())
    except ValueError:
        raise HTTPException(403, "Access denied")
    
    return FileResponse(
        path=full_path,
        filename=full_path.name,
        media_type="application/octet-stream"
    )

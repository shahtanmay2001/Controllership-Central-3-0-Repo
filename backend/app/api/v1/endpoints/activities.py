"""
Activities API Endpoint
CRUD operations for Activity Central Repository
"""
import logging
from typing import Annotated, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_user, get_current_super_user
from app.models.employee import Employee
from app.models.activity import ActivityCentralRepository
from app.schemas.activity import (
    ActivityCreate,
    ActivityUpdate,
    ActivityResponse,
    ActivityListItem,
    ActivityFilterParams,
    ActivitySummary,
    ActivityBulkUpdate,
)
from app.schemas import APIResponse, PaginatedResponse, PaginationParams
from app.services.activity_sync_service import sync_activity_changes

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/", response_model=APIResponse[PaginatedResponse[ActivityListItem]])
async def list_activities(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=1000),
    search: Optional[str] = Query(None),
    activity_type: Optional[str] = Query(None),
    site_code: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    is_month_end: Optional[bool] = Query(None),
    is_critical: Optional[bool] = Query(None),
    current_user: Employee = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get paginated list of activities with filters
    """
    # Base query
    query = select(ActivityCentralRepository).where(
        ActivityCentralRepository.is_deleted == False
    )
    
    # Apply filters
    if search:
        search_filter = or_(
            ActivityCentralRepository.line_number.ilike(f"%{search}%"),
            ActivityCentralRepository.activity_type.ilike(f"%{search}%"),
            ActivityCentralRepository.activity_description.ilike(f"%{search}%"),
        )
        query = query.where(search_filter)
    
    if activity_type:
        query = query.where(ActivityCentralRepository.activity_type == activity_type)
    
    if site_code:
        query = query.where(ActivityCentralRepository.site_code == site_code)
    
    if region:
        query = query.where(ActivityCentralRepository.region == region)
    
    if status:
        query = query.where(ActivityCentralRepository.status == status)
    
    if is_month_end is not None:
        query = query.where(ActivityCentralRepository.is_month_end == is_month_end)
    
    if is_critical is not None:
        query = query.where(ActivityCentralRepository.is_critical == is_critical)
    
    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Apply pagination
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    query = query.order_by(ActivityCentralRepository.due_date.desc())
    
    # Execute query
    result = await db.execute(query)
    activities = result.scalars().all()
    
    # Convert to list items
    items = [
        ActivityListItem(
            id=a.id,
            line_number=a.line_number,
            activity_type=a.activity_type,
            sub_activity=a.sub_activity,
            site_code=a.site_code,
            site_name=a.site_name,
            region=a.region,
            first_owner=a.first_owner,
            first_owner_email=a.first_owner_email,
            status=a.status,
            current_phase=a.current_phase,
            due_date=a.due_date,
            is_critical=a.is_critical,
            is_month_end=a.is_month_end,
        )
        for a in activities
    ]
    
    # Calculate pagination
    total_pages = (total + page_size - 1) // page_size
    
    paginated_data = PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_previous=page > 1,
    )
    
    return APIResponse(success=True, data=paginated_data)


@router.get("/summary/statistics", response_model=APIResponse[ActivitySummary])
async def get_activity_summary(
    current_user: Employee = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get activity statistics summary
    """
    # Total activities
    total_result = await db.execute(
        select(func.count()).where(ActivityCentralRepository.is_deleted == False)
    )
    total_activities = total_result.scalar()
    
    # Active activities
    active_result = await db.execute(
        select(func.count()).where(
            and_(
                ActivityCentralRepository.is_deleted == False,
                ActivityCentralRepository.status == "Active",
            )
        )
    )
    active_activities = active_result.scalar()
    
    # Completed activities
    completed_result = await db.execute(
        select(func.count()).where(
            and_(
                ActivityCentralRepository.is_deleted == False,
                ActivityCentralRepository.status == "Completed",
            )
        )
    )
    completed_activities = completed_result.scalar()
    
    # Critical activities
    critical_result = await db.execute(
        select(func.count()).where(
            and_(
                ActivityCentralRepository.is_deleted == False,
                ActivityCentralRepository.is_critical == True,
            )
        )
    )
    critical_activities = critical_result.scalar()
    
    # Month end activities
    mec_result = await db.execute(
        select(func.count()).where(
            and_(
                ActivityCentralRepository.is_deleted == False,
                ActivityCentralRepository.is_month_end == True,
            )
        )
    )
    mec_activities = mec_result.scalar()
    
    # By region breakdown
    region_result = await db.execute(
        select(
            ActivityCentralRepository.region,
            func.count(ActivityCentralRepository.id)
        ).where(
            ActivityCentralRepository.is_deleted == False,
            ActivityCentralRepository.region.isnot(None),
        ).group_by(ActivityCentralRepository.region)
    )
    by_region = {row[0]: row[1] for row in region_result.all() if row[0]}

    # By status breakdown
    status_result = await db.execute(
        select(
            ActivityCentralRepository.status,
            func.count(ActivityCentralRepository.id)
        ).where(
            ActivityCentralRepository.is_deleted == False,
            ActivityCentralRepository.status.isnot(None),
        ).group_by(ActivityCentralRepository.status)
    )
    by_status = {row[0]: row[1] for row in status_result.all() if row[0]}

    # By phase breakdown
    phase_result = await db.execute(
        select(
            ActivityCentralRepository.current_phase,
            func.count(ActivityCentralRepository.id)
        ).where(
            ActivityCentralRepository.is_deleted == False,
            ActivityCentralRepository.current_phase.isnot(None),
        ).group_by(ActivityCentralRepository.current_phase)
    )
    by_phase = {row[0]: row[1] for row in phase_result.all() if row[0]}

    summary = ActivitySummary(
        total_activities=total_activities,
        active_activities=active_activities,
        completed_activities=completed_activities,
        overdue_activities=0,
        critical_activities=critical_activities,
        month_end_activities=mec_activities,
        by_region=by_region,
        by_status=by_status,
        by_phase=by_phase,
    )
    
    return APIResponse(success=True, data=summary)


@router.get("/{activity_id}", response_model=APIResponse[ActivityResponse])
async def get_activity(
    activity_id: int,
    current_user: Employee = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get activity by ID
    """
    result = await db.execute(
        select(ActivityCentralRepository).where(
            ActivityCentralRepository.id == activity_id,
            ActivityCentralRepository.is_deleted == False,
        )
    )
    activity = result.scalar_one_or_none()
    
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Activity {activity_id} not found",
        )
    
    return APIResponse(success=True, data=ActivityResponse.model_validate(activity))


@router.post("/", response_model=APIResponse[ActivityResponse], status_code=status.HTTP_201_CREATED)
async def create_activity(
    activity_data: ActivityCreate,
    current_user: Employee = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create new activity
    """
    # Check if line number already exists
    result = await db.execute(
        select(ActivityCentralRepository).where(
            ActivityCentralRepository.line_number == activity_data.line_number
        )
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Activity with line number {activity_data.line_number} already exists",
        )
    
    # Create activity
    activity = ActivityCentralRepository(**activity_data.model_dump())
    db.add(activity)
    await db.commit()
    await db.refresh(activity)
    
    logger.info(f"Activity {activity.line_number} created by {current_user.employee_email}")
    
    return APIResponse(success=True, data=ActivityResponse.model_validate(activity))


@router.put("/{activity_id}", response_model=APIResponse[ActivityResponse])
async def update_activity(
    activity_id: int,
    activity_data: ActivityUpdate,
    current_user: Employee = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update activity
    """
    result = await db.execute(
        select(ActivityCentralRepository).where(
            ActivityCentralRepository.id == activity_id,
            ActivityCentralRepository.is_deleted == False,
        )
    )
    activity = result.scalar_one_or_none()
    
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Activity {activity_id} not found",
        )
    
    # Update fields
    update_data = activity_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(activity, field, value)
    
    await db.commit()
    await db.refresh(activity)
    
    # Sync changes to Work Transitions and Month End Checklist
    sync_result = await sync_activity_changes(
        db=db,
        activity=activity,
        updated_fields=update_data,
        updated_by=current_user.employee_email
    )
    await db.commit()  # Commit sync changes
    
    logger.info(
        f"Activity {activity.line_number} updated by {current_user.employee_email}. "
        f"Synced to {sync_result['work_transitions']} WT, {sync_result['mec']} MEC records"
    )
    
    return APIResponse(success=True, data=ActivityResponse.model_validate(activity))


@router.delete("/{activity_id}", response_model=APIResponse[dict])
async def delete_activity(
    activity_id: int,
    current_user: Employee = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Soft delete activity (sets is_deleted flag)
    """
    result = await db.execute(
        select(ActivityCentralRepository).where(
            ActivityCentralRepository.id == activity_id,
            ActivityCentralRepository.is_deleted == False,
        )
    )
    activity = result.scalar_one_or_none()
    
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Activity {activity_id} not found",
        )
    
    # Soft delete
    activity.is_deleted = True
    activity.deleted_by = current_user.employee_email
    from datetime import datetime
    activity.deleted_at = datetime.utcnow()
    
    await db.commit()
    
    logger.info(f"Activity {activity.line_number} deleted by {current_user.employee_email}")
    
    return APIResponse(
        success=True,
        data={"message": f"Activity {activity.line_number} deleted successfully"},
    )


@router.post("/bulk-update", response_model=APIResponse[dict])
async def bulk_update_activities(
    request: ActivityBulkUpdate,
    current_user: Employee = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Bulk update multiple activities
    """
    result = await db.execute(
        select(ActivityCentralRepository).where(
            ActivityCentralRepository.id.in_(request.activity_ids),
            ActivityCentralRepository.is_deleted == False,
        )
    )
    activities = result.scalars().all()
    
    if not activities:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No activities found to update",
        )
    
    # Update each activity
    update_data = request.updates.model_dump(exclude_unset=True)
    updated_count = 0
    total_wt_synced = 0
    total_mec_synced = 0
    
    for activity in activities:
        for field, value in update_data.items():
            if field != "updated_by":
                setattr(activity, field, value)
        updated_count += 1
    
    await db.commit()
    
    # Sync changes to Work Transitions and Month End Checklist for each activity
    for activity in activities:
        await db.refresh(activity)
        sync_result = await sync_activity_changes(
            db=db,
            activity=activity,
            updated_fields=update_data,
            updated_by=current_user.employee_email
        )
        total_wt_synced += sync_result['work_transitions']
        total_mec_synced += sync_result['mec']
    
    await db.commit()  # Commit sync changes
    
    logger.info(
        f"{updated_count} activities bulk updated by {current_user.employee_email}. "
        f"Synced to {total_wt_synced} WT, {total_mec_synced} MEC records"
    )
    
    return APIResponse(
        success=True,
        data={
            "message": f"{updated_count} activities updated successfully",
            "updated_count": updated_count,
            "synced_work_transitions": total_wt_synced,
            "synced_mec": total_mec_synced,
        },
    )

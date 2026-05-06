"""
Activities API endpoints
CRUD operations for Activities Central Repository
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import joinedload

from app.core.database import get_db
from app.models import ActivityCentralRepository, Site, Employee
from app.schemas.activity import (
    ActivityCreate,
    ActivityUpdate,
    ActivityResponse,
    ActivityListItem,
    ActivityFilterParams,
)
from app.schemas.base import PaginatedResponse, MessageResponse, PaginationParams
from app.api.dependencies import get_current_user, get_pagination_params

router = APIRouter(prefix="/activities", tags=["Activities"])


@router.get("", response_model=PaginatedResponse)
async def list_activities(
    search: str = Query(None),
    site_id: int = Query(None),
    segment: str = Query(None),
    current_owner_id: int = Query(None),
    in_transition_scope: bool = Query(None),
    in_mec: bool = Query(None),
    pagination: PaginationParams = Depends(get_pagination_params),
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List activities with filtering and pagination
    """
    # Build query
    query = select(ActivityCentralRepository).options(
        joinedload(ActivityCentralRepository.site),
        joinedload(ActivityCentralRepository.current_owner)
    )
    
    # Apply filters
    if search:
        query = query.where(
            or_(
                ActivityCentralRepository.data_gathering_id.ilike(f"%{search}%"),
                ActivityCentralRepository.activity_level_4.ilike(f"%{search}%")
            )
        )
    if site_id:
        query = query.where(ActivityCentralRepository.site_id == site_id)
    if segment:
        query = query.where(ActivityCentralRepository.segment == segment)
    if current_owner_id:
        query = query.where(ActivityCentralRepository.current_owner_id == current_owner_id)
    if in_transition_scope is not None:
        query = query.where(ActivityCentralRepository.in_transition_scope == in_transition_scope)
    if in_mec is not None:
        query = query.where(ActivityCentralRepository.in_mec == in_mec)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)
    
    # Apply sorting
    if pagination.sort_by:
        sort_col = getattr(ActivityCentralRepository, pagination.sort_by, None)
        if sort_col:
            query = query.order_by(sort_col.desc() if pagination.sort_order == "desc" else sort_col.asc())
    else:
        query = query.order_by(ActivityCentralRepository.id.desc())
    
    # Apply pagination
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    # Execute
    result = await db.execute(query)
    activities = result.scalars().all()
    
    # Build response items
    items = [
        ActivityListItem(
            id=a.id,
            data_gathering_id=a.data_gathering_id,
            activity_level_4=a.activity_level_4,
            site_name=a.site.site_name if a.site else None,
            segment=a.segment,
            current_owner_name=a.current_owner.employee_name if a.current_owner else None,
            frequency=a.frequency,
            in_transition_scope=a.in_transition_scope,
            in_mec=a.in_mec
        )
        for a in activities
    ]
    
    return PaginatedResponse(
        total=total or 0,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=(total + pagination.page_size - 1) // pagination.page_size if total else 0,
        items=items
    )


@router.get("/{activity_id}", response_model=ActivityResponse)
async def get_activity(
    activity_id: int,
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get activity by ID
    """
    result = await db.execute(
        select(ActivityCentralRepository)
        .options(
            joinedload(ActivityCentralRepository.site),
            joinedload(ActivityCentralRepository.current_owner)
        )
        .where(ActivityCentralRepository.id == activity_id)
    )
    activity = result.scalar_one_or_none()
    
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    
    return ActivityResponse(
        **activity.__dict__,
        site_name=activity.site.site_name if activity.site else None,
        current_owner_name=activity.current_owner.employee_name if activity.current_owner else None
    )


@router.post("", response_model=ActivityResponse, status_code=status.HTTP_201_CREATED)
async def create_activity(
    activity: ActivityCreate,
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create new activity
    """
    # Check for duplicate data_gathering_id
    existing = await db.execute(
        select(ActivityCentralRepository).where(
            ActivityCentralRepository.data_gathering_id == activity.data_gathering_id
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Activity with this data_gathering_id already exists"
        )
    
    # Create activity
    db_activity = ActivityCentralRepository(**activity.model_dump())
    db.add(db_activity)
    await db.commit()
    await db.refresh(db_activity)
    
    return ActivityResponse(**db_activity.__dict__)


@router.put("/{activity_id}", response_model=ActivityResponse)
async def update_activity(
    activity_id: int,
    activity: ActivityUpdate,
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update activity
    """
    # Get activity
    result = await db.execute(
        select(ActivityCentralRepository).where(ActivityCentralRepository.id == activity_id)
    )
    db_activity = result.scalar_one_or_none()
    
    if not db_activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    
    # Update fields
    update_data = activity.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_activity, field, value)
    
    await db.commit()
    await db.refresh(db_activity)
    
    return ActivityResponse(**db_activity.__dict__)


@router.delete("/{activity_id}", response_model=MessageResponse)
async def delete_activity(
    activity_id: int,
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete activity (soft delete - mark as inactive)
    """
    result = await db.execute(
        select(ActivityCentralRepository).where(ActivityCentralRepository.id == activity_id)
    )
    activity = result.scalar_one_or_none()
    
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    
    await db.delete(activity)
    await db.commit()
    
    return MessageResponse(message="Activity deleted successfully")

"""
Work Transitions API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import joinedload

from app.core.database import get_db
from app.models import WorkTransition, ActivityCentralRepository, Employee, Site
from app.schemas.work_transition import (
    WorkTransitionCreate,
    WorkTransitionUpdate,
    WorkTransitionResponse,
    WorkTransitionListItem,
)
from app.schemas.base import PaginatedResponse, MessageResponse, PaginationParams
from app.api.dependencies import get_current_user, get_pagination_params

router = APIRouter(prefix="/work-transitions", tags=["Work Transitions"])


@router.get("", response_model=PaginatedResponse)
async def list_work_transitions(
    search: str = Query(None),
    current_owner_id: int = Query(None),
    future_owner_id: int = Query(None),
    site_id: int = Query(None),
    sop_hand_off_status: str = Query(None),
    guided_phase_status: str = Query(None),
    unguided_phase_status: str = Query(None),
    pagination: PaginationParams = Depends(get_pagination_params),
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List work transitions with filtering
    """
    query = select(WorkTransition).options(
        joinedload(WorkTransition.activity),
        joinedload(WorkTransition.site),
        joinedload(WorkTransition.current_owner),
        joinedload(WorkTransition.future_owner)
    )
    
    # Apply filters
    if search:
        query = query.where(
            or_(
                WorkTransition.data_gathering_id.ilike(f"%{search}%"),
                WorkTransition.activity_details_level_4.ilike(f"%{search}%")
            )
        )
    if current_owner_id:
        query = query.where(WorkTransition.current_owner_id == current_owner_id)
    if future_owner_id:
        query = query.where(WorkTransition.future_owner_id == future_owner_id)
    if site_id:
        query = query.where(WorkTransition.site_id == site_id)
    if sop_hand_off_status:
        query = query.where(WorkTransition.sop_hand_off_status == sop_hand_off_status)
    if guided_phase_status:
        query = query.where(WorkTransition.guided_phase_status == guided_phase_status)
    if unguided_phase_status:
        query = query.where(WorkTransition.unguided_phase_status == unguided_phase_status)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)
    
    # Apply pagination
    offset = (pagination.page - 1) * pagination.page_size
    query = query.order_by(WorkTransition.id.desc()).offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query)
    transitions = result.scalars().all()
    
    items = [
        WorkTransitionListItem(
            id=t.id,
            data_gathering_id=t.data_gathering_id,
            activity_details_level_4=t.activity_details_level_4,
            current_owner_name=t.current_owner_name,
            future_owner_name=t.future_owner_name,
            sop_hand_off_status=t.sop_hand_off_status,
            guided_phase_status=t.guided_phase_status,
            unguided_phase_status=t.unguided_phase_status
        )
        for t in transitions
    ]
    
    return PaginatedResponse(
        total=total or 0,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=(total + pagination.page_size - 1) // pagination.page_size if total else 0,
        items=items
    )


@router.get("/{transition_id}", response_model=WorkTransitionResponse)
async def get_work_transition(
    transition_id: int,
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get work transition by ID
    """
    result = await db.execute(
        select(WorkTransition)
        .options(
            joinedload(WorkTransition.site),
            joinedload(WorkTransition.current_owner),
            joinedload(WorkTransition.future_owner)
        )
        .where(WorkTransition.id == transition_id)
    )
    transition = result.scalar_one_or_none()
    
    if not transition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Work transition not found"
        )
    
    return WorkTransitionResponse(
        **transition.__dict__,
        site_name=transition.site.site_name if transition.site else None
    )


@router.post("", response_model=WorkTransitionResponse, status_code=status.HTTP_201_CREATED)
async def create_work_transition(
    transition: WorkTransitionCreate,
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create work transition
    """
    # Get activity
    result = await db.execute(
        select(ActivityCentralRepository).where(ActivityCentralRepository.id == transition.activity_id)
    )
    activity = result.scalar_one_or_none()
    
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    
    # Get future owner
    result = await db.execute(
        select(Employee).where(Employee.id == transition.future_owner_id)
    )
    future_owner = result.scalar_one_or_none()
    
    if not future_owner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Future owner not found"
        )
    
    # Create transition with activity snapshot
    db_transition = WorkTransition(
        **transition.model_dump(),
        data_gathering_id=activity.data_gathering_id,
        activity_details_level_4=activity.activity_level_4,
        site_id=activity.site_id,
        segment=activity.segment,
        region=activity.region,
        current_owner_id=activity.current_owner_id,
        current_owner_email=activity.current_owner_email,
        current_owner_name=activity.current_owner.employee_name if activity.current_owner else None,
        future_owner_name=future_owner.employee_name,
        sop_link=activity.sop_link,
        frequency=activity.frequency,
        workday_kpi=activity.workday_kpi
    )
    
    # Mark activity as in transition
    activity.in_transition_scope = True
    
    db.add(db_transition)
    await db.commit()
    await db.refresh(db_transition)
    
    return WorkTransitionResponse(**db_transition.__dict__)


@router.put("/{transition_id}", response_model=WorkTransitionResponse)
async def update_work_transition(
    transition_id: int,
    transition: WorkTransitionUpdate,
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update work transition phases
    """
    result = await db.execute(
        select(WorkTransition).where(WorkTransition.id == transition_id)
    )
    db_transition = result.scalar_one_or_none()
    
    if not db_transition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Work transition not found"
        )
    
    # Update fields
    update_data = transition.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_transition, field, value)
    
    await db.commit()
    await db.refresh(db_transition)
    
    return WorkTransitionResponse(**db_transition.__dict__)


@router.delete("/{transition_id}", response_model=MessageResponse)
async def delete_work_transition(
    transition_id: int,
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete work transition and remove from transition scope
    """
    result = await db.execute(
        select(WorkTransition).where(WorkTransition.id == transition_id)
    )
    transition = result.scalar_one_or_none()
    
    if not transition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Work transition not found"
        )
    
    # Mark activity as not in transition
    result = await db.execute(
        select(ActivityCentralRepository).where(ActivityCentralRepository.id == transition.activity_id)
    )
    activity = result.scalar_one_or_none()
    if activity:
        activity.in_transition_scope = False
    
    await db.delete(transition)
    await db.commit()
    
    return MessageResponse(message="Work transition deleted successfully")

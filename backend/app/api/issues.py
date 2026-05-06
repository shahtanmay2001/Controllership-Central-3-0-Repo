"""
Issue Log API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import joinedload

from app.core.database import get_db
from app.models import IssueLog, ActivityCentralRepository, Employee
from app.schemas.issue import (
    IssueLogCreate,
    IssueLogUpdate,
    IssueLogResponse,
    IssueLogListItem,
)
from app.schemas.base import PaginatedResponse, MessageResponse, PaginationParams
from app.api.dependencies import get_current_user, get_pagination_params

router = APIRouter(prefix="/issues", tags=["Issues"])


@router.get("", response_model=PaginatedResponse)
async def list_issues(
    issue_status: str = Query(None),
    severity: str = Query(None),
    resolution_owner_id: int = Query(None),
    pagination: PaginationParams = Depends(get_pagination_params),
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List issues with filtering
    """
    query = select(IssueLog).options(
        joinedload(IssueLog.resolution_owner)
    )
    
    if issue_status:
        query = query.where(IssueLog.issue_status == issue_status)
    if severity:
        query = query.where(IssueLog.severity == severity)
    if resolution_owner_id:
        query = query.where(IssueLog.resolution_owner_id == resolution_owner_id)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)
    
    # Apply pagination
    offset = (pagination.page - 1) * pagination.page_size
    query = query.order_by(IssueLog.id.desc()).offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query)
    issues = result.scalars().all()
    
    items = [
        IssueLogListItem(
            id=i.id,
            issue_type=i.issue_type,
            severity=i.severity,
            issue_status=i.issue_status,
            requestor_name=i.requestor_name,
            resolution_owner_email=i.resolution_owner_email,
            created_at=i.created_at
        )
        for i in issues
    ]
    
    return PaginatedResponse(
        total=total or 0,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=(total + pagination.page_size - 1) // pagination.page_size if total else 0,
        items=items
    )


@router.get("/{issue_id}", response_model=IssueLogResponse)
async def get_issue(
    issue_id: int,
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get issue by ID
    """
    result = await db.execute(
        select(IssueLog)
        .options(joinedload(IssueLog.resolution_owner))
        .where(IssueLog.id == issue_id)
    )
    issue = result.scalar_one_or_none()
    
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )
    
    return IssueLogResponse(**issue.__dict__)


@router.post("", response_model=IssueLogResponse, status_code=status.HTTP_201_CREATED)
async def create_issue(
    issue: IssueLogCreate,
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create new issue
    """
    # Get activity if provided
    if issue.activity_id:
        result = await db.execute(
            select(ActivityCentralRepository).where(ActivityCentralRepository.id == issue.activity_id)
        )
        activity = result.scalar_one_or_none()
        if activity:
            db_issue = IssueLog(
                **issue.model_dump(),
                data_gathering_id=activity.data_gathering_id,
                activity_details_level_4=activity.activity_level_4,
                issue_status='Submitted'
            )
        else:
            db_issue = IssueLog(**issue.model_dump(), issue_status='Submitted')
    else:
        db_issue = IssueLog(**issue.model_dump(), issue_status='Submitted')
    
    db.add(db_issue)
    await db.commit()
    await db.refresh(db_issue)
    
    return IssueLogResponse(**db_issue.__dict__)


@router.put("/{issue_id}", response_model=IssueLogResponse)
async def update_issue(
    issue_id: int,
    issue: IssueLogUpdate,
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update issue
    """
    result = await db.execute(
        select(IssueLog).where(IssueLog.id == issue_id)
    )
    db_issue = result.scalar_one_or_none()
    
    if not db_issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )
    
    update_data = issue.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_issue, field, value)
    
    await db.commit()
    await db.refresh(db_issue)
    
    return IssueLogResponse(**db_issue.__dict__)

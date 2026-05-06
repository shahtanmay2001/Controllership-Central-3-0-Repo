"""
FastAPI dependencies
Reusable dependencies for API endpoints
"""
from typing import AsyncGenerator, Optional
from fastapi import Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user_email, is_super_user
from app.schemas.auth import UserContext
from app.schemas.base import PaginationParams


async def get_current_user(
    user_email: str = Depends(get_current_user_email),
    db: AsyncSession = Depends(get_db)
) -> UserContext:
    """
    Get current user context from JWT token
    """
    # Check if user is super user
    is_admin = is_super_user(user_email)
    
    return UserContext(
        email=user_email,
        is_super_user=is_admin
    )


async def require_admin(
    user: UserContext = Depends(get_current_user)
) -> UserContext:
    """
    Require super user/admin access
    """
    if not user.is_super_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return user


def get_pagination_params(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100000, description="Items per page"),
    sort_by: Optional[str] = Query(None, description="Sort field"),
    sort_order: str = Query("asc", regex="^(asc|desc)$", description="Sort order")
) -> PaginationParams:
    """
    Get pagination parameters from query params
    """
    return PaginationParams(
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order
    )

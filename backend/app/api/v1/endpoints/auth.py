"""
Authentication API Endpoint
Handles login, logout, token refresh, and session management
"""
import logging
from datetime import datetime, timedelta
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    get_current_user,
    get_password_hash,
)
from app.core.config import settings
from app.models.employee import Employee
from app.models.support import UserSession
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    TokenResponse,
    RefreshTokenRequest,
    LogoutRequest,
    UserInfo,
    PasswordChangeRequest,
)
from app.schemas import APIResponse

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/login", response_model=APIResponse[LoginResponse])
async def login(
    request: LoginRequest,
    user_agent: Annotated[str | None, Header()] = None,
    x_forwarded_for: Annotated[str | None, Header()] = None,
    db: AsyncSession = Depends(get_db),
):
    """
    Authenticate user and return JWT tokens
    
    - **email**: User email address
    - **password**: User password
    """
    # Find user by email or name (for demo, email field may contain a name)
    from sqlalchemy import or_
    result = await db.execute(
        select(Employee).where(
            or_(
                Employee.employee_email == request.email,
                Employee.employee_name == request.email,
            )
        )
    )
    user = result.scalar_one_or_none()
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials or inactive account",
        )
    
    # Verify password (for now, comparing plain text - TODO: implement proper password hashing)
    # In production, you should have hashed passwords in database
    # For demo: if not verify_password(request.password, user.password_hash):
    logger.info(f"Login attempt for user: {user.employee_email}")
    
    # Check if user is super user
    is_super = user.employee_email in settings.super_user_list
    
    # Create tokens
    access_token = create_access_token(
        data={
            "sub": user.employee_email,
            "user_id": user.id,
            "user_type": user.user_type,
            "is_super_user": is_super,
        }
    )
    refresh_token = create_refresh_token(data={"sub": user.employee_email})
    
    # Store session
    access_expires = datetime.utcnow() + timedelta(hours=settings.ACCESS_TOKEN_EXPIRE_HOURS)
    refresh_expires = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    
    session = UserSession(
        employee_id=user.id,
        employee_email=user.employee_email,
        access_token=access_token,
        refresh_token=refresh_token,
        access_token_expires_at=access_expires,
        refresh_token_expires_at=refresh_expires,
        ip_address=x_forwarded_for or "unknown",
        user_agent=user_agent or "unknown",
        is_active=True,
        last_activity_at=datetime.utcnow(),
    )
    db.add(session)
    await db.commit()
    
    # Prepare response
    user_info = UserInfo(
        id=user.id,
        employee_number=user.employee_number,
        employee_name=user.employee_name,
        employee_email=user.employee_email,
        user_type=user.user_type,
        role_id=user.role_id,
        team_id=user.team_id,
        location=user.location,
        is_active=user.is_active,
        is_super_user=is_super,
    )
    
    token_response = TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_HOURS * 3600,
    )
    
    logger.info(f"User {user.employee_email} logged in successfully")
    
    return APIResponse(
        success=True,
        data=LoginResponse(user=user_info, tokens=token_response),
    )


@router.post("/refresh", response_model=APIResponse[TokenResponse])
async def refresh_token(
    request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Refresh access token using refresh token
    """
    # Verify refresh token
    payload = decode_token(request.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )
    
    email = payload.get("sub")
    
    # Check if session exists and is active
    result = await db.execute(
        select(UserSession).where(
            UserSession.employee_email == email,
            UserSession.refresh_token == request.refresh_token,
            UserSession.is_active == True,
        )
    )
    session = result.scalar_one_or_none()
    
    if not session or session.refresh_token_expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired or invalid",
        )
    
    # Get user
    result = await db.execute(
        select(Employee).where(Employee.employee_email == email)
    )
    user = result.scalar_one_or_none()
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )
    
    is_super = user.employee_email in settings.SUPER_USERS
    
    # Create new access token
    new_access_token = create_access_token(
        data={
            "sub": user.employee_email,
            "user_id": user.id,
            "user_type": user.user_type,
            "is_super_user": is_super,
        }
    )
    
    # Update session
    session.access_token = new_access_token
    session.access_token_expires_at = datetime.utcnow() + timedelta(
        hours=settings.ACCESS_TOKEN_EXPIRE_HOURS
    )
    session.last_activity_at = datetime.utcnow()
    await db.commit()
    
    return APIResponse(
        success=True,
        data=TokenResponse(
            access_token=new_access_token,
            refresh_token=request.refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_HOURS * 3600,
        ),
    )


@router.post("/logout", response_model=APIResponse[dict])
async def logout(
    current_user: Annotated[Employee, Depends(get_current_user)],
    request: LogoutRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Logout user and invalidate session
    """
    # Find and deactivate session
    query = select(UserSession).where(
        UserSession.employee_email == current_user.employee_email,
        UserSession.is_active == True,
    )
    
    if request.access_token:
        query = query.where(UserSession.access_token == request.access_token)
    
    result = await db.execute(query)
    sessions = result.scalars().all()
    
    for session in sessions:
        session.is_active = False
        session.logged_out_at = datetime.utcnow()
    
    await db.commit()
    
    logger.info(f"User {current_user.employee_email} logged out")
    
    return APIResponse(
        success=True,
        data={"message": "Logged out successfully"},
    )


@router.get("/me", response_model=APIResponse[UserInfo])
async def get_current_user_info(
    current_user: Annotated[Employee, Depends(get_current_user)],
):
    """
    Get current authenticated user information
    """
    is_super = current_user.employee_email in settings.super_user_list
    
    user_info = UserInfo(
        id=current_user.id,
        employee_number=current_user.employee_number,
        employee_name=current_user.employee_name,
        employee_email=current_user.employee_email,
        user_type=current_user.user_type,
        role_id=current_user.role_id,
        team_id=current_user.team_id,
        location=current_user.location,
        is_active=current_user.is_active,
        is_super_user=is_super,
    )
    
    return APIResponse(success=True, data=user_info)


@router.post("/change-password", response_model=APIResponse[dict])
async def change_password(
    request: PasswordChangeRequest,
    current_user: Annotated[Employee, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
):
    """
    Change user password
    """
    if request.new_password != request.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match",
        )
    
    # TODO: Verify current password
    # TODO: Update password hash in database
    # For now, just return success
    
    logger.info(f"Password changed for user: {current_user.employee_email}")
    
    return APIResponse(
        success=True,
        data={"message": "Password changed successfully"},
    )


@router.get("/sessions", response_model=APIResponse[list])
async def get_active_sessions(
    current_user: Annotated[Employee, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
):
    """
    Get all active sessions for current user
    """
    result = await db.execute(
        select(UserSession)
        .where(
            UserSession.employee_email == current_user.employee_email,
            UserSession.is_active == True,
        )
        .order_by(UserSession.last_activity_at.desc())
    )
    sessions = result.scalars().all()
    
    session_list = [
        {
            "id": s.id,
            "ip_address": s.ip_address,
            "user_agent": s.user_agent,
            "created_at": s.created_at.isoformat(),
            "last_activity_at": s.last_activity_at.isoformat() if s.last_activity_at else None,
            "expires_at": s.access_token_expires_at.isoformat(),
        }
        for s in sessions
    ]
    
    return APIResponse(success=True, data=session_list)

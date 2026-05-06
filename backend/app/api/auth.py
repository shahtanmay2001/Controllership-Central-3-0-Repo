"""
Authentication API endpoints
Login, refresh token, logout, password management
"""
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.models import Employee, UserSession
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
    ChangePasswordRequest,
)
from app.schemas.base import MessageResponse
from app.api.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse)
async def login(
    credentials: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Login with email and password
    Returns access token and refresh token
    """
    # Find user by email
    result = await db.execute(
        select(Employee).where(
            Employee.employee_email == credentials.email,
            Employee.is_active == True
        )
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Verify password
    if not user.password_hash or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Create tokens
    access_token, access_jti = create_access_token(user.employee_email)
    refresh_token, refresh_jti = create_refresh_token(user.employee_email)
    
    # Store session
    session = UserSession(
        user_email=user.employee_email,
        access_token_jti=access_jti,
        refresh_token_jti=refresh_jti,
        expires_at=datetime.utcnow() + timedelta(days=7),
        is_active=True
    )
    db.add(session)
    await db.commit()
    
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user_email=user.employee_email,
        user_name=user.employee_name,
        user_type=user.user_type
    )


@router.post("/refresh", response_model=RefreshTokenResponse)
async def refresh_token(
    request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Refresh access token using refresh token
    """
    # Decode refresh token
    payload = decode_token(request.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    user_email = payload.get("sub")
    refresh_jti = payload.get("jti")
    
    # Verify session exists and is active
    result = await db.execute(
        select(UserSession).where(
            UserSession.refresh_token_jti == refresh_jti,
            UserSession.is_active == True
        )
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session not found or expired"
        )
    
    # Create new access token
    access_token, access_jti = create_access_token(user_email)
    
    # Update session with new access token
    session.access_token_jti = access_jti
    session.last_activity = datetime.utcnow()
    await db.commit()
    
    return RefreshTokenResponse(access_token=access_token)


@router.post("/logout", response_model=MessageResponse)
async def logout(
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Logout - invalidate all sessions for current user
    """
    # Mark all user sessions as inactive
    result = await db.execute(
        select(UserSession).where(
            UserSession.user_email == user_email,
            UserSession.is_active == True
        )
    )
    sessions = result.scalars().all()
    
    for session in sessions:
        session.is_active = False
    
    await db.commit()
    
    return MessageResponse(message="Logged out successfully")


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    request: ChangePasswordRequest,
    user_email: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Change password for current user
    """
    # Get user
    result = await db.execute(
        select(Employee).where(Employee.employee_email == user_email)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Verify old password
    if not user.password_hash or not verify_password(request.old_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Update password
    user.password_hash = get_password_hash(request.new_password)
    await db.commit()
    
    return MessageResponse(message="Password changed successfully")

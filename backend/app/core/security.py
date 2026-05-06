"""
Controllership Central - Security & Authentication
JWT token handling and password hashing
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from types import SimpleNamespace
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# HTTP Bearer token scheme
security = HTTPBearer(auto_error=False)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Create JWT access token
    
    Args:
        data: Payload data (should include 'sub' with user email)
        expires_delta: Optional expiration time delta
    
    Returns:
        Encoded JWT token
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=settings.JWT_ACCESS_TOKEN_EXPIRE_HOURS)
    
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    
    return encoded_jwt


def create_refresh_token(data: Dict[str, Any]) -> str:
    """
    Create JWT refresh token
    
    Args:
        data: Payload data (should include 'sub' with user email)
    
    Returns:
        Encoded JWT token
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    
    return encoded_jwt


def decode_token(token: str) -> Dict[str, Any]:
    """
    Decode and verify JWT token
    
    Args:
        token: JWT token string
    
    Returns:
        Decoded payload
    
    Raises:
        HTTPException: If token is invalid or expired
    """
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError as e:
        logger.error(f"JWT decode error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Dependency to get current authenticated user from token.
    Returns a SimpleNamespace with Employee-like attributes so endpoint code
    can access current_user.employee_email, current_user.id, etc.
    Falls back to a demo user if no credentials provided (for demo mode).
    """
    if credentials is None:
        # Demo mode - return a default admin user
        return SimpleNamespace(
            id=1,
            employee_number="ADMIN001",
            employee_name="Demo Admin",
            employee_email="admin@eaton.com",
            user_type="Admin",
            role_id=None,
            team_id=None,
            location="Demo",
            is_active=True,
            is_super_user=True,
        )
    
    token = credentials.credentials
    payload = decode_token(token)
    
    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )
    
    email: str = payload.get("sub")
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )
    
    # Return a SimpleNamespace with Employee-like attributes
    return SimpleNamespace(
        id=payload.get("user_id"),
        employee_number=payload.get("employee_number", ""),
        employee_name=payload.get("employee_name", email.split("@")[0]),
        employee_email=email,
        user_type=payload.get("user_type", "User"),
        role_id=payload.get("role_id"),
        team_id=payload.get("team_id"),
        location=payload.get("location", ""),
        is_active=True,
        is_super_user=payload.get("is_super_user", False),
    )


async def get_current_super_user(current_user = Depends(get_current_user)):
    """
    Dependency to verify current user is a super user (admin)
    
    Args:
        current_user: Current authenticated user (SimpleNamespace)
    
    Returns:
        User object if super user
    
    Raises:
        HTTPException: If user is not a super user
    """
    email = current_user.employee_email
    
    if not current_user.is_super_user and email not in settings.super_user_list:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )
    
    return current_user


def is_super_user(email: str) -> bool:
    """
    Check if an email is in the super user list
    
    Args:
        email: User email address
    
    Returns:
        True if super user, False otherwise
    """
    return email in settings.super_user_list

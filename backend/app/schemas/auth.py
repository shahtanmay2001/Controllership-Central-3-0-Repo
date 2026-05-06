"""
Authentication Schemas
Login, token, and user response models
"""
from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime


class LoginRequest(BaseModel):
    """Login request payload"""
    email: str = Field(description="User email or employee name")
    password: str = Field(description="User password")


class TokenResponse(BaseModel):
    """JWT token response"""
    access_token: str = Field(description="JWT access token")
    refresh_token: str = Field(description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(description="Token expiration time in seconds")


class RefreshTokenRequest(BaseModel):
    """Refresh token request"""
    refresh_token: str = Field(description="Refresh token")


class UserInfo(BaseModel):
    """User information from token"""
    id: int
    employee_number: str
    employee_name: str
    employee_email: str
    user_type: Optional[str] = None
    role_id: Optional[int] = None
    team_id: Optional[int] = None
    location: Optional[str] = None
    is_active: bool
    is_super_user: bool = Field(default=False, description="Whether user is a super user")
    
    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    """Combined login response with token and user info"""
    user: UserInfo
    tokens: TokenResponse


class LogoutRequest(BaseModel):
    """Logout request"""
    access_token: Optional[str] = Field(default=None, description="Access token to invalidate")
    refresh_token: Optional[str] = Field(default=None, description="Refresh token to invalidate")


class PasswordChangeRequest(BaseModel):
    """Password change request"""
    current_password: str = Field(min_length=8, description="Current password")
    new_password: str = Field(min_length=8, description="New password")
    confirm_password: str = Field(min_length=8, description="Confirm new password")


class PasswordResetRequest(BaseModel):
    """Password reset request (admin only)"""
    employee_email: str = Field(description="Employee email to reset")
    new_password: str = Field(min_length=8, description="New password")


class SessionInfo(BaseModel):
    """User session information"""
    id: int
    employee_email: str
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    access_token_expires_at: datetime
    last_activity_at: Optional[datetime] = None
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

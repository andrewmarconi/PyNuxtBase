"""
Pydantic schemas for User API endpoints.
"""
from datetime import datetime
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserBase(BaseModel):
    """Base User schema with common fields."""

    username: str = Field(..., min_length=1, max_length=150, description="Login username")
    email: EmailStr = Field(..., description="User email address")
    name: str = Field(..., min_length=1, max_length=150, description="Full display name")
    avatar: Optional[str] = Field(None, max_length=200, description="URL to user avatar image")


class UserCreate(UserBase):
    """Schema for creating a new user."""

    password: str = Field(..., min_length=8, description="User password (minimum 8 characters)")
    is_staff: bool = Field(False, description="Can access Django admin interface")
    is_superuser: bool = Field(False, description="Has all permissions automatically")
    is_active: bool = Field(True, description="Account enabled/disabled flag")


class UserUpdate(BaseModel):
    """Schema for updating an existing user."""

    username: Optional[str] = Field(None, min_length=1, max_length=150)
    email: Optional[EmailStr] = None
    name: Optional[str] = Field(None, min_length=1, max_length=150)
    avatar: Optional[str] = Field(None, max_length=200)
    password: Optional[str] = Field(None, min_length=8)
    is_staff: Optional[bool] = None
    is_superuser: Optional[bool] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """Schema for User response (no password)."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(..., description="Unique identifier (UUID)")
    role_computed: Literal['admin', 'staff', 'user'] = Field(alias="role", description="User role (computed from permissions)")
    is_active: bool = Field(..., description="Account enabled/disabled")
    is_staff: bool = Field(..., description="Can access admin interface")
    is_superuser: bool = Field(..., description="Has all permissions")
    created_at: datetime = Field(..., description="When this user account was created")
    updated_at: datetime = Field(..., description="When this user account was last modified")
    last_login: Optional[datetime] = Field(None, description="Most recent successful login")

    @property
    def role(self) -> Literal['admin', 'staff', 'user']:
        """Compute role from permission flags."""
        if self.is_superuser:
            return 'admin'
        elif self.is_staff:
            return 'staff'
        else:
            return 'user'


class UserListResponse(BaseModel):
    """Schema for paginated user list response."""

    users: list[UserResponse] = Field(..., description="List of users")
    total: int = Field(..., description="Total number of users matching filters")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of users per page")
    pages: int = Field(..., description="Total number of pages")


class HealthResponse(BaseModel):
    """Schema for health check response."""

    status: str = Field(..., description="Service status")
    database: str = Field(..., description="Database connection status")

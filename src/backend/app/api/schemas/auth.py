"""
Pydantic schemas for Authentication API endpoints.
"""
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    """Schema for user registration request."""

    username: str = Field(..., min_length=1, max_length=150, description="Unique login username")
    email: EmailStr = Field(..., description="User email address")
    name: str = Field(..., min_length=1, max_length=150, description="Full display name")
    password: str = Field(..., min_length=8, description="Password (minimum 8 characters)")


class RegisterResponse(BaseModel):
    """Schema for user registration response."""

    id: UUID = Field(..., description="User ID")
    username: str = Field(..., description="Username")
    email: EmailStr = Field(..., description="Email address")
    name: str = Field(..., description="Display name")
    message: str = Field(default="User registered successfully", description="Response message")


class LoginRequest(BaseModel):
    """Schema for login request."""

    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class TokenResponse(BaseModel):
    """Schema for successful authentication response with tokens."""

    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Access token expiration in seconds")
    user: "UserInfoResponse" = Field(..., description="User information")


class UserInfoResponse(BaseModel):
    """Schema for user information in auth responses."""

    id: UUID = Field(..., description="User ID")
    username: str = Field(..., description="Username")
    email: EmailStr = Field(..., description="Email address")
    name: str = Field(..., description="Display name")
    role: str = Field(..., description="User role (admin, staff, or user)")


class RefreshTokenRequest(BaseModel):
    """Schema for refresh token request."""

    refresh_token: str = Field(..., description="Refresh token string")


class RefreshTokenResponse(BaseModel):
    """Schema for refresh token response."""

    access_token: str = Field(..., description="New JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Access token expiration in seconds")


class LogoutResponse(BaseModel):
    """Schema for logout response."""

    message: str = Field(default="Successfully logged out", description="Response message")


class UserMeResponse(BaseModel):
    """Schema for current user info response."""

    id: UUID = Field(..., description="User ID")
    username: str = Field(..., description="Username")
    email: EmailStr = Field(..., description="Email address")
    name: str = Field(..., description="Display name")
    role: str = Field(..., description="User role")
    is_active: bool = Field(..., description="Account active status")
    is_staff: bool = Field(..., description="Staff status")
    is_superuser: bool = Field(..., description="Superuser status")
    created_at: datetime = Field(..., description="Account creation timestamp")
    last_login: Optional[datetime] = Field(None, description="Last login timestamp")


class PasswordResetRequest(BaseModel):
    """Schema for password reset request (initiate)."""

    email: EmailStr = Field(..., description="Email address to send reset link")


class PasswordResetConfirmRequest(BaseModel):
    """Schema for password reset confirmation (with token)."""

    token: str = Field(..., description="Password reset request ID")
    plaintext_token: str = Field(..., description="Password reset plaintext token")
    new_password: str = Field(..., min_length=8, description="New password")


class PasswordResetResponse(BaseModel):
    """Schema for password reset response."""

    message: str = Field(default="Password reset email sent", description="Response message")


class PasswordChangeRequest(BaseModel):
    """Schema for password change request (authenticated)."""

    current_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=8, description="New password")


class PasswordChangeResponse(BaseModel):
    """Schema for password change response."""

    message: str = Field(default="Password changed successfully", description="Response message")


class ErrorResponse(BaseModel):
    """Schema for error responses."""

    detail: str = Field(..., description="Error message")


class ValidationErrorResponse(BaseModel):
    """Schema for validation error responses."""

    detail: list[dict] = Field(..., description="List of validation errors")


class EmailVerifyRequest(BaseModel):
    """Schema for email verification request."""

    token: str = Field(..., description="Email verification request ID")
    plaintext_token: str = Field(..., description="Email verification plaintext token")


class EmailVerifyResponse(BaseModel):
    """Schema for email verification response."""

    message: str = Field(..., description="Response message")
    detail: str = Field(..., description="Detailed message")

"""
Authentication API router.

Provides endpoints for registration, login, token refresh, logout, and password management.
"""
import os
from datetime import timedelta
from typing import Annotated

import django
import os
from asgiref.sync import sync_to_async
from django.conf import settings
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse

if not settings.configured:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.django_app.settings')
    django.setup()

from app.api.dependencies import get_current_user, get_rate_limit_info
from app.api.schemas.auth import (
    ErrorResponse,
    LoginRequest,
    LogoutResponse,
    PasswordChangeRequest,
    PasswordChangeResponse,
    PasswordResetConfirmRequest,
    PasswordResetRequest,
    PasswordResetResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
    RegisterRequest,
    RegisterResponse,
    TokenResponse,
    UserInfoResponse,
    UserMeResponse,
    ValidationErrorResponse,
)
from app.api.services.token_service import (
    authenticate_user_async,
    create_access_token,
    create_refresh_token,
    hash_password,
    validate_refresh_token,
)
from app.django_app.apps.auth.models import LoginAttempt, PasswordResetToken, RefreshToken
from app.django_app.apps.users.models import User


router = APIRouter(prefix='/api/v1/auth', tags=['Authentication'])


def get_client_ip(request: Request) -> str:
    """Extract client IP from request."""
    forwarded = request.headers.get('X-Forwarded-For')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.client.host if request.client else '0.0.0.0'


def get_user_role(user: User) -> str:
    """Get user role string."""
    if user.is_superuser:
        return 'admin'
    elif user.is_staff:
        return 'staff'
    return 'user'


@sync_to_async
def check_email_exists(email: str) -> bool:
    """Check if email exists."""
    return User.objects.filter(email=email).exists()


@sync_to_async
def check_username_exists(username: str) -> bool:
    """Check if username exists."""
    return User.objects.filter(username=username).exists()


@sync_to_async
def create_user(username: str, email: str, name: str, password: str) -> User:
    """Create a new user."""
    return User.objects.create(
        username=username,
        email=email,
        name=name,
        password=hash_password(password),
        is_active=True,
    )


@sync_to_async
def get_user_by_id(user_id: str) -> User | None:
    """Get user by ID."""
    try:
        return User.objects.get(id=user_id)
    except User.DoesNotExist:
        return None


@sync_to_async
def get_user_by_email(email: str) -> User | None:
    """Get user by email."""
    try:
        return User.objects.get(email=email)
    except User.DoesNotExist:
        return None


@sync_to_async
def update_user_last_login(user: User) -> None:
    """Update user's last login time."""
    from django.utils import timezone
    user.last_login = timezone.now()
    user.save(update_fields=['last_login'])


@sync_to_async
def update_user_password(user: User, new_password: str) -> None:
    """Update user's password."""
    user.password = hash_password(new_password)
    user.save(update_fields=['password'])


@sync_to_async
def revoke_all_user_refresh_tokens(user: User) -> None:
    """Revoke all refresh tokens for a user."""
    RefreshToken.objects.filter(user=user).update(is_revoked=True)


@sync_to_async
def get_refresh_token_by_id(token_id: str) -> RefreshToken | None:
    """Get refresh token by ID."""
    try:
        return RefreshToken.objects.get(token_id=token_id)
    except RefreshToken.DoesNotExist:
        return None


@sync_to_async
def create_refresh_token_record(user: User, expires_delta: timedelta, ip_address: str | None, user_agent: str) -> RefreshToken:
    """Create a refresh token record."""
    return RefreshToken.create_for_user(
        user=user,
        expires_delta=expires_delta,
        ip_address=ip_address,
        user_agent=user_agent,
    )


@sync_to_async
def revoke_refresh_token(refresh_token: RefreshToken) -> None:
    """Revoke a refresh token."""
    refresh_token.revoke()


@sync_to_async
def get_password_reset_token(token_id: str) -> PasswordResetToken | None:
    """Get password reset token by ID."""
    try:
        return PasswordResetToken.objects.get(token_id=token_id)
    except PasswordResetToken.DoesNotExist:
        return None


@sync_to_async
def create_password_reset_token_record(user: User, expires_delta: timedelta, ip_address: str | None) -> PasswordResetToken:
    """Create a password reset token record."""
    return PasswordResetToken.create_for_user(
        user=user,
        expires_delta=expires_delta,
        ip_address=ip_address,
    )


@sync_to_async
def mark_password_reset_token_used(reset_token: PasswordResetToken) -> None:
    """Mark password reset token as used."""
    reset_token.mark_used()


@sync_to_async
def record_login_attempt(email: str, success: bool, ip_address: str, user: User | None = None, user_agent: str = '') -> None:
    """Record a login attempt."""
    LoginAttempt.record_attempt(
        email=email,
        success=success,
        ip_address=ip_address,
        user=user,
        user_agent=user_agent,
    )


@sync_to_async
def get_failed_login_count(email: str, minutes: int = 15) -> int:
    """Get failed login count for email."""
    return LoginAttempt.get_recent_failed_count(email, minutes=minutes)


@sync_to_async
def get_failed_login_count_by_ip(ip_address: str, minutes: int = 15) -> int:
    """Get failed login count for IP."""
    return LoginAttempt.get_recent_failed_count_by_ip(ip_address, minutes=minutes)


@router.post(
    '/register',
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {'model': ValidationErrorResponse, 'description': 'Validation error'},
        409: {'model': ErrorResponse, 'description': 'User already exists'},
    },
)
async def register(request: RegisterRequest, req: Request) -> RegisterResponse:
    """Register a new user account."""
    email = request.email.lower().strip()
    username = request.username.strip()

    if await check_email_exists(email):
        raise HTTPException(status_code=409, detail='Email already registered')

    if await check_username_exists(username):
        raise HTTPException(status_code=409, detail='Username already taken')

    user = await create_user(username, email, request.name.strip(), request.password)

    return RegisterResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        name=user.name,
        message='User registered successfully',
    )


@router.post(
    '/login',
    response_model=TokenResponse,
    responses={
        401: {'model': ErrorResponse, 'description': 'Invalid credentials'},
        429: {'model': ErrorResponse, 'description': 'Too many login attempts'},
    },
)
async def login(request: LoginRequest, req: Request) -> TokenResponse:
    """Authenticate user and return JWT tokens."""
    email = request.email.lower().strip()
    ip_address = get_client_ip(req)
    user_agent = req.headers.get('User-Agent', '')

    await record_login_attempt(
        email=email,
        success=False,
        ip_address=ip_address,
        user_agent=user_agent,
    )

    failed_count = await get_failed_login_count(email, minutes=15)
    if failed_count >= 5:
        raise HTTPException(
            status_code=429,
            detail='Too many failed login attempts. Please try again in 15 minutes.',
        )

    failed_ip_count = await get_failed_login_count_by_ip(ip_address, minutes=15)
    if failed_ip_count >= 10:
        raise HTTPException(
            status_code=429,
            detail='Too many failed login attempts from this IP. Please try again in 15 minutes.',
        )

    user = await authenticate_user_async(email, request.password)
    if user is None:
        raise HTTPException(status_code=401, detail='Invalid email or password')

    await record_login_attempt(
        email=email,
        success=True,
        ip_address=ip_address,
        user=user,
        user_agent=user_agent,
    )

    await update_user_last_login(user)

    expires_minutes = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', '15'))
    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)

    await create_refresh_token_record(
        user=user,
        expires_delta=timedelta(days=int(os.getenv('REFRESH_TOKEN_EXPIRE_DAYS', '7'))),
        ip_address=ip_address,
        user_agent=user_agent,
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type='bearer',
        expires_in=expires_minutes * 60,
        user=UserInfoResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            name=user.name,
            role=get_user_role(user),
        ),
    )


@router.post(
    '/refresh',
    response_model=RefreshTokenResponse,
    responses={
        401: {'model': ErrorResponse, 'description': 'Invalid or expired refresh token'},
    },
)
async def refresh_token(request: RefreshTokenRequest) -> RefreshTokenResponse:
    """Refresh access token using a valid refresh token."""
    payload = validate_refresh_token(request.refresh_token)
    if payload is None:
        raise HTTPException(status_code=401, detail='Invalid or expired refresh token')

    user_id = payload['sub']
    user = await get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=401, detail='User not found')

    if not user.is_active:
        raise HTTPException(status_code=401, detail='User account is disabled')

    expires_minutes = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', '15'))
    new_access_token = create_access_token(user)

    return RefreshTokenResponse(
        access_token=new_access_token,
        token_type='bearer',
        expires_in=expires_minutes * 60,
    )


@router.post('/logout', response_model=LogoutResponse)
async def logout(request: Request, user: User = Depends(get_current_user)) -> LogoutResponse:
    """Logout user and invalidate refresh token."""
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        token = auth_header[7:]
        payload = validate_refresh_token(token)
        if payload:
            token_id = payload.get('sub')
            refresh_token = await get_refresh_token_by_id(token_id)
            if refresh_token:
                await revoke_refresh_token(refresh_token)

    return LogoutResponse(message='Successfully logged out')


@router.get('/me', response_model=UserMeResponse)
async def get_current_user_info(user: User = Depends(get_current_user)) -> UserMeResponse:
    """Get current authenticated user's information."""
    return UserMeResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        name=user.name,
        role=get_user_role(user),
        is_active=user.is_active,
        is_staff=user.is_staff,
        is_superuser=user.is_superuser,
        created_at=user.created_at,
        last_login=user.last_login,
    )


@router.post(
    '/password/reset',
    response_model=PasswordResetResponse,
    responses={
        404: {'model': ErrorResponse, 'description': 'Email not found'},
    },
)
async def request_password_reset(request: PasswordResetRequest) -> PasswordResetResponse:
    """Initiate password reset process for a user."""
    email = request.email.lower().strip()
    user = await get_user_by_email(email)

    if user is not None:
        await create_password_reset_token_record(
            user=user,
            expires_delta=timedelta(hours=1),
            ip_address=None,
        )

    return PasswordResetResponse(message='If an account exists with this email, a password reset link has been sent.')


@router.post(
    '/password/reset/confirm',
    response_model=PasswordResetResponse,
    responses={
        400: {'model': ErrorResponse, 'description': 'Invalid or expired token'},
    },
)
async def confirm_password_reset(request: PasswordResetConfirmRequest) -> PasswordResetResponse:
    """Confirm password reset with token and set new password."""
    reset_token = await get_password_reset_token(request.token)
    if reset_token is None or not reset_token.is_valid():
        raise HTTPException(status_code=400, detail='Invalid or expired reset token')

    user = reset_token.user
    await update_user_password(user, request.new_password)
    await mark_password_reset_token_used(reset_token)

    return PasswordResetResponse(message='Password has been reset successfully')


@router.post(
    '/password/change',
    response_model=PasswordChangeResponse,
    responses={
        400: {'model': ErrorResponse, 'description': 'Invalid current password'},
    },
)
async def change_password(
    request: PasswordChangeRequest,
    user: User = Depends(get_current_user),
) -> PasswordChangeResponse:
    """Change password for authenticated user."""
    from app.api.services.token_service import verify_password

    if not verify_password(request.current_password, user.password):
        raise HTTPException(status_code=400, detail='Current password is incorrect')

    await update_user_password(user, request.new_password)
    await revoke_all_user_refresh_tokens(user)

    return PasswordChangeResponse(message='Password changed successfully')

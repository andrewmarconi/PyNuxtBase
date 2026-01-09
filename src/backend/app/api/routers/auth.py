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
    EmailVerifyRequest,
    EmailVerifyResponse,
)
from app.api.services.email_service import send_password_reset_email, send_email_verification_email
from app.api.services.token_service import (
    authenticate_user_async,
    create_access_token,
    create_refresh_token,
    hash_password,
    validate_refresh_token,
)
from app.django_app.apps.auth.models import (
    EmailVerification,
    LoginAttempt,
    PasswordResetRequest as DjangoPasswordResetRequest,
    PasswordResetToken,
    RefreshToken,
)
from app.django_app.apps.users.models import User


router = APIRouter(prefix='/v1/auth', tags=['Authentication'])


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
        return User.objects.get(id=user_id)  # type: ignore[arg-type]
    except User.DoesNotExist:  # type: ignore[attr-defined]
        return None


@sync_to_async
def get_user_by_email(email: str) -> User | None:
    """Get user by email."""
    try:
        return User.objects.get(email=email)  # type: ignore[arg-type]
    except User.DoesNotExist:  # type: ignore[attr-defined]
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


@sync_to_async
def create_password_reset_request(user: User, ip_address: str | None, user_agent: str) -> tuple[DjangoPasswordResetRequest, str]:
    """Create a password reset request with secure token."""
    return DjangoPasswordResetRequest.create_for_user(
        user=user,
        ip_address=ip_address,
        user_agent=user_agent,
    )


@sync_to_async
def get_password_reset_request_by_id(request_id: str) -> DjangoPasswordResetRequest | None:
    """Get password reset request by ID."""
    try:
        return DjangoPasswordResetRequest.objects.get(id=request_id)
    except DjangoPasswordResetRequest.DoesNotExist:
        return None


@sync_to_async
def mark_password_reset_request_used(reset_request: DjangoPasswordResetRequest) -> None:
    """Mark password reset request as used."""
    reset_request.mark_as_used()


@sync_to_async
def create_email_verification(user: User, ip_address: str | None, user_agent: str) -> tuple[EmailVerification, str]:
    """Create an email verification request with secure token."""
    return EmailVerification.create_for_user(
        user=user,
        ip_address=ip_address,
        user_agent=user_agent,
    )


@sync_to_async
def get_email_verification_by_id(verification_id: str) -> EmailVerification | None:
    """Get email verification by ID."""
    try:
        return EmailVerification.objects.get(id=verification_id)
    except EmailVerification.DoesNotExist:
        return None


@sync_to_async
def mark_email_verification_verified(verification: EmailVerification) -> None:
    """Mark email verification as verified."""
    verification.mark_as_verified()


@sync_to_async
def update_user_email_verified(user: User, verified: bool) -> None:
    """Update user's email verification status."""
    from django.utils import timezone
    user.email_verified = verified
    if verified:
        user.email_verified_at = timezone.now()
    else:
        user.email_verified_at = None
    user.save(update_fields=['email_verified', 'email_verified_at'])


@sync_to_async
def get_pending_email_verification(user: User) -> EmailVerification | None:
    """Get the most recent pending email verification for a user."""
    try:
        return EmailVerification.objects.filter(user=user, is_verified=False).order_by('-created_at').first()
    except EmailVerification.DoesNotExist:
        return None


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


@router.post('/password/reset/request')
async def request_password_reset(request: PasswordResetRequest, http_request: Request) -> dict:
    """Initiate password reset process for a user."""
    email = request.email.lower().strip()
    user = await get_user_by_email(email)

    if user is not None:
        ip_address = get_client_ip(http_request)
        user_agent = http_request.headers.get('User-Agent', '')
        reset_request, plaintext_token = await create_password_reset_request(
            user=user,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        reset_link = f"{os.getenv('FRONTEND_URL', 'http://localhost:3000')}/auth/reset-password?token={reset_request.id}&t={plaintext_token}"
        send_password_reset_email(
            to_email=user.email,
            reset_link=reset_link,
            user_name=user.name,
        )

    return {'message': 'If an account exists with this email, a password reset link has been sent.'}


@router.post(
    '/password/reset/confirm',
    response_model=None,
    responses={
        400: {'model': ErrorResponse, 'description': 'Invalid or expired token'},
    },
)
async def confirm_password_reset(request: PasswordResetConfirmRequest) -> dict:
    """Confirm password reset with token and set new password."""
    reset_request = await get_password_reset_request_by_id(request.token)
    if reset_request is None or not reset_request.is_valid():
        raise HTTPException(status_code=400, detail='Invalid or expired reset token')

    if not reset_request.verify_token(request.plaintext_token):
        raise HTTPException(status_code=400, detail='Invalid reset token')

    user = reset_request.user
    await update_user_password(user, request.new_password)
    await mark_password_reset_request_used(reset_request)

    return {'message': 'Password has been reset successfully'}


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


@router.post(
    '/email/verify',
    response_model=None,
    responses={
        400: {'model': ErrorResponse, 'description': 'Invalid or expired token'},
    },
)
async def verify_email(request: EmailVerifyRequest) -> dict:
    """Verify email address with token."""
    verification = await get_email_verification_by_id(request.token)
    if verification is None or not verification.is_valid():
        raise HTTPException(status_code=400, detail='Invalid or expired verification token')

    if not verification.verify_token(request.plaintext_token):
        raise HTTPException(status_code=400, detail='Invalid verification token')

    user = verification.user

    # Check if this is an email change verification
    is_email_change = verification.email.lower() != user.email.lower()

    if is_email_change:
        # Update user's email to the new verified email
        @sync_to_async
        def update_user_email():
            # Check if new email is already in use by another user
            if User.objects.filter(email__iexact=verification.email).exclude(id=user.id).exists():
                raise HTTPException(status_code=400, detail='Email is already in use by another user')

            user.email = verification.email
            user.email_verified = True
            user.email_verified_at = datetime.now(timezone.utc)
            user.save()

        await update_user_email()
        await mark_email_verification_verified(verification)

        return {
            'message': 'Email changed successfully',
            'detail': f'Your email has been updated to {verification.email}',
        }
    else:
        # Regular email verification
        await update_user_email_verified(user, True)
        await mark_email_verification_verified(verification)

        return {
            'message': 'Email verified successfully',
            'detail': 'Your email address has been confirmed',
        }


@router.post(
    '/email/verification/resend',
    responses={
        400: {'model': ErrorResponse, 'description': 'Email already verified'},
        401: {'model': ErrorResponse, 'description': 'Authentication required'},
    },
)
async def resend_verification_email(req: Request, user: User = Depends(get_current_user)) -> dict:
    """Resend verification email to authenticated user."""
    if user.email_verified:
        raise HTTPException(status_code=400, detail='Email is already verified')

    ip_address = get_client_ip(req)
    user_agent = req.headers.get('User-Agent', '')
    verification, plaintext_token = await create_email_verification(
        user=user,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    verification_link = f"{os.getenv('FRONTEND_URL', 'http://localhost:3000')}/auth/verify-email?token={verification.id}&t={plaintext_token}"
    send_email_verification_email(
        to_email=user.email,
        verification_link=verification_link,
        user_name=user.name,
    )

    return {
        'message': 'Verification email sent',
        'detail': 'Please check your email for the verification link',
        'email': user.email,
    }


@router.get(
    '/email/status',
    responses={
        401: {'model': ErrorResponse, 'description': 'Authentication required'},
    },
)
async def get_email_verification_status(user: User = Depends(get_current_user)) -> dict:
    """Get email verification status for authenticated user."""
    return {
        'email': user.email,
        'is_verified': user.email_verified,
        'verified_at': user.email_verified_at.isoformat() if user.email_verified_at else None,
        'pending_verification': False,
        'verification_sent_at': None,
    }

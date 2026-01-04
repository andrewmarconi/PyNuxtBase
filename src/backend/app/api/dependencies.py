"""
Shared dependencies for FastAPI endpoints.
"""
import os
from typing import Generator, TypedDict

import django
from django.conf import settings
from fastapi import Depends, HTTPException, Request, status

if not settings.configured:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.django_app.settings')
    django.setup()

from app.api.services.token_service import validate_access_token
from app.django_app.apps.users.models import User


class RateLimitInfo(TypedDict):
    """Rate limiting information."""
    remaining: int
    limit: int


def get_db() -> Generator[None, None, None]:
    """
    Database session dependency for FastAPI.

    Since we're using Django ORM, we don't need SQLAlchemy sessions.
    This is a placeholder for dependency injection pattern.
    Django handles DB connections automatically.
    """
    try:
        yield
    finally:
        pass


def get_current_user(request: Request) -> User:
    """
    Get the current authenticated user from JWT token.

    Raises:
        HTTPException: If no valid token is provided or user is not found.
    """
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Not authenticated',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    token = auth_header[7:]
    payload = validate_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Invalid or expired token',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    user_id = payload.get('sub')
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='User not found',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='User account is disabled',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    return user


def get_optional_user(request: Request) -> User | None:
    """
    Get the current user if authenticated, otherwise return None.

    This is useful for endpoints that work with or without authentication.
    """
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return None

    token = auth_header[7:]
    payload = validate_access_token(token)

    if payload is None:
        return None

    user_id = payload.get('sub')
    try:
        user = User.objects.get(id=user_id)
        if user.is_active:
            return user
    except User.DoesNotExist:
        pass

    return None


def get_rate_limit_info(request: Request) -> RateLimitInfo:
    """
    Get rate limit information from request headers.

    This is a placeholder for actual rate limiting implementation.
    """
    return RateLimitInfo(remaining=100, limit=100)

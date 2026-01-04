"""
JWT Token service for authentication.

Handles token creation, validation, and revocation.
"""
from datetime import datetime, timedelta, timezone
from typing import TypedDict

import django
import os
from asgiref.sync import sync_to_async
from django.conf import settings

if not settings.configured:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.django_app.settings')
    django.setup()

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.django_app.apps.users.models import User


pwd_context = CryptContext(schemes=['pbkdf2_sha256'], deprecated='auto')


class TokenPayload(TypedDict):
    """JWT token payload structure."""
    sub: str
    exp: int
    iat: int
    type: str
    email: str


class TokenPair(TypedDict):
    """Access and refresh token pair."""
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int


ALGORITHM = 'HS256'


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash."""
    return pwd_context.verify(plain_password, hashed_password)


def hash_password(password: str) -> str:
    """Hash a password for storing."""
    return pwd_context.hash(password)


def create_access_token(user: User, expires_delta: timedelta | None = None) -> str:
    """Create a JWT access token for the user."""
    if expires_delta is None:
        expires_minutes = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', '15'))
        expires_delta = timedelta(minutes=expires_minutes)

    expire = datetime.now(timezone.utc) + expires_delta

    payload = {
        'sub': str(user.id),
        'exp': int(expire.timestamp()),
        'iat': int(datetime.now(timezone.utc).timestamp()),
        'type': 'access',
        'email': user.email,
    }

    secret_key = os.getenv('JWT_SECRET_KEY')
    return jwt.encode(payload, secret_key, algorithm=ALGORITHM)


def create_refresh_token(user: User, expires_delta: timedelta | None = None) -> str:
    """Create a JWT refresh token for the user."""
    if expires_delta is None:
        expires_days = int(os.getenv('REFRESH_TOKEN_EXPIRE_DAYS', '7'))
        expires_delta = timedelta(days=expires_days)

    expire = datetime.now(timezone.utc) + expires_delta

    payload = {
        'sub': str(user.id),
        'exp': int(expire.timestamp()),
        'iat': int(datetime.now(timezone.utc).timestamp()),
        'type': 'refresh',
        'email': user.email,
    }

    secret_key = os.getenv('JWT_SECRET_KEY')
    return jwt.encode(payload, secret_key, algorithm=ALGORITHM)


def decode_token(token: str) -> TokenPayload | None:
    """Decode and validate a JWT token."""
    try:
        secret_key = os.getenv('JWT_SECRET_KEY')
        payload = jwt.decode(token, secret_key, algorithms=[ALGORITHM])
        return payload  # type: ignore
    except JWTError:
        return None


def get_token_expiry(token: str) -> datetime | None:
    """Get the expiry datetime from a token."""
    payload = decode_token(token)
    if payload is None:
        return None
    return datetime.fromtimestamp(payload['exp'], tz=timezone.utc)


def validate_access_token(token: str) -> TokenPayload | None:
    """Validate an access token and return payload if valid."""
    payload = decode_token(token)
    if payload is None:
        return None
    if payload.get('type') != 'access':
        return None
    return payload  # type: ignore


def validate_refresh_token(token: str) -> TokenPayload | None:
    """Validate a refresh token and return payload if valid."""
    payload = decode_token(token)
    if payload is None:
        return None
    if payload.get('type') != 'refresh':
        return None
    return payload  # type: ignore


def authenticate_user(email: str, password: str) -> User | None:
    """Authenticate a user by email and password."""
    try:
        user = User.objects.get(email=email)
        if not user.is_active:
            return None
        if not verify_password(password, user.password):
            return None
        return user
    except User.DoesNotExist:
        return None


@sync_to_async
def authenticate_user_async(email: str, password: str) -> User | None:
    """Async version of authenticate_user."""
    return authenticate_user(email, password)

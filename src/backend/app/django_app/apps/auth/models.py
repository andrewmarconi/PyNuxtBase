"""
Authentication models for PyNuxtBase.

Provides refresh tokens, password reset tokens, and login attempt tracking.
"""

import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
from django.conf import settings
from django.db import models

from app.django_app.apps.users.models import User


class RefreshToken(models.Model):
    """JWT refresh token stored in database for revocation support."""

    token_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='refresh_tokens')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_revoked = models.BooleanField(default=False)
    is_used = models.BooleanField(default=False)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    class Meta:
        db_table = 'auth_refresh_tokens'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_revoked', 'is_used'], name='auth_refresh_user_idx'),
            models.Index(fields=['expires_at'], name='auth_refresh_exp_idx'),
        ]

    def __str__(self) -> str:
        return f'RefreshToken({self.token_id}, user={self.user.email})'

    @classmethod
    def create_for_user(cls, user: User, expires_delta: timedelta, ip_address: str | None = None, user_agent: str = '') -> 'RefreshToken':
        """Create a new refresh token for the given user."""
        expires_at = datetime.now(timezone.utc) + expires_delta
        return cls.objects.create(
            user=user,
            expires_at=expires_at,
            ip_address=ip_address,
            user_agent=user_agent,
        )

    def is_expired(self) -> bool:
        """Check if the token has expired."""
        return datetime.now(timezone.utc) > self.expires_at

    def revoke(self) -> None:
        """Mark the token as revoked."""
        self.is_revoked = True
        self.save(update_fields=['is_revoked'])

    def mark_used(self) -> None:
        """Mark the token as used."""
        self.is_used = True
        self.save(update_fields=['is_used'])


class PasswordResetToken(models.Model):
    """Password reset token for email-based password recovery."""

    token_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_reset_tokens')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        db_table = 'auth_password_reset_tokens'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_used'], name='auth_pwreset_user_idx'),
            models.Index(fields=['expires_at'], name='auth_pwreset_exp_idx'),
        ]

    def __str__(self) -> str:
        return f'PasswordResetToken({self.token_id}, user={self.user.email})'

    @classmethod
    def create_for_user(cls, user: User, expires_delta: timedelta, ip_address: str | None = None) -> 'PasswordResetToken':
        """Create a new password reset token for the given user."""
        expires_at = datetime.now(timezone.utc) + expires_delta
        return cls.objects.create(
            user=user,
            expires_at=expires_at,
            ip_address=ip_address,
        )

    def is_expired(self) -> bool:
        """Check if the token has expired."""
        return datetime.now(timezone.utc) > self.expires_at

    def is_valid(self) -> bool:
        """Check if the token is still valid (not expired and not used)."""
        return not self.is_used and not self.is_expired()

    def mark_used(self) -> None:
        """Mark the token as used."""
        self.is_used = True
        self.save(update_fields=['is_used'])


class LoginAttempt(models.Model):
    """Track login attempts for rate limiting and security monitoring."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField()
    user = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='login_attempts', null=True, blank=True)
    success = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)

    class Meta:
        db_table = 'auth_login_attempts'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email', 'created_at'], name='auth_login_email_idx'),
            models.Index(fields=['ip_address', 'created_at'], name='auth_login_ip_idx'),
        ]

    def __str__(self) -> str:
        status = 'success' if self.success else 'failed'
        return f'LoginAttempt({status}, email={self.email})'

    @classmethod
    def record_attempt(
        cls,
        email: str,
        success: bool,
        ip_address: str,
        user: User | None = None,
        user_agent: str = '',
    ) -> 'LoginAttempt':
        """Record a login attempt."""
        return cls.objects.create(
            email=email,
            user=user,
            success=success,
            ip_address=ip_address,
            user_agent=user_agent,
        )

    @classmethod
    def get_recent_failed_count(cls, email: str, minutes: int = 15) -> int:
        """Get the count of recent failed login attempts for an email."""
        from django.utils import timezone
        cutoff = timezone.now() - timedelta(minutes=minutes)
        return cls.objects.filter(email=email, success=False, created_at__gte=cutoff).count()

    @classmethod
    def get_recent_failed_count_by_ip(cls, ip_address: str, minutes: int = 15) -> int:
        """Get the count of recent failed login attempts from an IP."""
        from django.utils import timezone
        cutoff = timezone.now() - timedelta(minutes=minutes)
        return cls.objects.filter(ip_address=ip_address, success=False, created_at__gte=cutoff).count()


class PasswordResetRequest(models.Model):
    """
    Password reset request with secure token hashing.

    Tokens are hashed using bcrypt and never stored in plaintext.
    Tokens expire after 1 hour and are single-use only.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_reset_requests')
    token_hash = models.CharField(max_length=128, unique=True)
    email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    is_used = models.BooleanField(default=False)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    class Meta:
        db_table = 'auth_password_reset_requests'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at'], name='auth_pwreset_req_user_idx'),
            models.Index(fields=['email', 'created_at'], name='auth_pwreset_req_email_idx'),
            models.Index(fields=['expires_at', 'is_used'], name='auth_pwreset_req_valid_idx'),
            models.Index(fields=['created_at'], name='auth_pwreset_req_created_idx'),
        ]

    def __str__(self) -> str:
        return f'PasswordResetRequest({self.id}, user={self.user.email})'

    @classmethod
    def create_for_user(
        cls,
        user: User,
        ip_address: str | None = None,
        user_agent: str = ''
    ) -> tuple['PasswordResetRequest', str]:
        """
        Create a new password reset request for the given user.

        Returns:
            tuple: (PasswordResetRequest instance, plaintext token)
        """
        # Generate secure random token (256-bit entropy)
        plaintext_token = secrets.token_urlsafe(32)

        # Hash the token with bcrypt
        token_hash = bcrypt.hashpw(plaintext_token.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        # Token expires in 1 hour
        expires_at = datetime.now(timezone.utc) + timedelta(hours=1)

        request = cls.objects.create(
            user=user,
            token_hash=token_hash,
            email=user.email,
            expires_at=expires_at,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        return request, plaintext_token

    def verify_token(self, plaintext_token: str) -> bool:
        """
        Verify a plaintext token against the stored hash using constant-time comparison.

        Args:
            plaintext_token: The token to verify

        Returns:
            bool: True if token matches, False otherwise
        """
        try:
            return bcrypt.checkpw(plaintext_token.encode('utf-8'), self.token_hash.encode('utf-8'))
        except Exception:
            return False

    def is_expired(self) -> bool:
        """Check if the token has expired."""
        return datetime.now(timezone.utc) > self.expires_at

    def is_valid(self) -> bool:
        """Check if token is valid (not expired and not used)."""
        return not self.is_used and not self.is_expired()

    def mark_as_used(self) -> None:
        """Mark token as used and set used_at timestamp."""
        self.is_used = True
        self.used_at = datetime.now(timezone.utc)
        self.save(update_fields=['is_used', 'used_at'])

    @classmethod
    def get_recent_request_count(cls, email: str, hours: int = 1) -> int:
        """Get the count of recent password reset requests for an email (rate limiting)."""
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        return cls.objects.filter(email=email, created_at__gte=cutoff).count()


class EmailVerification(models.Model):
    """
    Email verification request with secure token hashing.

    Tokens are hashed using bcrypt and never stored in plaintext.
    Tokens expire after 24 hours and are single-use only.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='email_verifications')
    token_hash = models.CharField(max_length=128, unique=True)
    email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    verified_at = models.DateTimeField(null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    class Meta:
        db_table = 'auth_email_verifications'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at'], name='auth_email_ver_user_idx'),
            models.Index(fields=['email', 'created_at'], name='auth_email_ver_email_idx'),
            models.Index(fields=['expires_at', 'is_verified'], name='auth_email_ver_valid_idx'),
            models.Index(fields=['created_at'], name='auth_email_ver_created_idx'),
        ]

    def __str__(self) -> str:
        return f'EmailVerification({self.id}, user={self.user.email})'

    @classmethod
    def create_for_user(
        cls,
        user: User,
        email: str | None = None,
        ip_address: str | None = None,
        user_agent: str = ''
    ) -> tuple['EmailVerification', str]:
        """
        Create a new email verification for the given user.

        Args:
            user: User to verify
            email: Email to verify (defaults to user.email)
            ip_address: Request IP address
            user_agent: Request user agent

        Returns:
            tuple: (EmailVerification instance, plaintext token)
        """
        # Generate secure random token (256-bit entropy)
        plaintext_token = secrets.token_urlsafe(32)

        # Hash the token with bcrypt
        token_hash = bcrypt.hashpw(plaintext_token.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        # Token expires in 24 hours
        expires_at = datetime.now(timezone.utc) + timedelta(hours=24)

        verification = cls.objects.create(
            user=user,
            token_hash=token_hash,
            email=email or user.email,
            expires_at=expires_at,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        return verification, plaintext_token

    def verify_token(self, plaintext_token: str) -> bool:
        """
        Verify a plaintext token against the stored hash using constant-time comparison.

        Args:
            plaintext_token: The token to verify

        Returns:
            bool: True if token matches, False otherwise
        """
        try:
            return bcrypt.checkpw(plaintext_token.encode('utf-8'), self.token_hash.encode('utf-8'))
        except Exception:
            return False

    def is_expired(self) -> bool:
        """Check if the token has expired."""
        return datetime.now(timezone.utc) > self.expires_at

    def is_valid(self) -> bool:
        """Check if token is valid (not expired and not verified)."""
        return not self.is_verified and not self.is_expired()

    def mark_as_verified(self) -> None:
        """Mark email as verified and set verified_at timestamp."""
        self.is_verified = True
        self.verified_at = datetime.now(timezone.utc)
        self.save(update_fields=['is_verified', 'verified_at'])

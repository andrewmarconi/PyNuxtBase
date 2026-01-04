"""
Authentication models for PyNuxtBase.

Provides refresh tokens, password reset tokens, and login attempt tracking.
"""

import uuid
from datetime import datetime, timedelta, timezone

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

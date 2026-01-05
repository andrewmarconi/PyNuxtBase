"""
Django admin configuration for auth models.
"""

from django.contrib import admin

from app.django_app.apps.auth.models import (
    EmailVerification,
    LoginAttempt,
    PasswordResetRequest,
    PasswordResetToken,
    RefreshToken,
)


@admin.register(RefreshToken)
class RefreshTokenAdmin(admin.ModelAdmin):
    """Admin interface for RefreshToken model."""

    list_display = ['token_id', 'user', 'created_at', 'expires_at', 'is_revoked', 'is_used']
    list_filter = ['is_revoked', 'is_used', 'created_at']
    search_fields = ['user__email', 'user__username', 'token_id']
    readonly_fields = ['token_id', 'created_at', 'expires_at', 'user']
    raw_id_fields = ['user']


@admin.register(PasswordResetToken)
class PasswordResetTokenAdmin(admin.ModelAdmin):
    """Admin interface for PasswordResetToken model."""

    list_display = ['token_id', 'user', 'created_at', 'expires_at', 'is_used', 'ip_address']
    list_filter = ['is_used', 'created_at']
    search_fields = ['user__email', 'user__username', 'token_id', 'ip_address']
    readonly_fields = ['token_id', 'created_at', 'expires_at', 'user', 'ip_address']
    raw_id_fields = ['user']


@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):
    """Admin interface for LoginAttempt model."""

    list_display = ['id', 'email', 'success', 'created_at', 'ip_address']
    list_filter = ['success', 'created_at']
    search_fields = ['email', 'ip_address']
    readonly_fields = ['email', 'success', 'created_at', 'ip_address', 'user_agent']


@admin.register(PasswordResetRequest)
class PasswordResetRequestAdmin(admin.ModelAdmin):
    """Admin interface for PasswordResetRequest model."""

    list_display = ['id', 'user', 'email', 'created_at', 'expires_at', 'is_used', 'ip_address']
    list_filter = ['is_used', 'created_at']
    search_fields = ['user__email', 'user__username', 'email', 'ip_address']
    readonly_fields = ['id', 'user', 'token_hash', 'email', 'created_at', 'expires_at', 'used_at', 'ip_address', 'user_agent']
    raw_id_fields = ['user']
    ordering = ['-created_at']


@admin.register(EmailVerification)
class EmailVerificationAdmin(admin.ModelAdmin):
    """Admin interface for EmailVerification model."""

    list_display = ['id', 'user', 'email', 'created_at', 'expires_at', 'is_verified', 'ip_address']
    list_filter = ['is_verified', 'created_at']
    search_fields = ['user__email', 'user__username', 'email', 'ip_address']
    readonly_fields = ['id', 'user', 'token_hash', 'email', 'created_at', 'expires_at', 'verified_at', 'ip_address', 'user_agent']
    raw_id_fields = ['user']
    ordering = ['-created_at']

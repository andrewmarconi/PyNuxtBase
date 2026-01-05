"""
User model for PyNuxtBase with UUID primary key and RBAC support.
"""
import uuid
from datetime import datetime
from typing import Literal

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):  # type: ignore
    """
    Custom user model with UUID primary key and RBAC support.

    Extends Django's AbstractUser to inherit authentication functionality
    while using UUID as primary key instead of auto-increment integer.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_("Unique identifier (UUID)")
    )

    # Core fields (override AbstractUser defaults)
    username = models.CharField(
        _("username"),
        max_length=150,
        unique=True,
        help_text=_("Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only."),
        validators=[AbstractUser.username_validator],
        error_messages={
            "unique": _("A user with that username already exists."),
        },
    )

    email = models.EmailField(
        _("email address"),
        unique=True,
        help_text=_("Required. Must be a valid email address."),
        error_messages={
            "unique": _("A user with that email already exists."),
        },
    )

    name = models.CharField(
        _("full name"),
        max_length=150,
        help_text=_("User's full display name")
    )

    avatar = models.URLField(
        _("avatar"),
        max_length=200,
        blank=True,
        null=True,
        help_text=_("URL to user avatar image")
    )

    # Email verification fields
    email_verified = models.BooleanField(
        _("email verified"),
        default=False,
        help_text=_("Whether the user's email address has been verified")
    )

    email_verified_at = models.DateTimeField(
        _("email verified at"),
        blank=True,
        null=True,
        help_text=_("When the user's email address was verified")
    )

    # Timestamps (auto-managed)
    created_at = models.DateTimeField(
        _("created at"),
        auto_now_add=True,
        help_text=_("When this user account was created")
    )

    updated_at = models.DateTimeField(
        _("updated at"),
        auto_now=True,
        help_text=_("When this user account was last modified")
    )

    # RBAC fields (inherited from AbstractUser)
    # - is_active: Boolean (account enabled/disabled)
    # - is_staff: Boolean (can access admin)
    # - is_superuser: Boolean (has all permissions)
    # - last_login: Timestamp (most recent login)

    # Remove unused AbstractUser fields
    first_name = None
    last_name = None

    class Meta:
        db_table = 'users'
        verbose_name = _("user")
        verbose_name_plural = _("users")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['is_active']),
            models.Index(fields=['email_verified']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self) -> str:
        """String representation (for Django admin)."""
        return f"{self.name} ({self.username})"

    def get_role(self) -> Literal['admin', 'staff', 'user']:
        """
        Get the user's role based on permission flags.

        Returns:
            str: One of 'admin', 'staff', or 'user'
        """
        if self.is_superuser:
            return 'admin'
        elif self.is_staff:
            return 'staff'
        else:
            return 'user'

    def is_admin(self) -> bool:
        """Check if user has admin role."""
        return bool(self.is_superuser)

    def has_staff_access(self) -> bool:
        """Check if user has at least staff role."""
        return bool(self.is_staff or self.is_superuser)

    def get_role_display(self) -> str:
        """Get human-readable role name."""
        role = self.get_role()
        return {
            'admin': 'Administrator',
            'staff': 'Staff Member',
            'user': 'Regular User',
        }.get(role, 'Unknown')

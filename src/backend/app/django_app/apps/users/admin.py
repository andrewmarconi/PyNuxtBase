"""
Django admin configuration for User model.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin interface for User model with UUID support."""

    # List display configuration
    list_display = ('truncated_id', 'username', 'email', 'name', 'role_display', 'is_active', 'created_at')
    list_filter = ('is_active', 'is_staff', 'is_superuser', 'created_at')
    search_fields = ('username', 'email', 'name')  # UUID not searchable via admin
    ordering = ('-created_at',)
    readonly_fields = ('id', 'full_id', 'created_at', 'updated_at', 'last_login')

    # Fieldsets for add/edit forms
    fieldsets = (
        (None, {
            'fields': ('username', 'password')
        }),
        (_('Personal info'), {
            'fields': ('name', 'email', 'avatar')
        }),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {
            'fields': ('last_login', 'created_at', 'updated_at')
        }),
        (_('System'), {
            'fields': ('id', 'full_id'),
            'classes': ('collapse',)
        }),
    )

    # Add user fieldsets (password fields)
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'name', 'email', 'password1', 'password2', 'is_staff', 'is_superuser'),
        }),
    )

    @admin.display(description='ID', ordering='id')
    def truncated_id(self, obj: User) -> str:
        """Display truncated UUID for list view."""
        return str(obj.id)[:8] + '...'

    @admin.display(description='Full UUID')
    def full_id(self, obj: User) -> str:
        """Display full UUID in detail view."""
        return str(obj.id)

    @admin.display(description='Role', ordering='is_superuser')
    def role_display(self, obj: User) -> str:
        """Display user's role based on permissions."""
        return obj.get_role_display()

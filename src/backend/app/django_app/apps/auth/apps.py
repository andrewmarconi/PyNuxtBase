"""
Auth app configuration for PyNuxtBase.
"""

from django.apps import AppConfig


class AuthConfig(AppConfig):
    """Configuration for the auth Django app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'app.django_app.apps.auth'
    label = 'custom_auth'
    verbose_name = 'Authentication'

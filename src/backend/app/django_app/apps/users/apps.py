"""
Users app configuration for PyNuxtBase.
"""

from django.apps import AppConfig


class UsersConfig(AppConfig):
    """Configuration for the users Django app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'app.django_app.apps.users'
    label = 'users'
    verbose_name = 'Users'

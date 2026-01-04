"""
Shared dependencies for FastAPI endpoints.
"""
import os
from typing import Generator

import django
from django.conf import settings

# Initialize Django if not already initialized
if not settings.configured:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.django_app.settings')
    django.setup()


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
        # Django's connection pooling handles cleanup
        pass

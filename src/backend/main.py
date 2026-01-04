#!/usr/bin/env python
"""
Unified backend entry point for PyNuxtBase.
Mounts FastAPI for API endpoints and Django WSGI for admin interface.
"""

import os
import uvicorn
from starlette.middleware.wsgi import WSGIMiddleware

# Configure Django before any imports that use it
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.django_app.settings')

import django
django.setup()

from app.api.main import app as fastapi_app
from app.django_app.wsgi import application as django_app

if __name__ == "__main__":
    uvicorn.run(
        "main:fastapi_app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )

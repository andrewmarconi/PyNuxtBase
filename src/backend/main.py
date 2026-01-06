#!/usr/bin/env python
"""
Unified backend entry point for PyNuxtBase.
Mounts Django admin at /cp and FastAPI for API endpoints at /api.
"""

import os
import uvicorn
from starlette.middleware.wsgi import WSGIMiddleware
from starlette.staticfiles import StaticFiles
from starlette.applications import Starlette

# Configure Django before any imports that use it
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.django_app.settings')

import django
django.setup()

from app.api.main import app as fastapi_app
from app.django_app.wsgi import application as django_app

# Create main app that combines everything
main_app = Starlette()

# Mount Django admin at /cp
main_app.mount('/cp', WSGIMiddleware(django_app))

# Mount FastAPI at /api
main_app.mount('/api', fastapi_app)

# Mount static files for Django admin
staticfiles_path = os.path.join(os.path.dirname(__file__), 'staticfiles')
if os.path.exists(staticfiles_path):
    main_app.mount('/static', StaticFiles(directory=staticfiles_path), name='static')

if __name__ == "__main__":
    uvicorn.run(
        "main:main_app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )

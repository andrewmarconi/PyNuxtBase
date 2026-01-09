#!/usr/bin/env python
"""
Unified backend entry point for PyNuxtBase.
Routes: / (static HTML), /app (Django), /api (FastAPI), /app/static, /app/media
"""

import os
import uvicorn
from starlette.middleware.wsgi import WSGIMiddleware
from starlette.staticfiles import StaticFiles
from starlette.routing import Mount, Route
from starlette.responses import FileResponse
from starlette.applications import Starlette

# Configure Django before any imports that use it
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.django_app.settings')

import django
django.setup()

from app.api.main import app as fastapi_app
from app.django_app.wsgi import application as django_app

# Paths
backend_dir = os.path.dirname(__file__)
staticfiles_path = os.path.join(backend_dir, 'staticfiles')
media_path = os.path.join(backend_dir, 'media')
index_path = os.path.join(backend_dir, 'index.html')

def read_index(request):
    """Serve index.html from docs or create one."""
    docs_index = '/Users/andrew/Develop/PyNuxtBase/docs/index-dev.html'
    if os.path.exists(docs_index):
        return FileResponse(docs_index)
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return FileResponse('/Users/andrew/Develop/PyNuxtBase/docs/index-dev.html')

# Create main app with proper routing order
routes = [
    Mount('/api', fastapi_app, name='api'),
    Mount('/app', WSGIMiddleware(django_app)),
    Mount('/app/static', StaticFiles(directory=staticfiles_path)) if os.path.exists(staticfiles_path) else None,
    Mount('/app/media', StaticFiles(directory=media_path)) if os.path.exists(media_path) else None,
    Route('/', read_index),
]

main_app = Starlette(routes=[r for r in routes if r is not None])

if __name__ == "__main__":
    uvicorn.run(
        "main:main_app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )

#!/usr/bin/env python
"""
Django entry point for running the application.
This file allows Django to be run as a WSGI application.
"""

import os
import sys

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.django_app.settings')
    try:
        from django.core.wsgi import get_wsgi_application
        application = get_wsgi_application()
        return application
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

if __name__ == '__main__':
    main()

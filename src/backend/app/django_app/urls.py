"""
URL configuration for PyNuxtBase Django application.
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('cp/admin/', admin.site.urls),
]

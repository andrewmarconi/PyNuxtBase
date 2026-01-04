# Research: Django + FastAPI Integration Technical Decisions

**Date**: 2026-01-03
**Status**: Production-Ready Recommendations
**Version**: 1.0.0

## Overview

This research document addresses five critical technical questions for integrating Django and FastAPI in a hybrid backend architecture. Each recommendation is based on official documentation analysis and established production patterns.

**Project Context:**
- Python 3.12
- Django 6.0 (latest stable)
- FastAPI 0.115+
- PostgreSQL 17
- Django Admin at `/cp`
- FastAPI at `/api`
- Shared UUID-based User model with RBAC

---

## 1. Django + FastAPI Integration Pattern

### Question
How to mount both frameworks in a single application with shared database access?

### Decision
**Mount Django via WSGIMiddleware under FastAPI using the ASGI Server Pattern**

Rationale:
- FastAPI runs as the primary ASGI application on a single Uvicorn server
- Django's WSGI application is wrapped and mounted at a specific path prefix
- Single process, single server simplifies deployment and shared database connections
- Leverages Starlette's proven `WSGIMiddleware` for seamless integration

### Rationale
1. **Operational Simplicity**: One server process reduces complexity vs. multiple services
2. **Shared Database**: Both frameworks use the same PostgreSQL connection pool
3. **Proven Pattern**: FastAPI + Flask/WSGI integration is well-documented and battle-tested
4. **Performance**: WSGIMiddleware efficiently bridges ASGI/WSGI gap with minimal overhead
5. **Development**: Single startup command, unified logging, easier debugging

### Alternatives Considered

| Alternative | Pros | Cons | Verdict |
|---|---|---|---|
| **Separate Services** | Complete isolation, independent scaling | Network latency, complex deployment, shared DB lock contention | ❌ Overcomplicated |
| **Django as Primary (Daphne/Uvicorn)** | Django-native admin interface | Limited async support, async ORM only in recent versions, ecosystem less mature | ⚠️ Less async-friendly |
| **FastAPI mount via ASGI** | Native ASGI path | Requires Django to use ASGI deployment (immature) | ⚠️ Premature technology |
| **Reverse Proxy** | Clean separation | Additional infrastructure, operational overhead, session/cookie complexity | ❌ Extra layer |

### Implementation Notes

**Architecture:**
```
┌─────────────────────────────────────────────────┐
│         Uvicorn ASGI Server (Port 8000)        │
├─────────────────────────────────────────────────┤
│         FastAPI Application (Root)              │
│  - /api/* routes (FastAPI routers)              │
│  - /api/v1/*, /api/v2/* (versioned endpoints)   │
├─────────────────────────────────────────────────┤
│    WSGIMiddleware wrapping Django WSGI app      │
│  - /cp/* routes (Django admin + custom views)   │
├─────────────────────────────────────────────────┤
│         PostgreSQL Connection Pool              │
│  - Shared by both frameworks                    │
│  - Connection pooling via django.db config      │
└─────────────────────────────────────────────────┘
```

**Installation Requirements:**
```bash
pip install fastapi uvicorn[standard] starlette
```

**Code Structure:**
```python
# main.py (FastAPI entry point)
from fastapi import FastAPI
from starlette.middleware.wsgi import WSGIMiddleware
from app.django_app.wsgi import application as django_application
from app.api import api_router

app = FastAPI(title="PyNuxtBase", version="1.0.0")

# Include FastAPI routers at /api prefix
app.include_router(api_router, prefix="/api")

# Mount Django at /cp prefix
app.mount("/cp", WSGIMiddleware(django_application))
```

**Database Configuration:**
- Both frameworks use the same `DATABASES['default']` configuration
- Django's ORM manages the PostgreSQL connection pool
- FastAPI endpoints use SQLAlchemy SessionLocal or direct DB queries
- No synchronization needed; both query the same database

**Startup Script:**
```bash
# Development
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production (with Gunicorn + Uvicorn workers)
gunicorn main:app -k uvicorn.workers.UvicornWorker --workers 4
```

---

## 2. Database Session Management

### Question
How to share Django ORM across FastAPI endpoints without conflicts?

### Decision
**Separate Database Access Patterns: Django ORM for Django paths, SQLAlchemy for FastAPI paths**

Rationale:
- Django ORM and SQLAlchemy are designed independently with different session semantics
- Mixing both in the same endpoint causes conflicts and unpredictable behavior
- Clear separation per framework (Django = ORM, FastAPI = SQLAlchemy) prevents bugs
- Both access the same PostgreSQL database; data is consistent despite different ORMs

### Rationale

1. **Session Isolation**: Each framework manages its own transaction context
2. **Consistent Data**: Both ORMs query the same PostgreSQL database
3. **No Impedance Mismatch**: Frameworks use their native patterns
4. **Type Safety**: FastAPI uses Pydantic; Django uses Django forms (each is native)
5. **Rollback Safety**: Each framework handles transaction rollback independently

### Alternatives Considered

| Alternative | Pros | Cons | Verdict |
|---|---|---|---|
| **Shared ORM (SQLAlchemy everywhere)** | Unified session management | Removes Django admin benefits, must reimplement admin UI | ❌ Loses Django admin |
| **Django ORM for all** | Keep admin interface | FastAPI lacks type hints, slower queries, async not native | ❌ Defeats FastAPI purpose |
| **Hybrid: ORM per framework** | Clean separation, native patterns | Must map models between ORMs (manual work) | ✅ **RECOMMENDED** |
| **Event-driven sync** | Data isolation | Eventual consistency, complex, introduces latency | ❌ Overkill |

### Implementation Notes

**Django Path Pattern (for `/cp` admin interface):**
```python
# django_app/views.py
from django.shortcuts import render
from users.models import User

def user_list(request):
    users = User.objects.all()  # Django ORM
    return render(request, 'users/list.html', {'users': users})
```

**FastAPI Path Pattern (for `/api` endpoints):**
```python
# api/routers/users.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_session  # SQLAlchemy SessionLocal
from users.schemas import UserRead

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/", response_model=list[UserRead])
async def list_users(session: Session = Depends(get_session)):
    users = session.query(User).all()  # SQLAlchemy ORM
    return users
```

**Database Session Dependency (FastAPI):**
```python
# app/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from typing import Generator

DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://...')

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True,  # Verify connections before use
    pool_recycle=3600,   # Recycle connections every hour
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_session() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
```

**Django Database Configuration:**
```python
# django_app/settings.py
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME', 'pynuxtbase'),
        'USER': os.getenv('DB_USER', 'pynuxtbase'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '5432'),
        'OPTIONS': {
            'connect_timeout': 10,
            'options': '-c statement_timeout=30000'
        },
        'CONN_MAX_AGE': 600,
        'ATOMIC_REQUESTS': False,  # Per-request transactions disabled for FastAPI compatibility
    }
}
```

**SQLAlchemy Models (FastAPI):**
```python
# models/user.py (SQLAlchemy)
from sqlalchemy import Column, String, UUID
from sqlalchemy.orm import declarative_base
import uuid

Base = declarative_base()

class User(Base):
    __tablename__ = "users_user"  # Match Django table name

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(150), unique=True, nullable=False)
    email = Column(String(254), unique=True, nullable=False)
    first_name = Column(String(150), nullable=True)
    last_name = Column(String(150), nullable=True)
    is_active = Column(Boolean, default=True)
    role = Column(String(50), default='user')  # admin, staff, user
```

**Key Practices:**
- Both ORMs query the same PostgreSQL tables
- No bidirectional syncing needed; database is single source of truth
- FastAPI uses SQLAlchemy for async support and type hints
- Django uses its ORM for admin interface and form handling
- Migrations run via Django's migration system (affects both ORMs)

---

## 3. User Model RBAC Implementation

### Question
What Django fields/methods best implement role-based access control?

### Decision
**Use Django Groups + Permissions model with a custom Role choice field**

Rationale:
- Django's built-in Groups and Permissions system is battle-tested and production-ready
- Leverages Django's authentication backend system
- Integrates seamlessly with Django admin (visual permission management)
- Backward-compatible with Django's permission checking methods

### Rationale

1. **Native Integration**: Django admin shows groups visually with checkboxes
2. **Query Efficiency**: Group membership queries are optimized in Django ORM
3. **Granularity**: Supports both role-level (admin, staff, user) and feature-level permissions
4. **Admin UI**: Free, professional permission management interface
5. **Security**: Django's permission system is audited and secure

### Alternatives Considered

| Alternative | Pros | Cons | Verdict |
|---|---|---|---|
| **Simple role field (CharField)** | Fast, simple queries | No flexibility, no feature-level permissions | ❌ Too rigid |
| **Custom Permission model** | Custom logic, flexible | Must reimplement Django permissions, reinvent the wheel | ❌ Overengineering |
| **RBAC package (django-guardian)** | Object-level permissions | Heavy dependency, complex for simple needs | ⚠️ Overkill here |
| **Groups + Permissions** | Native Django, flexible, powerful | Slight learning curve | ✅ **RECOMMENDED** |

### Implementation Notes

**User Model Definition:**
```python
# users/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser, Group
import uuid

class User(AbstractUser):
    """
    Custom user model with UUID primary key and role-based access control.

    RBAC is implemented via Django's Groups system:
    - admin: Full system access (is_staff=True, is_superuser=True)
    - staff: Limited admin access (is_staff=True)
    - user: Regular user access (is_staff=False)
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Keep standard user fields from AbstractUser
    # username, email, first_name, last_name, password, is_active, created_at, etc.

    avatar = models.URLField(max_length=500, blank=True, null=True)

    class Meta:
        db_table = 'users_user'  # Explicit table name for clarity
        ordering = ['-date_joined']
        indexes = [
            models.Index(fields=['username']),
            models.Index(fields=['email']),
        ]

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    def get_role_display(self):
        """Get user's primary role from groups."""
        groups = self.groups.all()
        if not groups.exists():
            return "user"
        return groups.first().name

    @property
    def is_admin(self):
        """Check if user is in admin group."""
        return self.groups.filter(name='admin').exists() or self.is_superuser

    @property
    def is_staff_user(self):
        """Check if user is in staff group."""
        return self.groups.filter(name='staff').exists() or self.is_staff

    def has_feature_access(self, feature_name):
        """
        Check if user has access to a specific feature via permissions.

        Usage:
            user.has_feature_access('can_delete_users')
        """
        return self.has_perm(f'users.{feature_name}')
```

**Group Setup (via migration or management command):**
```python
# users/management/commands/create_groups.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

class Command(BaseCommand):
    help = 'Create default user groups and assign permissions'

    def handle(self, *args, **options):
        # Define roles
        roles = {
            'admin': [
                'add_user', 'change_user', 'delete_user', 'view_user',
                'add_group', 'change_group', 'delete_group',
            ],
            'staff': [
                'change_user', 'view_user',  # Can view and edit users
                'add_group', 'view_group',
            ],
            'user': [
                'view_user',  # Can only view own profile
            ]
        }

        user_content_type = ContentType.objects.get_for_model(User)

        for role_name, perms in roles.items():
            group, created = Group.objects.get_or_create(name=role_name)

            for perm_codename in perms:
                permission = Permission.objects.get(
                    content_type=user_content_type,
                    codename=perm_codename
                )
                group.permissions.add(permission)

            self.stdout.write(f"Created group: {role_name}")
```

**Admin Configuration:**
```python
# users/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Custom admin for User model with UUID primary key.
    """

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {
            'fields': ('first_name', 'last_name', 'email', 'avatar')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'description': 'Assign users to groups for role-based access control'
        }),
        ('Important dates', {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',)
        }),
    )

    list_display = ('username', 'email', 'first_name', 'last_name', 'get_groups', 'is_active', 'date_joined')
    list_filter = ('is_active', 'is_staff', 'is_superuser', 'groups', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)

    filter_horizontal = ('groups', 'user_permissions')
    readonly_fields = ('date_joined', 'last_login')

    def get_groups(self, obj):
        """Display user's groups as a comma-separated string."""
        return ', '.join([g.name for g in obj.groups.all()]) or '—'
    get_groups.short_description = 'Groups'
```

**Settings Configuration:**
```python
# django_app/settings.py
AUTH_USER_MODEL = 'users.User'  # MUST be set before migrations

AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',  # Default
]
```

**Usage in Views (Django):**
```python
# users/views.py
from django.contrib.auth.decorators import login_required, permission_required
from django.views.decorators.http import require_http_methods

@require_http_methods(["GET"])
@login_required
@permission_required('users.view_user', raise_exception=True)
def user_detail(request, user_id):
    user = User.objects.get(id=user_id)
    return render(request, 'users/detail.html', {'user': user})

@require_http_methods(["POST"])
@login_required
@permission_required('users.delete_user', raise_exception=True)
def user_delete(request, user_id):
    user = User.objects.get(id=user_id)
    user.delete()
    return redirect('user_list')
```

**Usage in FastAPI Endpoints:**
```python
# api/routers/users.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user, check_permission
from app.database import get_session

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/{user_id}", response_model=UserRead)
async def get_user(
    user_id: str,
    session: Session = Depends(get_session),
    current_user = Depends(get_current_user)
):
    """Get a user by ID - requires 'view_user' permission."""
    if not current_user.has_perm('users.view_user'):
        raise HTTPException(status_code=403, detail="Not authorized")

    user = session.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
```

**Permission Checking Helper:**
```python
# api/dependencies.py
from django.contrib.auth.models import Permission
from sqlalchemy.orm import Session

def check_permission(user, perm_name: str) -> bool:
    """
    Check if user has a specific Django permission.
    Format: 'app_label.permission_codename'
    """
    return user.has_perm(perm_name)

async def get_current_user_with_permission(
    permission: str,
    current_user = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Dependency to check user has specific permission."""
    if not current_user.has_perm(permission):
        raise HTTPException(status_code=403, detail="Permission denied")
    return current_user
```

**Database Permissions (PostgreSQL):**
```sql
-- Grant permissions to Django user
GRANT CONNECT ON DATABASE pynuxtbase TO pynuxtbase;
GRANT USAGE ON SCHEMA public TO pynuxtbase;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO pynuxtbase;
```

---

## 4. Django Admin Customization for UUID Models

### Question
How to configure admin interface for UUID-based models?

### Decision
**Configure ModelAdmin with explicit field ordering, UUID display handling, and readonly primary key**

Rationale:
- Django admin displays UUID fields as plain text by default (safe)
- UUID search is less intuitive; recommend alternative search strategies
- Readonly primary key prevents accidental modification
- Field ordering ensures UUID appears naturally in admin forms

### Rationale

1. **Data Safety**: UUID primary key should never be edited
2. **Admin UX**: Explicit fieldsets improve usability for large forms
3. **Search Experience**: UUID search is difficult; emphasize searchable fields like username/email
4. **Filtering**: Foreign key relationships work seamlessly with UUIDs
5. **Display**: UUIDs are display-friendly in list views

### Alternatives Considered

| Alternative | Pros | Cons | Verdict |
|---|---|---|---|
| **Custom UUID widget** | Visual UUID formatting | Complex, minimal UX benefit | ❌ Unnecessary |
| **Hide UUID entirely** | Cleaner UI | Less transparency, debugging harder | ❌ Not ideal |
| **Copy-to-clipboard button** | Better UX for UUID handling | Requires JavaScript, complex | ⚠️ Nice-to-have |
| **Readonly UUID display** | Safe, transparent, simple | Standard UUID appearance | ✅ **RECOMMENDED** |

### Implementation Notes

**Admin Configuration for UUID Models:**
```python
# users/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import User

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Admin interface for User model with UUID primary key.
    """

    # === BASIC CONFIGURATION ===
    list_display = (
        'id_truncated',  # UUID truncated for readability
        'username',
        'email',
        'get_role',
        'is_active',
        'date_joined'
    )

    list_filter = (
        'is_active',
        'is_staff',
        'is_superuser',
        'groups',
        'date_joined'
    )

    search_fields = (
        'username',  # Prefer searchable fields over UUID
        'email',
        'first_name',
        'last_name'
    )

    ordering = ('-date_joined',)

    # === FORM CONFIGURATION ===
    fieldsets = (
        (None, {
            'fields': ('id', 'username', 'password'),
            'description': 'Basic user information. ID is auto-generated and cannot be changed.'
        }),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'email', 'avatar')
        }),
        ('Role & Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('wide',)
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',)
        }),
    )

    # === READONLY FIELDS ===
    readonly_fields = (
        'id',  # UUID primary key - never editable
        'date_joined',
        'last_login',
        'id_full_display',  # Custom method for full UUID display
    )

    # === FILTERABLE FIELDS ===
    filter_horizontal = ('groups', 'user_permissions')

    # === PERMISSIONS ===
    def has_delete_permission(self, request, obj=None):
        """Prevent accidental deletion of admin users."""
        if obj and obj.is_superuser and obj != request.user:
            return False
        return super().has_delete_permission(request, obj)

    # === DISPLAY METHODS ===
    def id_truncated(self, obj):
        """Display truncated UUID in list view for readability."""
        if obj.id:
            uuid_str = str(obj.id)
            return format_html(
                '<code title="{}" style="font-family: monospace; font-size: 11px;">{}</code>',
                uuid_str,
                uuid_str[:8] + '...'
            )
        return '—'
    id_truncated.short_description = 'ID'
    id_truncated.admin_order_field = 'id'

    def id_full_display(self, obj):
        """Display full UUID with copy button in form view."""
        if obj.id:
            uuid_str = str(obj.id)
            return format_html(
                '<code style="font-family: monospace; font-size: 12px; padding: 10px; background: #f5f5f5; border-radius: 3px; display: block;">{}</code>',
                uuid_str
            )
        return '—'
    id_full_display.short_description = 'Full UUID'

    def get_role(self, obj):
        """Display user's primary group/role."""
        groups = obj.groups.all()
        if groups.exists():
            return ', '.join([g.name for g in groups])
        return '—'
    get_role.short_description = 'Role'

    # === CUSTOM ACTIONS ===
    @admin.action(description="Activate selected users")
    def make_active(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description="Deactivate selected users")
    def make_inactive(self, request, queryset):
        queryset.update(is_active=False)

    actions = ['make_active', 'make_inactive']

    # === LIST DISPLAY CUSTOMIZATION ===
    def get_list_display(self, request):
        """Show minimal info for non-staff, full info for staff."""
        if request.user.is_staff:
            return self.list_display
        return ('username', 'email', 'date_joined')
```

**Advanced: Inline Admin for Related Models:**
```python
# users/admin.py
from django.contrib import admin
from django.contrib.auth.models import Group
from .models import User

class GroupInline(admin.TabularInline):
    """Display user's groups inline for quick editing."""
    model = User.groups.through
    extra = 1
    verbose_name = 'Group'
    verbose_name_plural = 'Groups'

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    # ... previous configuration ...

    inlines = [GroupInline]
```

**Custom Admin Site Configuration:**
```python
# users/admin.py
from django.contrib import admin

class CustomAdminSite(admin.AdminSite):
    site_header = "PyNuxtBase Administration"
    site_title = "PyNuxtBase Admin"
    index_title = "Welcome to PyNuxtBase Admin"

    def has_add_permission(self, request):
        """Allow admin to be accessed."""
        return request.user.is_superuser

custom_admin_site = CustomAdminSite(name='custom_admin')
custom_admin_site.register(User, UserAdmin)

# In urls.py: path('cp/', custom_admin_site.urls)
```

**URL Configuration for `/cp` Path:**
```python
# django_app/urls.py
from django.contrib import admin
from django.urls import path
from users.admin import custom_admin_site

urlpatterns = [
    # Mount admin at /cp/admin/ (since Django mounts at /cp)
    path('admin/', admin.site.urls, name='admin'),
]

# In main FastAPI app:
# app.mount("/cp", WSGIMiddleware(django_application))
# This makes Django admin accessible at /cp/admin/
```

**Admin Customization CSS (Optional):**
```python
# users/admin.py
class UserAdmin(admin.ModelAdmin):
    class Media:
        css = {
            'all': ['admin/css/uuid-admin.css']
        }

# static/admin/css/uuid-admin.css
.field-id code {
    font-family: 'Courier New', monospace;
    font-size: 12px;
    padding: 5px 8px;
    background-color: #f8f8f8;
    border: 1px solid #ddd;
    border-radius: 3px;
    white-space: nowrap;
}

.field-id_truncated code {
    font-size: 11px;
    letter-spacing: 0.5px;
}
```

**Migration Considerations:**
```python
# users/migrations/0001_initial.py
from django.db import migrations, models
import uuid

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='User',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)),
                # ... other fields ...
            ],
        ),
    ]
```

---

## 5. API Versioning Strategy

### Question
How to structure FastAPI routers for `/api/v1/` pattern?

### Decision
**Use APIRouter with prefix hierarchy: main app → version routers → feature routers**

Rationale:
- Clean URL structure with version prefix in path
- Enables parallel support of multiple API versions
- Feature separation via routers for maintainability
- Backwards compatibility without duplication

### Rationale

1. **Explicit Versioning**: Clear in URLs, no surprises for API consumers
2. **Version Lifecycle**: Easy to deprecate old versions when needed
3. **Feature Organization**: Related endpoints grouped logically
4. **Team Scaling**: Multiple teams can work on different versions
5. **Sunset Support**: Maintain old versions while developing new ones

### Alternatives Considered

| Alternative | Pros | Cons | Verdict |
|---|---|---|---|
| **Header versioning** | No URL clutter | Harder to test, implicit | ⚠️ Less discoverable |
| **Query parameter versioning** | Flexible, versioning optional | Unclear API contract, easy to miss | ❌ Not explicit enough |
| **Subdomain versioning** | Clean URLs | Infrastructure complexity, DNS overhead | ❌ Overengineered |
| **Path prefix (v1, v2)** | Explicit, standard, clear | URL length slightly increased | ✅ **RECOMMENDED** |

### Implementation Notes

**File Structure:**
```
src/backend/
├── main.py                          # FastAPI app entry point
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── dependencies.py          # Shared dependencies
│   │   ├── v1/                      # Version 1 routers
│   │   │   ├── __init__.py
│   │   │   ├── users.py             # /api/v1/users/*
│   │   │   ├── items.py             # /api/v1/items/*
│   │   │   └── health.py            # /api/v1/health
│   │   ├── v2/                      # Version 2 routers (future)
│   │   │   ├── __init__.py
│   │   │   └── users.py             # /api/v2/users/* (enhanced)
│   │   └── router.py                # Root router (combines all versions)
```

**Root API Router:**
```python
# app/api/router.py
from fastapi import APIRouter
from app.api.v1 import users as v1_users
from app.api.v1 import items as v1_items
from app.api.v1 import health as v1_health

# Create version-specific routers
v1_router = APIRouter(prefix="/v1", tags=["v1"])

# Include all v1 feature routers
v1_router.include_router(v1_users.router, prefix="/users", tags=["users"])
v1_router.include_router(v1_items.router, prefix="/items", tags=["items"])
v1_router.include_router(v1_health.router, prefix="/health", tags=["health"])

# Create root API router
api_router = APIRouter(prefix="/api")
api_router.include_router(v1_router)

# Version 2 (future) can be added without breaking v1
# v2_router = APIRouter(prefix="/v2", tags=["v2"])
# api_router.include_router(v2_router)

__all__ = ["api_router"]
```

**V1 Users Router:**
```python
# app/api/v1/users.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel, EmailStr
import uuid

from app.database import get_session
from app.api.dependencies import get_current_user

# Pydantic models (schemas)
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    first_name: str = None
    last_name: str = None

class UserRead(BaseModel):
    id: uuid.UUID
    username: str
    email: str
    first_name: str
    last_name: str
    is_active: bool

    class Config:
        from_attributes = True  # Support SQLAlchemy models

class UserUpdate(BaseModel):
    email: EmailStr = None
    first_name: str = None
    last_name: str = None

# Create router with prefix
router = APIRouter()

# === ENDPOINTS ===

@router.get(
    "/",
    response_model=List[UserRead],
    summary="List all users",
    description="Retrieve paginated list of all users with filtering",
    responses={401: {"description": "Not authenticated"}}
)
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    session: Session = Depends(get_session),
    current_user = Depends(get_current_user)
):
    """
    Get list of users with pagination.

    - **skip**: Number of records to skip (default: 0)
    - **limit**: Maximum records to return (default: 100, max: 100)
    """
    users = session.query(User).offset(skip).limit(limit).all()
    return users

@router.get(
    "/{user_id}",
    response_model=UserRead,
    summary="Get user by ID",
    responses={
        404: {"description": "User not found"},
        401: {"description": "Not authenticated"}
    }
)
async def get_user(
    user_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user = Depends(get_current_user)
):
    """Get a specific user by UUID."""
    user = session.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post(
    "/",
    response_model=UserRead,
    status_code=201,
    summary="Create new user",
    responses={
        400: {"description": "Invalid input"},
        409: {"description": "User already exists"}
    }
)
async def create_user(
    user: UserCreate,
    session: Session = Depends(get_session),
    current_user = Depends(get_current_user)
):
    """
    Create a new user account.

    Requires authentication and appropriate permissions.
    """
    if not current_user.has_perm('users.add_user'):
        raise HTTPException(status_code=403, detail="Permission denied")

    # Check if user exists
    existing = session.query(User).filter(
        (User.username == user.username) | (User.email == user.email)
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="User already exists")

    db_user = User(**user.dict())
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

@router.patch(
    "/{user_id}",
    response_model=UserRead,
    summary="Update user",
    responses={
        404: {"description": "User not found"},
        403: {"description": "Permission denied"}
    }
)
async def update_user(
    user_id: uuid.UUID,
    user_update: UserUpdate,
    session: Session = Depends(get_session),
    current_user = Depends(get_current_user)
):
    """Update user information (partial update)."""
    if not current_user.has_perm('users.change_user'):
        raise HTTPException(status_code=403, detail="Permission denied")

    user = session.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Update only provided fields
    update_data = user_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)

    session.add(user)
    session.commit()
    session.refresh(user)
    return user

@router.delete(
    "/{user_id}",
    status_code=204,
    summary="Delete user",
    responses={
        404: {"description": "User not found"},
        403: {"description": "Permission denied"}
    }
)
async def delete_user(
    user_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user = Depends(get_current_user)
):
    """Delete a user account."""
    if not current_user.has_perm('users.delete_user'):
        raise HTTPException(status_code=403, detail="Permission denied")

    user = session.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    session.delete(user)
    session.commit()
```

**V1 Health Router:**
```python
# app/api/v1/health.py
from fastapi import APIRouter
from datetime import datetime

router = APIRouter()

@router.get(
    "/",
    summary="Health check",
    description="Check API health status"
)
async def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@router.get("/readiness")
async def readiness_check():
    """Readiness check for Kubernetes/orchestration."""
    return {"ready": True}

@router.get("/liveness")
async def liveness_check():
    """Liveness check for Kubernetes/orchestration."""
    return {"alive": True}
```

**Main FastAPI Application:**
```python
# main.py
import os
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from starlette.middleware.wsgi import WSGIMiddleware
from app.api import api_router
from app.django_app.wsgi import application as django_application

# Initialize FastAPI app
app = FastAPI(
    title="PyNuxtBase API",
    description="Hybrid Django + FastAPI Backend",
    version="1.0.0",
    openapi_url="/api/openapi.json",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# === CORS & MIDDLEWARE ===
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# === ROUTES ===
# Include API routers at /api prefix
app.include_router(api_router)

# Mount Django at /cp prefix
app.mount("/cp", WSGIMiddleware(django_application))

# === ROOT ENDPOINT ===
@app.get("/", tags=["root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "PyNuxtBase",
        "version": "1.0.0",
        "api_docs": "/api/docs",
        "api_redoc": "/api/redoc",
        "admin": "/cp/admin/",
    }

# === ERROR HANDLING ===
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "Endpoint not found"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=os.getenv("ENV") == "development"
    )
```

**OpenAPI Documentation Structure:**
```
GET /api/openapi.json - Full OpenAPI schema
GET /api/docs - Swagger UI (Recommended)
GET /api/redoc - ReDoc UI

v1 Endpoints:
  GET /api/v1/health - Health check
  GET /api/v1/users - List users
  GET /api/v1/users/{user_id} - Get user
  POST /api/v1/users - Create user
  PATCH /api/v1/users/{user_id} - Update user
  DELETE /api/v1/users/{user_id} - Delete user

Legacy (No breaking changes):
  GET /api/health (redirects to v1) - Optional
```

**Version Migration Path (Future):**
```python
# When V2 is ready, add alongside V1

# app/api/router.py
from app.api.v2 import users as v2_users

v2_router = APIRouter(prefix="/v2", tags=["v2"])
v2_router.include_router(v2_users.router, prefix="/users")
api_router.include_router(v2_router)

# Both APIs now available:
# /api/v1/users/* - Original implementation
# /api/v2/users/* - New enhanced implementation
# Both can coexist indefinitely
```

**Environment Configuration:**
```bash
# .env.development
ENV=development
DEBUG=True
CORS_ORIGINS=http://localhost:3000,http://localhost:8080

# .env.production
ENV=production
DEBUG=False
CORS_ORIGINS=https://app.example.com
```

**Testing Versioned Endpoints:**
```python
# tests/test_api_v1.py
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_list_users():
    response = client.get("/api/v1/users")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
```

---

## Summary Table

| Question | Decision | Key Benefits |
|----------|----------|--------------|
| **Integration Pattern** | Mount Django WSGI under FastAPI via WSGIMiddleware | Single server, shared DB, simple deployment |
| **Database Sessions** | Separate ORMs: Django ORM + SQLAlchemy | No conflicts, native patterns, maintains Django admin |
| **RBAC Implementation** | Django Groups + Permissions + custom role property | Native integration, flexible, auditable |
| **Admin UUID Config** | Readonly UUID with alternative search | Safe, transparent, good UX |
| **API Versioning** | Path prefix (/api/v1) via nested APIRouters | Explicit, scalable, supports parallel versions |

---

## Implementation Timeline

1. **Phase 1**: Set up hybrid FastAPI/Django structure with shared database
2. **Phase 2**: Implement User model with UUID and RBAC via Groups
3. **Phase 3**: Configure Django admin for UUID models
4. **Phase 4**: Build v1 API endpoints with FastAPI routers
5. **Phase 5**: Establish documentation and testing patterns

---

## References

- Django 5.2 Documentation: https://docs.djangoproject.com/en/5.2/
- FastAPI 0.115+ Documentation: https://fastapi.tiangolo.com/
- PostgreSQL 17 Documentation: https://www.postgresql.org/docs/17/
- Starlette WSGI Integration: https://www.starlette.io/
- SQLAlchemy ORM: https://docs.sqlalchemy.org/

---

**Document Status**: Ready for Implementation
**Last Updated**: 2026-01-03
**Author**: Technical Research Team

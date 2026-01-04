# Quickstart: Database Foundation

**Feature**: 002-database-foundation
**Date**: 2026-01-02
**Purpose**: Developer setup and implementation guide for database foundation

## Prerequisites

- [x] Feature 001 (Project Setup) completed
- [x] PostgreSQL 17 running in Docker
- [x] Environment variables configured in `.env`
- [x] Python 3.12 and uv installed
- [x] Repository cloned and on `main` branch

---

## Setup Steps

### 1. Create Feature Branch

```bash
# Start from main branch
git checkout main
git pull

# Create feature branch
git checkout -b 002-database-foundation

# Verify branch
git branch --show-current
# Should output: 002-database-foundation
```

### 2. Start Docker Services

```bash
# Navigate to docker directory
cd docker

# Start PostgreSQL service
docker compose up -d postgres

# Wait for database to be healthy
docker compose ps
# Should show postgres as "healthy"

# Verify database connection
docker compose exec postgres psql -U pynuxtbase -d pynuxtbase -c "SELECT version();"
```

### 3. Setup Python Environment

```bash
# Navigate to backend directory
cd src/backend

# Create virtual environment with uv
uv venv --python 3.12

# Activate environment
source .venv/bin/activate  # macOS/Linux
# or
.venv\Scripts\activate     # Windows

# Verify Python version
python --version
# Should output: Python 3.12.x
```

### 4. Install Dependencies

```bash
# Create requirements.txt with Django and PostgreSQL driver
cat > requirements.txt << EOF
django>=5.0,<6.0
psycopg[binary]>=3.2.0
python-dotenv>=1.0.0
EOF

# Install dependencies with uv
uv pip install -r requirements.txt

# Verify Django installation
python -m django --version
# Should output: 5.x.x
```

### 5. Configure Django Project

```bash
# Create Django project structure
python -m django startproject config .

# Move config to proper location
mv config/* .
rmdir config

# Create Django app for users
python manage.py startapp users
```

### 6. Configure Django Settings

Edit `app/settings.py`:

```python
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Build paths
BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.getenv('SECRET_KEY')
DEBUG = os.getenv('DEBUG', 'False') == 'True'

# Database configuration
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME', 'pynuxtbase'),
        'USER': os.getenv('DB_USER', 'pynuxtbase'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '5432'),
        'OPTIONS': {
            'MAX_CONNS': 20,
            'CONN_MAX_AGE': 600,
        },
    }
}

# Timezone configuration
USE_TZ = 'UTC'

# Installed apps
INSTALLED_APPS = [
    'django.contrib.contenttypes',
    'django.contrib.auth',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.admin',
    'users',  # Our new app
]

# Middleware
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
]

# Root URL configuration
ROOT_URLCONF = 'app.urls'

# Templates
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
    },
]

# Static files
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Primary key configuration
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# UUID field support
import uuid
DEFAULT_UUID_FIELD = 'django.db.models.UUIDField'
```

---

## Implementation Steps

### Step 1: Create Base Model

File: `users/models/base.py`

```python
from django.db import models
import uuid

class BaseModel(models.Model):
    """
    Abstract base model providing UUID primary key and automatic timestamps.
    All domain models should inherit from this class.
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        db_index=True
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        help_text='Timestamp when the record was created'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        db_index=True,
        help_text='Timestamp when the record was last updated'
    )
    
    class Meta:
        abstract = True
        ordering = ['-updated_at']
    
    def __str__(self):
        return str(self.id)
```

### Step 2: Create Role Model

File: `users/models.py`

```python
from django.db import models
from .base import BaseModel

class Role(BaseModel):
    """
    Defines a set of permissions that can be assigned to users.
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text='Unique role name (e.g., admin, user, moderator)'
    )
    
    description = models.TextField(
        blank=True,
        null=True,
        help_text='Human-readable description of the role'
    )
    
    permissions = models.JSONField(
        blank=True,
        null=True,
        help_text='Permission definitions in JSON format'
    )
    
    class Meta:
        db_table = 'users_role'
        verbose_name = 'Role'
        verbose_name_plural = 'Roles'
        indexes = [
            models.Index(fields=['name']),
        ]
    
    def __str__(self):
        return self.name
```

### Step 3: Create User Model

File: `users/models.py` (add to existing file)

```python
from django.core.exceptions import ValidationError
from django.core.validators import validate_email, RegexValidator
import re

username_validator = RegexValidator(
    regex=r'^[a-zA-Z0-9_-]{3,30}$',
    message='Username must be 3-30 characters and can only contain letters, numbers, underscores, and hyphens'
)

class User(BaseModel):
    """
    Represents a system user with authentication and authorization information.
    """
    name = models.CharField(
        max_length=255,
        help_text='Display name of the user'
    )
    
    email = models.EmailField(
        max_length=255,
        unique=True,
        help_text='User email address (unique)'
    )
    
    username = models.CharField(
        max_length=150,
        unique=True,
        validators=[username_validator],
        help_text='Login username (unique)'
    )
    
    avatar_url = models.URLField(
        max_length=512,
        blank=True,
        null=True,
        help_text='URL to user profile avatar image'
    )
    
    roles = models.ManyToManyField(
        'Role',
        through='UserRole',
        related_name='users',
        help_text='Roles assigned to this user'
    )
    
    class Meta:
        db_table = 'users_user'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['username']),
            models.Index(fields=['username', 'email']),
        ]
    
    def __str__(self):
        return self.username
```

### Step 4: Create Junction Table (Optional)

Django will auto-generate this, but can define explicitly:

File: `users/models.py` (add to existing file)

```python
class UserRole(models.Model):
    """
    Junction table for User-Role many-to-many relationship.
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4
    )
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='user_id'
    )
    
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        db_column='role_id'
    )
    
    class Meta:
        db_table = 'users_user_roles'
        unique_together = [['user', 'role']]
    
    def __str__(self):
        return f'{self.user.username} - {self.role.name}'
```

### Step 5: Configure Admin Interface

File: `users/admin.py`

```python
from django.contrib import admin
from .models import User, Role, UserRole

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'created_at', 'updated_at']
    search_fields = ['name', 'description']
    list_filter = ['created_at', 'updated_at']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'name', 'created_at', 'updated_at']
    search_fields = ['username', 'email', 'name']
    list_filter = ['created_at', 'updated_at', 'roles']
    filter_horizontal = ['roles']
    readonly_fields = ['id', 'created_at', 'updated_at']
    fieldsets = (
        ('Identity', {
            'fields': ('username', 'email', 'name')
        }),
        ('Profile', {
            'fields': ('avatar_url',)
        }),
        ('Roles', {
            'fields': ('roles',)
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'role', 'created_at']
    search_fields = ['user__username', 'role__name']
    list_filter = ['role']
    readonly_fields = ['id', 'created_at']
```

### Step 6: Create Migrations

```bash
# Make migrations for all models
python manage.py makemigrations

# Should see output:
# Migrations for 'users':
#   users/migrations/0001_initial.py
#     - Create model BaseModel (abstract)
#     - Create model Role
#     - Create model User
#     - Create model UserRole

# Apply migrations
python manage.py migrate

# Should see output:
# Running migrations:
#   Applying users.0001_initial... OK
```

### Step 7: Create Superuser (for Admin Access)

```bash
# Create admin superuser
python manage.py createsuperuser

# Follow prompts:
# Username (leave blank to use 'admin'): admin
# Email address: admin@example.com
# Password: *********
# Password (again): *********
# Superuser created successfully.
```

---

## Verification Steps

### 1. Verify Database Tables

```bash
# Connect to PostgreSQL
docker compose exec postgres psql -U pynuxtbase -d pynuxtbase

# List tables
\dt

# Should see:
# users_user
# users_role
# users_user_roles

# Describe user table
\d users_user

# Should see columns with UUID primary key and timestamps
```

### 2. Verify Model Fields

```python
# Django shell
python manage.py shell

# Check user model fields
from users.models import User

# Create a test user
user = User.objects.create(
    username='testuser',
    email='test@example.com',
    name='Test User'
)

# Verify timestamps are auto-populated
print(f'Created at: {user.created_at}')
print(f'Updated at: {user.updated_at}')

# Update user
user.name = 'Updated Test User'
user.save()

# Verify updated_at changed
print(f'Updated at after save: {user.updated_at}')

# Should see created_at unchanged, updated_at changed
```

### 3. Verify Admin Interface

```bash
# Start Django development server
python manage.py runserver 0.0.0.0:8000

# Open admin in browser
# http://localhost:8000/cp/admin/

# Login with superuser credentials
# Should see:
# - Users section
# - Roles section
# - Can create/edit User and Role records
# - Can assign roles to users
```

### 4. Verify Health Check

```bash
# Run database health check (after implementation)
python manage.py db_health

# Should see output:
# ✅ Database connection: OK
#    Pool size: 20
#    Active connections: 1
```

---

## Common Issues & Solutions

### Issue: "No module named 'users'"

**Cause**: Django app not created or not added to INSTALLED_APPS

**Solution**:
```python
# Ensure INSTALLED_APPS in settings.py includes:
INSTALLED_APPS = [
    # ... other apps ...
    'users',  # Add this line
]
```

### Issue: "relation users_user does not exist"

**Cause**: Migration not applied or database not synced

**Solution**:
```bash
# Check migration status
python manage.py showmigrations

# Apply pending migrations
python manage.py migrate
```

### Issue: "UUID field requires UUID default"

**Cause**: BaseModel's UUID default not configured correctly

**Solution**:
```python
# Ensure BaseModel has:
from django.db import models
import uuid

class BaseModel(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,  # This is required
        editable=False
    )
```

### Issue: "Cannot connect to database"

**Cause**: PostgreSQL not running or incorrect DATABASE_URL

**Solution**:
```bash
# Check PostgreSQL is running
docker compose ps postgres

# Verify environment variables
grep DATABASE_URL .env

# Should see:
# DATABASE_URL=postgresql://pynuxtbase:password@localhost:5432/pynuxtbase

# Restart services if needed
docker compose restart postgres
```

---

## Next Steps

After completing this feature:

1. **Feature 2.1**: Django + FastAPI integration (mount both frameworks)
2. **Feature 3.1**: JWT authentication implementation (using User model)
3. **Phase 3**: User registration and password management

---

## Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [PostgreSQL UUID Type](https://www.postgresql.org/docs/15/datatype-uuid.html)
- [Django Many-to-Many Relationships](https://docs.djangoproject.com/en/5.2/topics/db/examples/many_to_many/)
- [Feature Spec](../spec.md)
- [Data Model](../data-model.md)
- [Database Contract](./database.yaml)
- [Research Findings](../research.md)

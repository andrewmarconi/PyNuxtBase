# Data Model: Backend Core Infrastructure

**Feature**: 003-backend-core
**Date**: 2026-01-03
**Status**: Design Complete

## Overview

This document defines the data model for the User entity with role-based access control (RBAC). The model is implemented using Django ORM with PostgreSQL 17 and UUID primary keys.

## Entities

### User

Represents a person who can access the system. Supports role-based access control with three permission levels.

#### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, NOT NULL | Unique identifier (never changes) |
| `username` | VARCHAR(150) | UNIQUE, NOT NULL | Login username (alphanumeric + @/./+/-/_) |
| `email` | VARCHAR(254) | UNIQUE, NOT NULL | User email address (validated format) |
| `name` | VARCHAR(150) | NOT NULL | Full display name |
| `avatar` | VARCHAR(200) | NULL | URL or path to user avatar image |
| `password` | VARCHAR(128) | NOT NULL | Hashed password (Django's PBKDF2) |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT TRUE | Account enabled/disabled flag |
| `is_staff` | BOOLEAN | NOT NULL, DEFAULT FALSE | Can access Django admin interface |
| `is_superuser` | BOOLEAN | NOT NULL, DEFAULT FALSE | Has all permissions automatically |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW() | Record creation timestamp (UTC) |
| `updated_at` | TIMESTAMP | NOT NULL, AUTO-UPDATE | Last modification timestamp (UTC) |
| `last_login` | TIMESTAMP | NULL | Most recent successful login |

#### Derived Properties

**Role** (computed from `is_superuser` and `is_staff`):
- **Admin**: `is_superuser = TRUE` (highest privileges)
- **Staff**: `is_staff = TRUE AND is_superuser = FALSE` (moderate privileges)
- **User**: `is_staff = FALSE AND is_superuser = FALSE` (basic privileges)

#### Validation Rules

1. **Username**:
   - Length: 1-150 characters
   - Pattern: `^[\w.@+-]+$` (letters, numbers, @, ., +, -, _)
   - Case-sensitive uniqueness

2. **Email**:
   - Valid email format (RFC 5322)
   - Case-insensitive uniqueness
   - Maximum 254 characters

3. **Name**:
   - Length: 1-150 characters
   - Can contain any Unicode characters

4. **Avatar**:
   - Optional field
   - Maximum 200 characters
   - Should be a valid URL or file path

5. **Password**:
   - Stored hashed (Django PBKDF2-SHA256)
   - Minimum length enforced by Django validators (default 8 chars)
   - Never returned in API responses

#### Indexes

```sql
CREATE UNIQUE INDEX idx_user_id ON users(id);
CREATE UNIQUE INDEX idx_user_username ON users(username);
CREATE UNIQUE INDEX idx_user_email_lower ON users(LOWER(email));
CREATE INDEX idx_user_is_active ON users(is_active);
CREATE INDEX idx_user_created_at ON users(created_at DESC);
```

#### Relationships

**Future Relationships** (not in this feature):
- User → Sessions (one-to-many) - for session-based auth
- User → Tokens (one-to-many) - for JWT refresh tokens
- User → Groups (many-to-many) - Django permissions system
- User → Permissions (many-to-many) - fine-grained permissions

## Django Model Implementation

```python
# src/backend/app/django_app/apps/users/models.py
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    """
    Custom user model with UUID primary key and RBAC support.

    Extends Django's AbstractUser to inherit authentication functionality
    while using UUID as primary key instead of auto-increment integer.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_("Unique identifier (UUID)")
    )

    # Core fields (override AbstractUser defaults)
    username = models.CharField(
        _("username"),
        max_length=150,
        unique=True,
        help_text=_("Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only."),
        validators=[AbstractUser.username_validator],
        error_messages={
            "unique": _("A user with that username already exists."),
        },
    )

    email = models.EmailField(
        _("email address"),
        unique=True,
        help_text=_("Required. Must be a valid email address."),
        error_messages={
            "unique": _("A user with that email already exists."),
        },
    )

    name = models.CharField(
        _("full name"),
        max_length=150,
        help_text=_("User's full display name")
    )

    avatar = models.URLField(
        _("avatar"),
        max_length=200,
        blank=True,
        null=True,
        help_text=_("URL to user avatar image")
    )

    # Timestamps (auto-managed)
    created_at = models.DateTimeField(
        _("created at"),
        auto_now_add=True,
        help_text=_("When this user account was created")
    )

    updated_at = models.DateTimeField(
        _("updated at"),
        auto_now=True,
        help_text=_("When this user account was last modified")
    )

    # RBAC fields (inherited from AbstractUser)
    # - is_active: Boolean (account enabled/disabled)
    # - is_staff: Boolean (can access admin)
    # - is_superuser: Boolean (has all permissions)
    # - last_login: Timestamp (most recent login)

    # Remove unused AbstractUser fields
    first_name = None  # We use 'name' instead
    last_name = None   # We use 'name' instead

    class Meta:
        db_table = 'users'
        verbose_name = _("user")
        verbose_name_plural = _("users")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['is_active']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self) -> str:
        """String representation (for Django admin)."""
        return f"{self.name} ({self.username})"

    def get_role(self) -> str:
        """
        Get the user's role based on permission flags.

        Returns:
            str: One of 'admin', 'staff', or 'user'
        """
        if self.is_superuser:
            return 'admin'
        elif self.is_staff:
            return 'staff'
        else:
            return 'user'

    def is_admin(self) -> bool:
        """Check if user has admin role."""
        return self.is_superuser

    def has_staff_access(self) -> bool:
        """Check if user has at least staff role."""
        return self.is_staff or self.is_superuser

    def get_role_display(self) -> str:
        """Get human-readable role name."""
        role = self.get_role()
        return {
            'admin': 'Administrator',
            'staff': 'Staff Member',
            'user': 'Regular User',
        }.get(role, 'Unknown')
```

## Database Schema (SQL)

```sql
-- PostgreSQL 17 schema for User model
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(150) NOT NULL UNIQUE,
    email VARCHAR(254) NOT NULL UNIQUE,
    name VARCHAR(150) NOT NULL,
    avatar VARCHAR(200),
    password VARCHAR(128) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_staff BOOLEAN NOT NULL DEFAULT FALSE,
    is_superuser BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP WITH TIME ZONE,

    -- Indexes
    CONSTRAINT users_username_check CHECK (username ~ '^[\w.@+-]+$'),
    CONSTRAINT users_email_check CHECK (email ~ '^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
);

-- Indexes
CREATE UNIQUE INDEX idx_user_id ON users(id);
CREATE UNIQUE INDEX idx_user_username ON users(username);
CREATE UNIQUE INDEX idx_user_email_lower ON users(LOWER(email));
CREATE INDEX idx_user_is_active ON users(is_active);
CREATE INDEX idx_user_created_at ON users(created_at DESC);

-- Trigger for updated_at auto-update
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
```

## State Transitions

### Account Lifecycle

```
[Created] -> is_active=True, password set
    |
    v
[Active] -> Can log in, use system
    |
    +---> [Deactivated] -> is_active=False (soft delete)
    |         |
    |         v
    |     [Reactivated] -> is_active=True (restore access)
    |
    v
[Deleted] -> Hard delete from database (admin action)
```

### Role Transitions

```
[User] (is_staff=False, is_superuser=False)
    |
    v
[Staff] (is_staff=True, is_superuser=False)
    |
    v
[Admin] (is_staff=True, is_superuser=True)
```

**Note**: Role transitions are one-way up (user → staff → admin) but can be demoted by changing flags directly.

## Data Integrity

### Constraints

1. **Unique Constraints**:
   - Username must be unique (case-sensitive)
   - Email must be unique (case-insensitive via functional index)

2. **Not Null Constraints**:
   - Required fields: id, username, email, name, password, is_active, is_staff, is_superuser, created_at, updated_at

3. **Check Constraints**:
   - Username matches pattern `^[\w.@+-]+$`
   - Email is valid format

4. **Foreign Key Constraints** (future):
   - User groups membership
   - User permissions

### Cascading Deletes (future features)

When a user is deleted:
- Sessions: CASCADE (delete all sessions)
- Tokens: CASCADE (delete all refresh tokens)
- Groups: SET NULL (remove from groups but keep group)
- Audit logs: RESTRICT (prevent deletion if audit records exist)

## Migration Strategy

### Initial Migration

```python
# Generated by Django 6.0 on 2026-01-03

import uuid
from django.db import migrations, models
import django.contrib.auth.validators

class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.CreateModel(
            name='User',
            fields=[
                ('password', models.CharField(max_length=128, verbose_name='password')),
                ('last_login', models.DateTimeField(blank=True, null=True, verbose_name='last login')),
                ('is_superuser', models.BooleanField(default=False, help_text='Designates that this user has all permissions without explicitly assigning them.', verbose_name='superuser status')),
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier (UUID)', primary_key=True, serialize=False)),
                ('username', models.CharField(error_messages={'unique': 'A user with that username already exists.'}, help_text='Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.', max_length=150, unique=True, validators=[django.contrib.auth.validators.UnicodeUsernameValidator()], verbose_name='username')),
                ('email', models.EmailField(error_messages={'unique': 'A user with that email already exists.'}, help_text='Required. Must be a valid email address.', max_length=254, unique=True, verbose_name='email address')),
                ('name', models.CharField(help_text="User's full display name", max_length=150, verbose_name='full name')),
                ('avatar', models.URLField(blank=True, help_text='URL to user avatar image', max_length=200, null=True, verbose_name='avatar')),
                ('is_active', models.BooleanField(default=True, help_text='Designates whether this user should be treated as active. Unselect this instead of deleting accounts.', verbose_name='active')),
                ('is_staff', models.BooleanField(default=False, help_text='Designates whether the user can log into this admin site.', verbose_name='staff status')),
                ('created_at', models.DateTimeField(auto_now_add=True, help_text='When this user account was created', verbose_name='created at')),
                ('updated_at', models.DateTimeField(auto_now=True, help_text='When this user account was last modified', verbose_name='updated at')),
                ('groups', models.ManyToManyField(blank=True, help_text='The groups this user belongs to.', related_name='user_set', to='auth.group', verbose_name='groups')),
                ('user_permissions', models.ManyToManyField(blank=True, help_text='Specific permissions for this user.', related_name='user_set', to='auth.permission', verbose_name='user permissions')),
            ],
            options={
                'verbose_name': 'user',
                'verbose_name_plural': 'users',
                'db_table': 'users',
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddIndex(
            model_name='user',
            index=models.Index(fields=['email'], name='users_email_idx'),
        ),
        migrations.AddIndex(
            model_name='user',
            index=models.Index(fields=['is_active'], name='users_is_active_idx'),
        ),
        migrations.AddIndex(
            model_name='user',
            index=models.Index(fields=['-created_at'], name='users_created_at_idx'),
        ),
    ]
```

## Sample Data

### Admin User (for development)

```python
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "username": "admin",
    "email": "admin@pynuxtbase.local",
    "name": "System Administrator",
    "avatar": null,
    "is_active": true,
    "is_staff": true,
    "is_superuser": true,
    "created_at": "2026-01-03T12:00:00Z",
    "updated_at": "2026-01-03T12:00:00Z",
    "last_login": null
}
```

### Staff User (for development)

```python
{
    "id": "550e8400-e29b-41d4-a716-446655440001",
    "username": "staff",
    "email": "staff@pynuxtbase.local",
    "name": "Staff Member",
    "avatar": null,
    "is_active": true,
    "is_staff": true,
    "is_superuser": false,
    "created_at": "2026-01-03T12:00:00Z",
    "updated_at": "2026-01-03T12:00:00Z",
    "last_login": null
}
```

### Regular User (for development)

```python
{
    "id": "550e8400-e29b-41d4-a716-446655440002",
    "username": "user",
    "email": "user@pynuxtbase.local",
    "name": "Regular User",
    "avatar": "https://api.dicebear.com/7.x/avataaars/svg?seed=user",
    "is_active": true,
    "is_staff": false,
    "is_superuser": false,
    "created_at": "2026-01-03T12:00:00Z",
    "updated_at": "2026-01-03T12:00:00Z",
    "last_login": null
}
```

## Version History

- **1.0.0** (2026-01-03): Initial data model design with UUID primary keys and RBAC

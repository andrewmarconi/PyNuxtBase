# Data Model: Authentication System

**Feature**: 004-auth-system
**Date**: 2026-01-04
**Status**: Ready for Implementation

## Overview

This document defines the data model for authentication, including refresh tokens, login tracking, and password reset tokens. The existing User model from Phase 3 (backend-core) is extended with authentication-related fields and methods.

## Entities

### RefreshToken

Represents a refresh token issued to users for session management.

#### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, NOT NULL | Unique identifier |
| `token` | UUID | UNIQUE, NOT NULL | The refresh token value |
| `user_id` | UUID | FOREIGN KEY, NOT NULL | Reference to User |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW() | Token issuance time |
| `expires_at` | TIMESTAMP | NOT NULL | Token expiration time |
| `revoked_at` | TIMESTAMP | NULL | When token was revoked |
| `revoked_reason` | VARCHAR(100) | NULL | Reason for revocation |
| `user_agent` | VARCHAR(500) | NULL | Browser/client info |
| `ip_address` | INET | NULL | Client IP address |

#### Validation Rules

1. **Token Uniqueness**: Each token UUID must be unique across all users
2. **Expiry**: Tokens expire after 7 days (configurable)
3. **Revocation**: Once revoked, token cannot be used even if not expired

#### Indexes

```sql
CREATE UNIQUE INDEX idx_refresh_token ON auth_refresh_tokens(token);
CREATE INDEX idx_refresh_token_user ON auth_refresh_tokens(user_id);
CREATE INDEX idx_refresh_token_expires ON auth_refresh_tokens(expires_at);
CREATE INDEX idx_refresh_token_revoked ON auth_refresh_tokens(revoked_at) WHERE revoked_at IS NULL;
```

#### Relationships

- **User**: Many-to-One (many refresh tokens can belong to one user)

---

### PasswordResetToken

Represents a password reset request token.

#### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, NOT NULL | Unique identifier |
| `token` | UUID | UNIQUE, NOT NULL | Reset token value |
| `user_id` | UUID | FOREIGN KEY, NOT NULL | Reference to User |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW() | Token creation time |
| `expires_at` | TIMESTAMP | NOT NULL | Token expiration time |
| `used_at` | TIMESTAMP | NULL | When token was used |
| `ip_address` | INET | NULL | Request IP address |

#### Validation Rules

1. **Token Uniqueness**: Each reset token UUID must be unique
2. **Expiry**: Tokens expire after 1 hour
3. **Single Use**: Once used, token cannot be reused
4. **One Token Per User**: Only one active reset token per user at a time

#### Indexes

```sql
CREATE UNIQUE INDEX idx_password_reset_token ON auth_password_reset_tokens(token);
CREATE INDEX idx_password_reset_token_user ON auth_password_reset_tokens(user_id);
CREATE INDEX idx_password_reset_token_expires ON auth_password_reset_tokens(expires_at);
```

#### Relationships

- **User**: Many-to-One (many reset requests can belong to one user, but only one active at a time)

---

### LoginAttempt

Records authentication attempts for security monitoring and rate limiting.

#### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, NOT NULL | Unique identifier |
| `user_id` | UUID | FOREIGN KEY, NULL | Reference to User (NULL if user not found) |
| `email` | VARCHAR(254) | NOT NULL | Attempted email |
| `success` | BOOLEAN | NOT NULL | Whether login succeeded |
| `attempted_at` | TIMESTAMP | NOT NULL, DEFAULT NOW() | When attempt occurred |
| `ip_address` | INET | NOT NULL | Client IP address |
| `user_agent` | VARCHAR(500) | NULL | Browser/client info |
| `failure_reason` | VARCHAR(100) | NULL | Reason for failure |

#### Indexes

```sql
CREATE INDEX idx_login_attempt_user ON auth_login_attempts(user_id);
CREATE INDEX idx_login_attempt_ip ON auth_login_attempts(ip_address);
CREATE INDEX idx_login_attempt_time ON auth_login_attempts(attempted_at);
CREATE INDEX idx_login_attempt_success_time ON auth_login_attempts(attempted_at) WHERE success = FALSE;
```

#### Relationships

- **User**: Many-to-One (optional - NULL if user not found)

---

## User Model Extensions

The existing User model from `src/backend/app/django_app/apps/users/models.py` is extended with authentication-related methods:

### New Methods

```python
class User(AbstractUser):
    # ... existing fields ...

    def get_token_payload(self) -> dict:
        """
        Generate JWT token payload for this user.

        Returns:
            dict: Token claims including user_id, email, role
        """
        return {
            "sub": str(self.id),
            "email": self.email,
            "username": self.username,
            "role": self.get_role(),
        }

    def has_valid_password(self, password: str) -> bool:
        """Check if provided password matches stored hash."""
        from django.contrib.auth import check_password
        return check_password(password, self.password)

    def set_password(self, raw_password: str) -> None:
        """
        Set user password and invalidate all sessions.

        After calling this, all refresh tokens for this user
        should be revoked.
        """
        super().set_password(raw_password)
        # Signal handlers will revoke tokens

    def is_token_valid(self, token_id: UUID) -> bool:
        """Check if a specific refresh token is still valid."""
        from .models import RefreshToken
        return RefreshToken.objects.filter(
            id=token_id,
            user=self,
            revoked_at__isnull=True,
            expires_at__gt=now()
        ).exists()

    @property
    def has_active_sessions(self) -> bool:
        """Check if user has any active (non-revoked, non-expired) sessions."""
        from .models import RefreshToken
        return RefreshToken.objects.filter(
            user=self,
            revoked_at__isnull=True,
            expires_at__gt=now()
        ).exists()
```

---

## Database Schema (SQL)

```sql
-- Refresh Tokens Table
CREATE TABLE auth_refresh_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    token UUID NOT NULL UNIQUE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    revoked_at TIMESTAMP WITH TIME ZONE,
    revoked_reason VARCHAR(100),
    user_agent VARCHAR(500),
    ip_address INET
);

-- Password Reset Tokens Table
CREATE TABLE auth_password_reset_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    token UUID NOT NULL UNIQUE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    used_at TIMESTAMP WITH TIME ZONE,
    ip_address INET
);

-- Login Attempts Table
CREATE TABLE auth_login_attempts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    email VARCHAR(254) NOT NULL,
    success BOOLEAN NOT NULL,
    attempted_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ip_address INET NOT NULL,
    user_agent VARCHAR(500),
    failure_reason VARCHAR(100)
);

-- Indexes
CREATE UNIQUE INDEX idx_refresh_token ON auth_refresh_tokens(token);
CREATE INDEX idx_refresh_token_user ON auth_refresh_tokens(user_id);
CREATE INDEX idx_refresh_token_expires ON auth_refresh_tokens(expires_at);
CREATE INDEX idx_refresh_token_revoked ON auth_refresh_tokens(revoked_at) WHERE revoked_at IS NULL;

CREATE UNIQUE INDEX idx_password_reset_token ON auth_password_reset_tokens(token);
CREATE INDEX idx_password_reset_token_user ON auth_password_reset_tokens(user_id);
CREATE INDEX idx_password_reset_token_expires ON auth_password_reset_tokens(expires_at);

CREATE INDEX idx_login_attempt_user ON auth_login_attempts(user_id);
CREATE INDEX idx_login_attempt_ip ON auth_login_attempts(ip_address);
CREATE INDEX idx_login_attempt_time ON auth_login_attempts(attempted_at);
```

---

## State Transitions

### Refresh Token Lifecycle

```
[Created] -> token issued to user
    |
    v
[Active] -> token valid, not expired, not revoked
    |
    +---> [Used] -> token used to refresh access token (stays active)
    |
    +---> [Revoked - Logout] -> user logged out (voluntary)
    |
    +---> [Revoked - Password Change] -> password changed (security)
    |
    +---> [Revoked - Admin] -> admin revoked session (administrative)
    |
    v
[Expired] -> token past expiration (automatic)
```

### Password Reset Token Lifecycle

```
[Created] -> reset request initiated
    |
    v
[Active] -> token valid, not expired, not used
    |
    +---> [Used] -> password successfully reset
    |
    +---> [Expired] -> token past 1-hour expiration
    |
    +---> [Superseded] -> new reset request created (replaces old)
```

---

## Data Integrity

### Constraints

1. **Refresh Token Uniqueness**: Token UUID must be unique across all users
2. **One Active Reset Per User**: Only one active password reset token per user
3. **Token Expiry**: Automatic expiration based on expires_at field
4. **Cascade Deletion**: User deletion removes all associated tokens

### Cascading Deletes

When a user is deleted:
- RefreshTokens: CASCADE (delete all tokens)
- PasswordResetTokens: CASCADE (delete all reset tokens)
- LoginAttempts: SET NULL (preserve audit trail)

---

## Migration Strategy

### Initial Migration

```python
# Generated by Django on 2026-01-04

class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('users', '0001_initial'),  # User model from Phase 3
    ]

    operations = [
        migrations.CreateModel(
            name='RefreshToken',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)),
                ('token', models.UUIDField(default=uuid.uuid4, unique=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('expires_at', models.DateTimeField()),
                ('revoked_at', models.DateTimeField(null=True)),
                ('revoked_reason', models.CharField(max_length=100, null=True)),
                ('user_agent', models.CharField(max_length=500, null=True)),
                ('ip_address', models.GenericIPAddressField(null=True)),
                ('user', models.ForeignKey(on_delete=models.CASCADE, to='users.user')),
            ],
        ),
        migrations.CreateModel(
            name='PasswordResetToken',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)),
                ('token', models.UUIDField(default=uuid.uuid4, unique=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('expires_at', models.DateTimeField()),
                ('used_at', models.DateTimeField(null=True)),
                ('ip_address', models.GenericIPAddressField(null=True)),
                ('user', models.ForeignKey(on_delete=models.CASCADE, to='users.user')),
            ],
        ),
        migrations.CreateModel(
            name='LoginAttempt',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)),
                ('email', models.EmailField(max_length=254)),
                ('success', models.BooleanField()),
                ('attempted_at', models.DateTimeField(auto_now_add=True)),
                ('ip_address', models.GenericIPAddressField()),
                ('user_agent', models.CharField(max_length=500, null=True)),
                ('failure_reason', models.CharField(max_length=100, null=True)),
                ('user', models.ForeignKey(null=True, on_delete=models.SET_NULL, to='users.user')),
            ],
        ),
    ]
```

---

## Sample Data

### Refresh Token Example

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "token": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "user_id": "550e8400-e29b-41d4-a716-446655440001",
    "created_at": "2026-01-04T10:00:00Z",
    "expires_at": "2026-01-11T10:00:00Z",
    "revoked_at": null,
    "revoked_reason": null,
    "user_agent": "Mozilla/5.0...",
    "ip_address": "192.168.1.100"
}
```

### Login Attempt Examples

```json
// Successful login
{
    "id": "550e8400-e29b-41d4-a716-446655440002",
    "user_id": "550e8400-e29b-41d4-a716-446655440001",
    "email": "user@example.com",
    "success": true,
    "attempted_at": "2026-01-04T10:00:00Z",
    "ip_address": "192.168.1.100"
}

// Failed login
{
    "id": "550e8400-e29b-41d4-a716-446655440003",
    "user_id": null,
    "email": "user@example.com",
    "success": false,
    "attempted_at": "2026-01-04T10:01:00Z",
    "ip_address": "192.168.1.100",
    "failure_reason": "INVALID_PASSWORD"
}
```

---

## Version History

- **1.0.0** (2026-01-04): Initial data model design with RefreshToken, PasswordResetToken, and LoginAttempt entities

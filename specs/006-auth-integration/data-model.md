# Data Model: Authentication Integration Phase 2

**Feature**: 006-auth-integration
**Date**: 2026-01-04
**Purpose**: Define database models for password reset, email verification, and user extensions

## Overview

This feature introduces two new models (PasswordResetRequest, EmailVerification) and extends the existing User model with email verification tracking. All models use UUID primary keys per PyNuxtBase Constitution.

---

## 1. User Model Extension

**Location**: `src/backend/app/django_app/apps/users/models.py` (EXTEND EXISTING)

### New Fields

| Field Name | Type | Constraints | Default | Description |
|-----------|------|-------------|---------|-------------|
| email_verified | Boolean | NOT NULL | False | Whether user's email address has been verified |
| email_verified_at | DateTime | NULL | NULL | Timestamp when email was verified |

### Field Details

**email_verified**:
- Purpose: Track email verification status for security and feature gating
- Validation: Boolean field (True/False)
- Default: False (new accounts are unverified)
- Index: Yes (frequently queried for protected features)

**email_verified_at**:
- Purpose: Audit trail for when verification occurred
- Validation: DateTime with timezone
- Default: NULL (set when verification completes)
- Index: No (infrequently queried)

### Migration Notes

- Add fields with default value False for existing users
- Existing users should remain unverified until they verify their email
- Consider migration to send verification emails to existing users (out of scope)

### Model Methods

```python
def mark_email_verified(self) -> None:
    """Mark user's email as verified with timestamp."""

def is_email_verified(self) -> bool:
    """Check if user's email is verified."""

def require_email_verification(self) -> bool:
    """Check if user needs to verify email for certain actions."""
```

---

## 2. PasswordResetRequest Model

**Location**: `src/backend/app/django_app/apps/auth/models.py` (NEW)

### Fields

| Field Name | Type | Constraints | Default | Description |
|-----------|------|-------------|---------|-------------|
| id | UUID | PRIMARY KEY | auto-generated | Unique identifier |
| user | ForeignKey(User) | NOT NULL, ON DELETE CASCADE | - | User requesting password reset |
| token_hash | String(128) | NOT NULL, UNIQUE | - | Hashed reset token (bcrypt) |
| email | EmailField | NOT NULL | - | Email address for reset (denormalized for security) |
| created_at | DateTime | NOT NULL | now() | When reset was requested |
| expires_at | DateTime | NOT NULL | created_at + 1 hour | When token expires |
| used_at | DateTime | NULL | NULL | When token was used (NULL if unused) |
| is_used | Boolean | NOT NULL | False | Whether token has been redeemed |
| ip_address | IPAddress | NULL | NULL | IP address of requester (audit trail) |
| user_agent | Text | NULL | NULL | User agent of requester (audit trail) |

### Field Details

**id (UUID)**:
- Type: UUID v4
- Purpose: Unique identifier per constitution principle V
- Generated: Auto-generated on creation

**user (ForeignKey)**:
- Type: Foreign key to User model
- On Delete: CASCADE (delete reset requests when user is deleted)
- Index: Yes (frequent lookups by user)
- Purpose: Link reset request to user account

**token_hash (String)**:
- Type: String, max length 128 characters
- Storage: Bcrypt hash of the actual token
- Purpose: Secure storage (never store plaintext tokens)
- Unique: Yes (prevent duplicate tokens)
- Index: Yes (token lookup is primary access pattern)

**email (EmailField)**:
- Type: Email address
- Purpose: Denormalized from User for security (verify email matches)
- Validation: Valid email format
- Index: Yes (lookup by email for rate limiting)

**created_at (DateTime)**:
- Type: DateTime with timezone
- Default: Current timestamp
- Purpose: Track when reset was requested
- Index: Yes (for cleanup queries)

**expires_at (DateTime)**:
- Type: DateTime with timezone
- Default: created_at + 1 hour
- Purpose: Time-limited tokens (security)
- Index: Yes (query for valid tokens)

**used_at (DateTime)**:
- Type: DateTime with timezone, nullable
- Default: NULL
- Purpose: Audit trail of when token was redeemed
- Set: When password reset completes successfully

**is_used (Boolean)**:
- Type: Boolean
- Default: False
- Purpose: Single-use token enforcement
- Index: Yes (combined with expires_at for validity checks)

**ip_address (IPAddress)**:
- Type: GenericIPAddressField
- Purpose: Security audit trail
- Storage: Supports both IPv4 and IPv6
- Optional: Nullable (may not always be available)

**user_agent (Text)**:
- Type: Text field
- Purpose: Security audit trail (detect suspicious patterns)
- Optional: Nullable

### Indexes

```python
class Meta:
    indexes = [
        models.Index(fields=['user', 'created_at']),  # User's reset history
        models.Index(fields=['email', 'created_at']),  # Rate limiting by email
        models.Index(fields=['expires_at', 'is_used']),  # Valid token lookup
        models.Index(fields=['created_at']),  # Cleanup old requests
    ]
    ordering = ['-created_at']  # Most recent first
```

### Model Methods

```python
def is_valid(self) -> bool:
    """Check if token is valid (not expired and not used)."""

def mark_as_used(self) -> None:
    """Mark token as used and set used_at timestamp."""

def is_expired(self) -> bool:
    """Check if token has expired."""

@classmethod
def create_reset_request(cls, user: User, ip_address: str = None, user_agent: str = None) -> tuple[PasswordResetRequest, str]:
    """Create new reset request and return (instance, plaintext_token)."""

@classmethod
def verify_token(cls, token: str) -> Optional[PasswordResetRequest]:
    """Verify token and return matching request if valid."""

@classmethod
def cleanup_expired(cls) -> int:
    """Delete expired requests older than 7 days. Returns count deleted."""
```

### Validation Rules

- Token must not be expired (expires_at > now)
- Token must not be used (is_used = False)
- Email must match user's email (security check)
- Maximum 3 active requests per email per hour (rate limiting)

### State Transitions

```
[Created] → [Valid] → [Used]
    ↓           ↓
[Expired]   [Expired]
```

- **Created**: Initial state after request
- **Valid**: Token is not expired and not used
- **Used**: Token has been redeemed for password reset
- **Expired**: Token expiration time has passed

---

## 3. EmailVerification Model

**Location**: `src/backend/app/django_app/apps/auth/models.py` (NEW)

### Fields

| Field Name | Type | Constraints | Default | Description |
|-----------|------|-------------|---------|-------------|
| id | UUID | PRIMARY KEY | auto-generated | Unique identifier |
| user | ForeignKey(User) | NOT NULL, ON DELETE CASCADE | - | User to verify |
| token_hash | String(128) | NOT NULL, UNIQUE | - | Hashed verification token |
| email | EmailField | NOT NULL | - | Email address being verified |
| created_at | DateTime | NOT NULL | now() | When verification was created |
| expires_at | DateTime | NOT NULL | created_at + 24 hours | When token expires |
| verified_at | DateTime | NULL | NULL | When email was verified |
| is_verified | Boolean | NOT NULL | False | Whether verification completed |
| ip_address | IPAddress | NULL | NULL | IP address of requester |
| user_agent | Text | NULL | NULL | User agent of requester |

### Field Details

**id (UUID)**:
- Type: UUID v4
- Purpose: Unique identifier per constitution principle V
- Generated: Auto-generated on creation

**user (ForeignKey)**:
- Type: Foreign key to User model
- On Delete: CASCADE (delete verifications when user deleted)
- Index: Yes (frequent lookups by user)
- Purpose: Link verification to user account

**token_hash (String)**:
- Type: String, max length 128 characters
- Storage: Bcrypt hash of actual token
- Purpose: Secure token storage
- Unique: Yes (prevent duplicate tokens)
- Index: Yes (token lookup is primary access pattern)

**email (EmailField)**:
- Type: Email address
- Purpose: Email being verified (may differ from user.email if changing)
- Validation: Valid email format
- Index: Yes (lookup by email)
- Note: Allows email change flow (verify new email before updating user.email)

**created_at (DateTime)**:
- Type: DateTime with timezone
- Default: Current timestamp
- Purpose: Track when verification was sent
- Index: Yes (for cleanup queries)

**expires_at (DateTime)**:
- Type: DateTime with timezone
- Default: created_at + 24 hours
- Purpose: Time-limited tokens (less strict than password reset)
- Index: Yes (query for valid tokens)

**verified_at (DateTime)**:
- Type: DateTime with timezone, nullable
- Default: NULL
- Purpose: Audit trail of when verification occurred
- Set: When user clicks verification link

**is_verified (Boolean)**:
- Type: Boolean
- Default: False
- Purpose: Single-use verification enforcement
- Index: Yes (combined with expires_at)

**ip_address (IPAddress)**:
- Type: GenericIPAddressField
- Purpose: Security audit trail
- Optional: Nullable

**user_agent (Text)**:
- Type: Text field
- Purpose: Security audit trail
- Optional: Nullable

### Indexes

```python
class Meta:
    indexes = [
        models.Index(fields=['user', 'created_at']),  # User's verification history
        models.Index(fields=['email', 'is_verified']),  # Pending verifications by email
        models.Index(fields=['expires_at', 'is_verified']),  # Valid token lookup
        models.Index(fields=['created_at']),  # Cleanup old verifications
    ]
    ordering = ['-created_at']  # Most recent first
```

### Model Methods

```python
def is_valid(self) -> bool:
    """Check if verification is valid (not expired and not verified)."""

def mark_as_verified(self) -> None:
    """Mark verification as complete and set verified_at timestamp."""

def is_expired(self) -> bool:
    """Check if verification has expired."""

@classmethod
def create_verification(cls, user: User, email: str = None, ip_address: str = None, user_agent: str = None) -> tuple[EmailVerification, str]:
    """Create new verification and return (instance, plaintext_token)."""

@classmethod
def verify_token(cls, token: str) -> Optional[EmailVerification]:
    """Verify token and return matching verification if valid."""

@classmethod
def cleanup_expired(cls) -> int:
    """Delete verified and expired verifications older than 30 days. Returns count deleted."""
```

### Validation Rules

- Token must not be expired (expires_at > now)
- Token must not be verified (is_verified = False)
- User can have multiple pending verifications (for email change flow)
- Older verifications for same email are invalidated when new one sent

### State Transitions

```
[Created] → [Valid] → [Verified]
    ↓           ↓
[Expired]   [Expired]
```

- **Created**: Initial state after sending verification email
- **Valid**: Token is not expired and not verified
- **Verified**: User clicked verification link and email confirmed
- **Expired**: Token expiration time (24 hours) has passed

---

## 4. Database Relationships

### Entity Relationship Diagram

```
┌──────────────────┐
│      User        │
│ (EXISTING)       │
│                  │
│ + id: UUID (PK)  │
│ + email: Email   │
│ + email_verified │◄────┐
│ + email_verified_at    │
└──────────────────┘     │
         │               │
         │ 1             │
         │               │ (marks verified)
         │ N             │
         ├───────────────┼──────────────────────┐
         │               │                      │
         │               │                      │
         ▼               │                      ▼
┌──────────────────┐    │            ┌──────────────────┐
│ PasswordReset    │    │            │ EmailVerification│
│ Request          │    │            │                  │
│                  │    │            │                  │
│ + id: UUID (PK)  │    │            │ + id: UUID (PK)  │
│ + user_id: FK────┼────┘            │ + user_id: FK────┼────┐
│ + token_hash     │                 │ + token_hash     │    │
│ + email          │                 │ + email          │    │
│ + expires_at     │                 │ + expires_at     │    │
│ + is_used        │                 │ + is_verified    │    │
│ + created_at     │                 │ + created_at     │    │
│ + used_at        │                 │ + verified_at    │    │
└──────────────────┘                 └──────────────────┘    │
                                                              │
                                                              └─────┘
```

### Relationship Details

**User ↔ PasswordResetRequest**:
- Type: One-to-Many
- Cascade: Delete requests when user deleted
- Purpose: User can have multiple password reset requests over time
- Typical: 0-3 active requests (rate limited)

**User ↔ EmailVerification**:
- Type: One-to-Many
- Cascade: Delete verifications when user deleted
- Purpose: User can have multiple verification requests (email changes)
- Typical: 0-2 active verifications (current email + new email)

**EmailVerification → User.email_verified**:
- Type: Update trigger
- Purpose: When verification completes, update User.email_verified = True
- Atomicity: Transaction ensures consistency

---

## 5. Data Integrity Constraints

### Database-Level Constraints

1. **UUID Primary Keys**: All models use UUID v4 (per constitution)
2. **NOT NULL Constraints**: All required fields enforce NOT NULL
3. **UNIQUE Constraints**: token_hash fields are unique
4. **Foreign Key Constraints**: CASCADE on user deletion
5. **CHECK Constraints**:
   - expires_at > created_at
   - verified_at >= created_at (if not NULL)
   - used_at >= created_at (if not NULL)

### Application-Level Validation

1. **Token Security**:
   - Never store plaintext tokens
   - Hash tokens with bcrypt before storage
   - Constant-time comparison for token validation

2. **Rate Limiting**:
   - Max 3 password reset requests per email per hour
   - No limit on email verification resend (user-initiated)

3. **Token Expiration**:
   - Password reset: 1 hour
   - Email verification: 24 hours
   - Enforce in queries: `expires_at > now()`

4. **Single-Use Enforcement**:
   - Mark tokens as used after redemption
   - Reject used tokens on subsequent attempts

### Cleanup Strategy

**Automated Cleanup** (via Django management command or Celery task):
- Delete password reset requests older than 7 days
- Delete email verifications older than 30 days
- Run daily at off-peak hours

**Manual Cleanup** (admin only):
- Revoke all reset requests for a user (security incident)
- Invalidate specific tokens by ID

---

## 6. Performance Considerations

### Indexing Strategy

**High-Priority Indexes** (frequent queries):
1. `(user_id, created_at)` - User's request history
2. `(token_hash)` - Token validation (unique index)
3. `(expires_at, is_used)` / `(expires_at, is_verified)` - Valid token lookup
4. `(email, created_at)` - Rate limiting by email

**Low-Priority Indexes**:
5. `(created_at)` - Cleanup queries (infrequent)

### Query Optimization

**Token Validation Query**:
```sql
SELECT * FROM auth_passwordresetrequest
WHERE token_hash = %s
  AND expires_at > NOW()
  AND is_used = FALSE
LIMIT 1;
```
- Uses index on (token_hash)
- Additional conditions prevent full table scan
- LIMIT 1 for single result

**Rate Limiting Query**:
```sql
SELECT COUNT(*) FROM auth_passwordresetrequest
WHERE email = %s
  AND created_at > NOW() - INTERVAL '1 hour';
```
- Uses index on (email, created_at)
- Efficient for rate limit checks

### Expected Volume

- **PasswordResetRequest**: ~100-1000 requests/day (depends on user base)
- **EmailVerification**: ~10-100 verifications/day (new registrations + email changes)
- **Storage**: ~1KB per record, cleanup keeps total < 100MB
- **Query Performance**: <10ms for token validation queries

---

## 7. Security Considerations

### Token Generation

**Algorithm**: `secrets.token_urlsafe(32)`
- Generates 32 random bytes (256 bits of entropy)
- URL-safe base64 encoding
- Cryptographically secure random number generator

**Storage**: Bcrypt hash with salt
- Never store plaintext tokens in database
- Hash tokens before insertion
- Verify using constant-time comparison

### Protection Against Attacks

**Timing Attacks**:
- Use constant-time comparison for token validation
- Same response time for valid/invalid tokens

**Token Enumeration**:
- UUID tokens (not sequential integers)
- High entropy (256 bits)
- Short expiration windows

**Database Compromise**:
- Hashed tokens prevent immediate reuse
- Email field allows identifying affected users
- Audit trail (created_at, ip_address) for forensics

**Rate Limiting**:
- Prevent brute force token guessing
- Limit email enumeration via password reset
- Protect against spam/abuse

---

## Summary

This data model design:
- ✅ Uses UUID primary keys (Constitution Principle V)
- ✅ Follows Django ORM patterns (Constitution Principle III)
- ✅ Implements security best practices (research.md Section 8)
- ✅ Provides audit trail for compliance
- ✅ Optimized for read-heavy workloads
- ✅ Supports horizontal scaling (stateless tokens)
- ✅ Enables comprehensive testing scenarios

All models are ready for implementation in Django with appropriate migrations, admin registration, and service layer integration.

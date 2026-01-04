# Research: Authentication System Technical Decisions

**Date**: 2026-01-04
**Status**: Ready for Implementation
**Feature**: 004-auth-system

## Overview

This document captures technical decisions for implementing the authentication system, covering JWT token management, password security, and account protection mechanisms.

## 1. JWT Token Implementation

### Decision: JWT with short-lived access tokens and long-lived refresh tokens

**Rationale:**
- Stateless authentication scales horizontally without session store coordination
- Access tokens in memory (not localStorage) prevents XSS theft
- Refresh tokens with httpOnly cookies prevent JavaScript access
- Industry standard pattern used by Auth0, Firebase, Okta

**Implementation Details:**
- **Access Token**: JWT signed with HS256, 15-minute expiry
- **Refresh Token**: Random UUID stored in database with expiry, 7-day validity
- **Token Claims**: user_id, email, role, expires_at

**Alternative Considered: Session-based (Django sessions)**
- Rejected: Doesn't scale well, requires session store coordination, not ideal for SPA/mobile

## 2. Password Hashing

### Decision: Argon2id for password hashing

**Rationale:**
- Winner of Password Hashing Competition (2015)
- Memory-hard function resistant to GPU/ASIC attacks
- Configurable time/memory/cost parameters
- Recommended by OWASP for password storage

**Implementation Details:**
- Use `argon2-cffi` library (Python)
- Parameters: time=3, memory=65536, parallelism=4
- Minimum password length: 8 characters
- Django's built-in PBKDF2 is acceptable fallback

**Alternative Considered: bcrypt**
- Rejected: Argon2id is newer and provides better protection against GPU attacks
- However, Django's PBKDF2 is already integrated and works well

**Note**: Django's default PBKDF2-SHA256 will be used since it's already integrated with the User model. This is secure and requires no additional dependencies.

## 3. Token Storage

### Decision: Access token in JavaScript memory, refresh token in httpOnly cookie

**Rationale:**
- Access token in memory: Short-lived (15 min), limited exposure window
- Refresh token in httpOnly cookie: Not accessible via JavaScript, prevents XSS theft
- Both tokens transmitted via Authorization header for API calls

**Security Considerations:**
- httpOnly cookies are protected from XSS but vulnerable to CSRF
- CSRF protection via SameSite cookie attribute and CSRF token for state-changing operations
- Secure flag on cookies in production (HTTPS only)

**Implementation:**
```python
# Access token response (JSON)
{
    "access_token": "eyJ...",
    "token_type": "bearer",
    "expires_in": 900
}

# Refresh token (httpOnly cookie)
Set-Cookie: refresh_token=uuid; HttpOnly; Secure; SameSite=Strict; Max-Age=604800
```

## 4. Password Reset Security

### Decision: Token-based reset with UUID tokens, 1-hour expiry, single-use

**Rationale:**
- UUID tokens are unpredictable and resistant to enumeration
- Short expiry (1 hour) limits attack window
- Single-use prevents token reuse attacks
- Generic error messages prevent email enumeration

**Implementation:**
1. User requests password reset with email
2. System generates UUID token, stores with expiry and user association
3. Email sent with reset link containing token
4. User clicks link, validates token exists and not expired
5. User sets new password, token marked as used and all sessions invalidated
6. If token expired or used, user must request new reset

**Security:**
- Tokens stored in database with expiry timestamp
- Token marked as used immediately after password change
- All existing sessions/tokens revoked on password change

## 5. Rate Limiting and Account Lockout

### Decision: Sliding window rate limiting with progressive lockout

**Rationale:**
- Progressive lockout prevents brute force while minimizing false positives
- Sliding window avoids burst issues at window boundaries
- Different limits for login vs registration endpoints

**Implementation:**
- **Login attempts**: 5 failed attempts per 15-minute window → 15-minute lockout
- **Registration**: 10 attempts per hour from same IP → rate limited
- **Password reset**: 3 requests per hour per email → rate limited

**Tracking:**
- Store attempt counts in Redis or database with expiry
- Use sliding window algorithm for accurate counting
- Clear counts on successful authentication

## 6. Session Invalidation

### Decision: Token revocation on password change and logout

**Rationale:**
- Password change: Immediate invalidation of all active sessions
- Logout: Invalidates current session only (allows multi-device)
- Token database for tracking valid refresh tokens

**Implementation:**
- Store refresh tokens in database with user association and expiry
- On password change: Mark all user's tokens as revoked
- On logout: Mark specific token as revoked
- Token validation checks against revocation list

## 7. API Endpoint Design

### Decision: RESTful endpoints under `/api/v1/auth/`

**Endpoints:**
| Method | Path | Description |
|--------|------|-------------|
| POST | /api/v1/auth/register | Create new account |
| POST | /api/v1/auth/login | Authenticate and get tokens |
| POST | /api/v1/auth/refresh | Refresh access token |
| POST | /api/v1/auth/logout | Invalidate current session |
| POST | /api/v1/auth/password/reset/request | Request password reset |
| POST | /api/v1/auth/password/reset/confirm | Confirm password reset |
| GET | /api/v1/auth/me | Get current user info |
| PUT | /api/v1/auth/me | Update current user |

## 8. Error Response Format

### Decision: Consistent error format with error codes

**Response Structure:**
```json
{
    "detail": "Human-readable error message",
    "error_code": "ERROR_NAME",
    "field_errors": {
        "field_name": ["error message"]
    }
}
```

**Common Error Codes:**
- `AUTH_INVALID_CREDENTIALS`: Wrong username or password
- `AUTH_USER_NOT_FOUND`: User doesn't exist
- `AUTH_USER_INACTIVE`: Account disabled
- `AUTH_TOKEN_EXPIRED`: Access token expired
- `AUTH_TOKEN_INVALID`: Token malformed or tampered
- `AUTH_TOKEN_REVOKED`: Token invalidated
- `AUTH_RATE_LIMITED`: Too many attempts
- `AUTH_PASSWORD_WEAK`: Password doesn't meet requirements
- `AUTH_EMAIL_EXISTS`: Email already registered
- `AUTH_USERNAME_EXISTS`: Username already taken

## Technology Decisions Summary

| Category | Decision | Rationale |
|----------|----------|-----------|
| Auth Method | JWT tokens | Stateless, scalable, industry standard |
| Password Hashing | Django PBKDF2 | Already integrated, secure |
| Token Storage | Memory + httpOnly cookies | Security vs convenience balance |
| Token Format | JWT (HS256) | Widely supported, self-contained |
| Reset Method | UUID tokens, 1-hour expiry | Secure, single-use |
| Rate Limiting | Sliding window, 5 attempts | Balance security and UX |
| Session Mgmt | Token revocation database | Granular control |

## References

- OWASP Authentication Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
- JWT Best Practices: https://auth0.com/blog/a-look-at-the-latest-draft-for-jwt-bcp/
- Password Hashing Competition: https://www.password-hashing.net/
- Django Auth Documentation: https://docs.djangoproject.com/en/stable/topics/auth/

---

**Document Status**: Ready for Implementation
**Next Step**: Generate data-model.md with authentication entities

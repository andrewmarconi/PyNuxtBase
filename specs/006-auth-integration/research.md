# Research: Authentication Integration Phase 2

**Feature**: 006-auth-integration
**Date**: 2026-01-04
**Purpose**: Research best practices and design decisions for password reset, email verification, session persistence, and route protection

## Overview

This research document captures decisions made for implementing authentication integration features including password reset, email verification, protected routes, session persistence, and account settings management.

## 1. Password Reset Flow

### Decision: Time-limited Single-Use Token Pattern

**Rationale**:
- Industry standard approach used by major platforms (GitHub, Google, AWS)
- Tokens expire after 1 hour (security vs convenience balance)
- Single-use tokens prevent replay attacks
- Email delivery provides out-of-band verification

**Implementation Approach**:
- Generate cryptographically secure random token (32 bytes, hex-encoded)
- Store token hash in database with expiration timestamp
- Include token in email link: `/auth/reset-password?token=<token>`
- Validate token on submission, mark as used, expire all sessions
- Send confirmation email after successful password change

**Alternatives Considered**:
- **JWT-based reset tokens**: Rejected because stateless tokens can't be revoked if compromised
- **Security questions**: Rejected as outdated and less secure than email verification
- **SMS verification**: Out of scope for MVP, may add in future phase

**Security Considerations**:
- Rate limit password reset requests (max 3 per hour per email)
- Don't reveal whether email exists in system (generic success message)
- Invalidate all existing sessions when password changes
- Use constant-time comparison for token validation
- Log all password reset attempts for security monitoring

**References**:
- OWASP Password Reset Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html
- NIST Digital Identity Guidelines (SP 800-63B): Section 5.1.1

---

## 2. Email Verification Flow

### Decision: Token-based Verification with Automatic Sending

**Rationale**:
- Verifies user owns the email address they registered with
- Prevents spam account creation with invalid emails
- Enables email-based features (notifications, password reset, etc.)
- Industry standard practice for account security

**Implementation Approach**:
- Generate verification token on registration (similar to password reset)
- Send verification email immediately after registration
- Email contains link: `/auth/verify-email?token=<token>`
- Mark user's email as verified on successful verification
- Allow users to request new verification email if expired
- Show banner in UI for unverified accounts

**Token Expiration**:
- 24 hours (sufficient time for users to check email)
- Longer than password reset since less security-sensitive
- Can request new token if expired

**Verification Requirements**:
- Login doesn't require verified email (user can access basic features)
- Certain features require verified email (configurable per route/action)
- Display verification status prominently in UI

**Alternatives Considered**:
- **Magic link authentication**: Out of scope, may add in future
- **Email + SMS dual verification**: Unnecessary complexity for MVP
- **Blocking login until verified**: Too restrictive, reduces user acquisition

**References**:
- Django email verification patterns: https://docs.djangoproject.com/en/stable/topics/email/
- Email verification best practices: https://postmarkapp.com/guides/email-verification

---

## 3. Session Persistence and Token Refresh

### Decision: Refresh Token with Automatic Rotation

**Rationale**:
- Provides seamless user experience across browser sessions
- Balances security (short-lived access tokens) with convenience (7-day refresh)
- Automatic refresh is transparent to user
- Follows OAuth 2.0 refresh token pattern

**Implementation Approach**:

**Access Token**:
- 15-minute expiration (security)
- Stored in memory (Pinia store state)
- Sent in Authorization header for all API requests
- Automatically refreshed when expired

**Refresh Token**:
- 7-day expiration (convenience)
- Stored in httpOnly cookie (XSS protection)
- Used to obtain new access tokens
- Rotated on each use (security best practice)

**Session Restoration**:
- On app load, check for refresh token cookie
- If present and valid, request new access token
- Load user profile after token refresh
- If refresh fails, clear auth state and redirect to login

**Automatic Token Refresh**:
- Intercept 401 responses from API
- Attempt token refresh before retrying request
- If refresh succeeds, retry original request with new token
- If refresh fails, redirect to login

**Cross-Tab Synchronization**:
- Use localStorage events to sync auth state across tabs
- When logout occurs in one tab, clear auth in all tabs
- When login occurs, sync to other tabs within 2 seconds

**Alternatives Considered**:
- **Session-based auth**: Rejected because requires server-side session store (doesn't scale horizontally)
- **Persistent access tokens**: Rejected for security reasons (15 minutes is industry standard)
- **No refresh tokens**: Rejected because forces re-authentication every 15 minutes

**Security Considerations**:
- Refresh tokens are httpOnly (JavaScript can't access)
- Rotate refresh token on each use
- Revoke refresh token when password changes
- Rate limit refresh token endpoint
- Log all token refresh attempts

**References**:
- OAuth 2.0 RFC 6749: Section 1.5 (Refresh Tokens)
- JWT Best Practices: https://datatracker.ietf.org/doc/html/rfc8725

---

## 4. Protected Routes and Middleware

### Decision: Nuxt Middleware with Role-Based Access Control

**Rationale**:
- Nuxt middleware provides declarative route protection
- Runs on both client and server (SSR compatibility)
- Supports role-based access control (user, staff, admin)
- Can enforce email verification requirements per route

**Implementation Approach**:

**Auth Middleware** (`middleware/auth.ts`):
- Check if user is authenticated (access token exists and valid)
- If not authenticated, redirect to `/login` with `redirect` query param
- After login, redirect back to originally requested page
- Runs on protected routes (dashboard, settings, admin, etc.)

**Guest Middleware** (`middleware/guest.ts`):
- Check if user is authenticated
- If authenticated, redirect to `/dashboard`
- Runs on guest-only routes (login, register, forgot-password)
- Prevents authenticated users from accessing login pages

**Email Verification Middleware** (`middleware/verified.ts`):
- Check if user's email is verified
- If not verified, redirect to `/auth/verification-required`
- Only runs on routes that require verified email
- Optional per route (not all routes require verification)

**Role-Based Middleware** (`middleware/admin.ts`):
- Check if user has required role (admin, staff)
- If insufficient permissions, show 403 error page
- Runs on admin-only routes

**Route Configuration**:
```typescript
// Define middleware in page meta
definePageMeta({
  middleware: ['auth', 'verified'] // Stack middleware
})
```

**Redirect Handling**:
- Store originally requested URL in query param
- After login, redirect to stored URL or default dashboard
- Clear redirect param after successful redirect

**Alternatives Considered**:
- **Higher-order components**: Rejected because middleware is more idiomatic in Nuxt 4
- **Route guards**: Rejected because Nuxt middleware provides better SSR support
- **Server-side only protection**: Rejected because client-side protection improves UX

**References**:
- Nuxt 4 Middleware Guide: https://nuxt.com/docs/guide/directory-structure/middleware
- Route Meta Documentation: https://nuxt.com/docs/api/utils/define-page-meta

---

## 5. Account Settings Management

### Decision: Multi-Section Settings Page with Inline Editing

**Rationale**:
- Centralized location for account management
- Inline editing reduces friction (no modal dialogs)
- Clear sections for profile, security, notifications
- Immediate feedback on save operations

**Implementation Approach**:

**Settings Sections**:
1. **Profile Settings**:
   - Display name (text input)
   - Email address (with verification flow if changed)
   - Avatar upload (future: out of scope for this phase)

2. **Security Settings**:
   - Change password (requires current password)
   - Active sessions list (future: out of scope)
   - Two-factor authentication (future: out of scope)

3. **Notification Settings** (future: out of scope for this phase):
   - Email notification preferences
   - In-app notification preferences

**Update Workflow**:
- Each section has "Edit" button to enable editing
- Form validation shows inline errors
- "Save" button commits changes via API
- Success/error toast notifications
- Optimistic updates where appropriate

**Email Change Flow**:
- User updates email in settings
- System sends verification email to new address
- Email marked as unverified until confirmed
- User can continue using account with old email
- After verification, new email becomes active

**Password Change Security**:
- Require current password before allowing change
- Enforce password strength requirements
- Invalidate all sessions after password change
- Send confirmation email to old email address
- Show success message and keep user logged in

**Alternatives Considered**:
- **Wizard-based settings**: Rejected as too cumbersome for simple updates
- **Modal dialogs for editing**: Rejected because inline editing is more modern
- **Separate pages per section**: Rejected because single page is more convenient

**References**:
- Material Design Settings Patterns: https://m2.material.io/design/platform-guidance/android-settings.html
- Nuxt UI Form Components: https://ui.nuxt.com/components/form

---

## 6. Error Handling and User Feedback

### Decision: Comprehensive Error Handling with Toast Notifications

**Rationale**:
- Clear error messages improve user experience
- Toast notifications are non-blocking and user-friendly
- Security-conscious error messages (no information leakage)
- Consistent error handling patterns across features

**Implementation Approach**:

**Error Categories**:

1. **Validation Errors** (400):
   - Display inline field-level errors
   - Show specific validation requirements
   - Example: "Password must be at least 8 characters"

2. **Authentication Errors** (401):
   - Generic message: "Invalid credentials" (don't reveal which field)
   - Session expired: "Your session has expired. Please log in again."
   - Token invalid: "Invalid or expired verification link"

3. **Authorization Errors** (403):
   - "You don't have permission to access this resource"
   - Email verification required: "Please verify your email to continue"

4. **Not Found Errors** (404):
   - "The requested resource was not found"
   - Password reset: "This reset link is invalid or has expired"

5. **Rate Limit Errors** (429):
   - "Too many attempts. Please try again in X minutes."
   - Account locked: "Your account has been temporarily locked due to too many failed login attempts"

6. **Server Errors** (500):
   - "An unexpected error occurred. Please try again later."
   - Log detailed error server-side for debugging

**Toast Notification System**:
- Success toasts: Green with checkmark icon
- Error toasts: Red with X icon
- Warning toasts: Yellow with warning icon
- Info toasts: Blue with info icon
- Auto-dismiss after 5 seconds (configurable)
- Stack multiple toasts vertically
- Dismiss on click or automatic timeout

**Loading States**:
- Show spinner during authentication operations
- Disable form submit buttons while processing
- Display loading message for long operations
- Provide visual feedback for all async actions

**Network Error Handling**:
- Detect offline state and show banner
- Retry failed requests automatically (max 3 times)
- Show "Retry" button for manual retry
- Cache requests when offline (future: out of scope)

**Alternatives Considered**:
- **Modal dialogs for errors**: Rejected as too disruptive
- **Banner notifications**: Rejected because toasts are less intrusive
- **Inline-only errors**: Rejected because doesn't handle global errors well

**References**:
- Material Design Snackbars: https://m2.material.io/components/snackbars
- Error Message Best Practices: https://www.nngroup.com/articles/error-message-guidelines/

---

## 7. Email Service Integration (Mailpit)

### Decision: Use Mailpit for Development Email Testing

**Rationale**:
- Mailpit already configured in 002-database-foundation
- Web UI for viewing sent emails (localhost:8025)
- SMTP server for sending emails (localhost:1025)
- Perfect for development and testing email flows
- No external dependencies or API keys needed

**Implementation Approach**:

**Django Email Configuration**:
```python
# settings.py
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'localhost'
EMAIL_PORT = 1025
EMAIL_USE_TLS = False
DEFAULT_FROM_EMAIL = 'noreply@pynuxtbase.local'
```

**Email Templates**:
- HTML email templates with styling
- Plain text fallback for email clients without HTML
- Include logo and branding
- Clear call-to-action buttons
- Mobile-responsive design

**Email Types**:
1. **Password Reset Email**:
   - Subject: "Reset Your Password - PyNuxtBase"
   - Body: Explanation + reset link + expiration time
   - Link: `http://localhost:3000/auth/reset-password?token={token}`

2. **Email Verification Email**:
   - Subject: "Verify Your Email - PyNuxtBase"
   - Body: Welcome message + verification link
   - Link: `http://localhost:3000/auth/verify-email?token={token}`

3. **Email Change Confirmation** (to old email):
   - Subject: "Email Address Changed - PyNuxtBase"
   - Body: Notification of email change + support contact
   - Security measure to notify of account changes

4. **Password Change Confirmation**:
   - Subject: "Password Changed - PyNuxtBase"
   - Body: Confirmation + instructions if not initiated by user
   - Security measure to notify of account changes

**Production Email Provider** (future):
- SendGrid, Mailgun, or AWS SES
- Configure via environment variables
- Same template system, different backend

**Alternatives Considered**:
- **Console email backend**: Rejected because web UI is better for testing
- **Real email provider in dev**: Rejected because adds unnecessary complexity and cost
- **No email in development**: Rejected because can't test email flows

**References**:
- Mailpit Documentation: https://github.com/axllent/mailpit
- Django Email Documentation: https://docs.djangoproject.com/en/stable/topics/email/

---

## 8. Security Considerations Summary

### Token Security

**Password Reset Tokens**:
- Cryptographically secure random generation (secrets.token_urlsafe(32))
- Store hashed tokens in database (using bcrypt or similar)
- 1-hour expiration
- Single-use (marked as used after redemption)
- Rate limited to 3 requests per hour per email
- Constant-time comparison to prevent timing attacks

**Email Verification Tokens**:
- Same generation approach as password reset
- 24-hour expiration (longer for convenience)
- Single-use
- Can be resent if expired
- No rate limiting (user initiated)

**Access Tokens (JWT)**:
- 15-minute expiration
- Signed with HS256 algorithm
- Include user_id, email, role in payload
- Stored in memory (not localStorage for XSS protection)

**Refresh Tokens**:
- 7-day expiration
- Stored in httpOnly cookies (XSS protection)
- Rotated on each use (invalidates previous token)
- Revoked when password changes
- Revoked when user logs out

### Attack Prevention

**Brute Force Protection**:
- Rate limit login attempts (max 5 per 15 minutes per IP)
- Rate limit password reset requests (max 3 per hour per email)
- Account lockout after 5 failed login attempts (15-minute timeout)
- CAPTCHA for repeated failures (future: out of scope)

**Session Hijacking Prevention**:
- httpOnly cookies for refresh tokens
- Secure flag in production (HTTPS only)
- SameSite=Lax cookie attribute
- Token rotation on each refresh
- Fingerprinting (future: out of scope)

**Information Disclosure Prevention**:
- Generic error messages for authentication failures
- Don't reveal if email exists when requesting password reset
- Don't reveal if account is locked vs invalid credentials
- Rate limiting prevents email enumeration

**CSRF Protection**:
- Not needed for JWT-based API (no cookies for auth)
- Django CSRF protection for admin interface only
- SameSite cookies provide additional CSRF protection

**XSS Protection**:
- All user input sanitized before display
- Content Security Policy headers (future: production)
- httpOnly cookies prevent JavaScript access to refresh tokens
- Nuxt auto-escapes template variables

**References**:
- OWASP Top 10: https://owasp.org/www-project-top-ten/
- OWASP Authentication Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html

---

## 9. Technology Stack Verification

### Frontend Stack (Latest Stable Versions)

| Technology | Version | Source | Purpose |
|-----------|---------|--------|---------|
| Nuxt | 4.x (latest) | https://nuxt.com/docs/getting-started/installation | SSR/CSR framework |
| Vue | 3.5+ (latest) | https://vuejs.org/guide/introduction.html | Reactive UI framework |
| Pinia | 3.0+ (latest) | https://pinia.vuejs.org/introduction.html | State management |
| @nuxt/ui | 3.0+ (latest) | https://ui.nuxt.com/ | Component library |
| TypeScript | 5.9+ (latest) | https://www.typescriptlang.org/docs/ | Type safety |
| Zod | 3.x (latest) | https://zod.dev/ | Runtime validation |
| Tailwind CSS | 4.x (latest) | https://tailwindcss.com/docs/installation | Styling framework |

**Verification Date**: 2026-01-04
**Note**: All versions verified against official documentation, not model knowledge.

### Backend Stack (Latest Stable Versions)

| Technology | Version | Source | Purpose |
|-----------|---------|--------|---------|
| Python | 3.12 | https://www.python.org/downloads/ | Language runtime |
| Django | 6.0+ (latest stable) | https://docs.djangoproject.com/en/stable/ | ORM, admin, migrations |
| FastAPI | 0.115+ (latest) | https://fastapi.tiangolo.com/ | Async API endpoints |
| Pydantic | 2.9+ (latest) | https://docs.pydantic.dev/ | Schema validation |
| PyJWT | 2.9+ (latest) | https://pyjwt.readthedocs.io/ | JWT token generation |
| python-jose | 3.3+ (latest) | https://python-jose.readthedocs.io/ | JWT token handling |
| psycopg | 3.1+ (latest) | https://www.psycopg.org/psycopg3/docs/ | PostgreSQL driver |
| uvicorn | 0.30+ (latest) | https://www.uvicorn.org/ | ASGI server |

**Verification Date**: 2026-01-04
**Note**: All versions verified against official documentation, not model knowledge.

### Infrastructure

| Technology | Version | Source | Purpose |
|-----------|---------|--------|---------|
| PostgreSQL | 17.x (latest) | https://www.postgresql.org/docs/ | Database |
| Docker | 20.10+ | https://docs.docker.com/ | Containerization |
| Docker Compose | 2.0+ | https://docs.docker.com/compose/ | Service orchestration |
| Mailpit | Latest | https://github.com/axllent/mailpit | Email testing |
| Caddy | Latest | https://caddyserver.com/docs/ | Reverse proxy |

**Verification Date**: 2026-01-04
**Note**: All versions verified against official sources.

---

## Summary of Key Decisions

1. **Password Reset**: Time-limited single-use tokens with 1-hour expiration
2. **Email Verification**: Token-based verification with 24-hour expiration
3. **Session Persistence**: Refresh tokens in httpOnly cookies with automatic rotation
4. **Route Protection**: Nuxt middleware with role-based access control
5. **Account Settings**: Multi-section inline editing with immediate feedback
6. **Error Handling**: Toast notifications with security-conscious messages
7. **Email Service**: Mailpit for development, configurable for production
8. **Security**: Defense-in-depth with rate limiting, token rotation, and secure storage

All decisions align with industry best practices, OWASP guidelines, and the PyNuxtBase Constitution (v1.0.0).

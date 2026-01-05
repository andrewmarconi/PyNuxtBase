# Feature Demo Script: 006-auth-integration

This script demonstrates all 6 user stories of the Authentication Integration Phase 2 feature.

## Prerequisites

1. Docker services running:
   ```bash
   cd docker && docker compose up -d
   ```

2. Backend running:
   ```bash
   cd src/backend && uvicorn main:app --reload
   ```

3. Frontend running:
   ```bash
   cd src/frontend && npm run dev
   ```

---

## User Story 5: Protected Routes (Priority: P1)

**Goal**: Enforce authentication on protected pages

### Demo Steps:
1. Open browser to http://localhost:3000/dashboard
2. Observe redirect to `/login?redirect=/dashboard`
3. Log in with existing credentials
4. Observe automatic redirect back to `/dashboard`

### Manual Test:
```bash
# Try accessing protected route without auth
curl -H "Authorization: Bearer invalid" http://localhost:8000/api/v1/auth/me
# Should return 401 Unauthorized
```

---

## User Story 1: Password Reset Flow (Priority: P1)

**Goal**: Users can reset forgotten passwords through email

### Demo Steps:
1. Navigate to http://localhost:3000/login
2. Click "Forgot password?" link
3. Enter email address (e.g., `test@example.com`)
4. Observe success message
5. Check Mailpit at http://localhost:8025 for reset email
6. Click the reset link in the email
7. Enter new password (min 8 characters)
8. Submit and observe success
9. Log in with new password

### Backend Test:
```bash
# Request password reset
curl -X POST http://localhost:8000/api/v1/auth/password/reset/request \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com"}'

# Check Mailpit for email
curl http://localhost:8025/api/v1/messages

# Confirm reset (replace with actual tokens from email)
curl -X POST http://localhost:8000/api/v1/auth/password/reset/confirm \
  -H "Content-Type: application/json" \
  -d '{"token":"<request-id>","plaintext_token":"<token>","new_password":"NewPass123!"}'
```

---

## User Story 2: Email Verification Flow (Priority: P1)

**Goal**: New users can verify their email address

### Demo Steps:
1. Navigate to http://localhost:3000/register
2. Fill in registration form
3. Submit and observe redirect to verification-sent page
4. Check Mailpit for verification email
5. Click the verification link
6. Observe success message
7. Login and see VerificationBanner disappear

### Manual Test:
```bash
# Register new user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"newuser@example.com","password":"Test123!@#","username":"newuser","name":"New User"}'

# Check verification status
TOKEN=$(curl -s http://localhost:8000/api/v1/auth/login \
  -X POST -H "Content-Type: application/json" \
  -d '{"email":"newuser@example.com","password":"Test123!@#"}' | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

curl http://localhost:8000/api/v1/auth/email/status \
  -H "Authorization: Bearer $TOKEN"

# Resend verification email
curl -X POST http://localhost:8000/api/v1/auth/email/verification/resend \
  -H "Authorization: Bearer $TOKEN"
```

---

## User Story 4: Session Persistence (Priority: P2)

**Goal**: Users stay logged in across browser restarts

### Demo Steps:
1. Log in to the application
2. Refresh the browser page
3. Observe user remains authenticated
4. Close browser tab completely
5. Reopen browser and navigate to app
6. Observe user still authenticated (if within 7 days)

### Backend Test:
```bash
# Login and get tokens
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123!@#"}'

# Refresh access token
REFRESH_TOKEN="<refresh-token-from-login>"
curl -X POST http://localhost:8000/api/v1/auth/refresh \
  -H "Content-Type: application/json" \
  -d "{\"refresh_token\":\"$REFRESH_TOKEN\"}"
```

---

## User Story 3: Account Settings (Priority: P2)

**Goal**: Users can manage their account settings

### Demo Steps:
1. Navigate to http://localhost:3000/settings
2. **Profile Tab**:
   - View current profile information
   - Update display name
   - Save and observe success toast
3. **Security Tab**:
   - Change password (requires current password)
   - Observe success message
   - Note: All other sessions are invalidated

### Backend Test:
```bash
# Get current user info
TOKEN="<access-token>"
curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer $TOKEN"

# Update profile
curl -X PUT http://localhost:8000/api/v1/users/me/profile \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Updated Name","username":"newusername"}'

# Change password
curl -X POST http://localhost:8000/api/v1/auth/password/change \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"current_password":"OldPass123!@#","new_password":"NewPass123!@#"}'
```

---

## User Story 6: Error Handling (Priority: P2)

**Goal**: Clear error messages for authentication issues

### Demo Scenarios:

1. **Invalid Credentials**:
   - Try logging in with wrong password
   - Observe: "Invalid email or password" message

2. **Expired Reset Link**:
   - Use an old password reset link
   - Observe: "Link expired" message with option to request new

3. **Rate Limiting**:
   - Attempt 6+ failed logins
   - Observe: "Too many failed login attempts" with 15-minute countdown

4. **Network Error**:
   - Disconnect network while logging in
   - Observe: "Connection lost" message with retry button

### Backend Test:
```bash
# Trigger rate limit (5 failed attempts)
for i in {1..6}; do
  curl -s -X POST http://localhost:8000/api/v1/auth/login \
    -H "Content-Type: application/json" \
    -d '{"email":"test@example.com","password":"wrongpassword"}'
done
```

---

## Quick Reference: API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/v1/auth/register | Register new user |
| POST | /api/v1/auth/login | Login and get tokens |
| POST | /api/v1/auth/refresh | Refresh access token |
| POST | /api/v1/auth/logout | Logout and revoke token |
| GET | /api/v1/auth/me | Get current user |
| POST | /api/v1/auth/password/reset/request | Request password reset |
| POST | /api/v1/auth/password/reset/confirm | Confirm password reset |
| POST | /api/v1/auth/password/change | Change password (auth) |
| POST | /api/v1/auth/email/verify | Verify email |
| POST | /api/v1/auth/email/verification/resend | Resend verification |
| GET | /api/v1/auth/email/status | Get verification status |

### Users
| Method | Endpoint | Description |
|--------|----------|-------------|
| PUT | /api/v1/users/me/profile | Update profile |
| PUT | /api/v1/users/me/email | Change email |
| PUT | /api/v1/users/me/password | Change password |

---

## Cleanup

To reset the demo environment:

```bash
# Remove test user
cd src/backend
python manage.py shell -c "from app.django_app.apps.users.models import User; User.objects.filter(email='test@example.com').delete()"

# Clear Mailpit
curl -X DELETE http://localhost:8025/api/v1/messages
```

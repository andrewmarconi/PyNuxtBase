# Quickstart: Authentication Integration Phase 2

**Feature**: 006-auth-integration
**Date**: 2026-01-04
**Purpose**: Quick guide to implementing and testing password reset, email verification, and account settings

## Prerequisites

Before starting this feature, ensure:

1. ✅ **004-auth-system** is complete (backend JWT authentication)
2. ✅ **005-frontend-foundation** is complete (Nuxt 4 frontend setup)
3. ✅ **002-database-foundation** is complete (PostgreSQL + Mailpit)
4. ✅ Infrastructure services running: `cd docker && docker compose up -d`
5. ✅ Backend dependencies installed: `cd src/backend && uv pip install -r requirements.txt`
6. ✅ Frontend dependencies installed: `cd src/frontend && npm install`

---

## Development Workflow

### Phase 1: Backend Models & Migrations

**Goal**: Create database models for password reset and email verification

**Steps**:

1. **Add email verification field to User model**:
   ```bash
   cd src/backend/app/django_app/apps/users
   # Edit models.py to add email_verified and email_verified_at fields
   ```

2. **Create PasswordResetRequest model**:
   ```bash
   cd src/backend/app/django_app/apps/auth
   # Create/edit models.py with PasswordResetRequest model
   # Register in admin.py for Django admin access
   ```

3. **Create EmailVerification model**:
   ```bash
   # Add EmailVerification model to same models.py file
   # Register in admin.py
   ```

4. **Generate and run migrations**:
   ```bash
   cd src/backend
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Verify in Django admin**:
   ```bash
   python main.py  # Start server
   # Visit http://localhost:8000/cp/admin
   # Check that new models appear in admin
   ```

**Success Criteria**:
- ✅ Migrations run without errors
- ✅ Models visible in Django admin
- ✅ User model has email_verified field

---

### Phase 2: Email Service Layer

**Goal**: Implement email sending functionality using Mailpit

**Steps**:

1. **Create email service**:
   ```bash
   cd src/backend/app/api/services
   # Create email_service.py with send_email function
   ```

2. **Configure Django email backend**:
   ```python
   # In settings.py
   EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
   EMAIL_HOST = 'localhost'
   EMAIL_PORT = 1025
   DEFAULT_FROM_EMAIL = 'noreply@pynuxtbase.local'
   ```

3. **Create email templates**:
   ```bash
   mkdir -p src/backend/app/templates/emails
   # Create password_reset.html and email_verification.html
   ```

4. **Test email sending**:
   ```bash
   python manage.py shell
   >>> from app.api.services.email_service import send_email
   >>> send_email('test@example.com', 'Test', 'This is a test')
   # Check Mailpit UI at http://localhost:8025
   ```

**Success Criteria**:
- ✅ Email appears in Mailpit UI
- ✅ Email has correct styling and content
- ✅ Links in email are correctly formatted

---

### Phase 3: Password Reset API

**Goal**: Implement password reset request and confirm endpoints

**Steps**:

1. **Create Pydantic schemas**:
   ```bash
   cd src/backend/app/api/schemas
   # Create password_reset.py with request/confirm schemas
   ```

2. **Create password reset service**:
   ```bash
   cd src/backend/app/api/services
   # Create password_reset_service.py with business logic
   ```

3. **Add API endpoints**:
   ```bash
   cd src/backend/app/api/routers
   # Edit auth.py to add /password/reset/request and /password/reset/confirm
   ```

4. **Test with curl**:
   ```bash
   # Request password reset
   curl -X POST http://localhost:8000/api/v1/auth/password/reset/request \
     -H "Content-Type: application/json" \
     -d '{"email":"user@example.com"}'

   # Check Mailpit for email with token
   # Copy token from email link

   # Confirm password reset
   curl -X POST http://localhost:8000/api/v1/auth/password/reset/confirm \
     -H "Content-Type: application/json" \
     -d '{"token":"<token>","new_password":"NewPassword123!"}'
   ```

**Success Criteria**:
- ✅ Password reset request returns 200
- ✅ Email received in Mailpit with token link
- ✅ Password reset confirm returns 200
- ✅ User can log in with new password

---

### Phase 4: Email Verification API

**Goal**: Implement email verification and resend endpoints

**Steps**:

1. **Create Pydantic schemas**:
   ```bash
   cd src/backend/app/api/schemas
   # Create email_verification.py
   ```

2. **Create email verification service**:
   ```bash
   cd src/backend/app/api/services
   # Create email_verification_service.py
   ```

3. **Add API endpoints**:
   ```bash
   cd src/backend/app/api/routers
   # Edit auth.py to add /email/verify and /email/verification/resend
   ```

4. **Test email verification flow**:
   ```bash
   # Register new user (triggers verification email)
   curl -X POST http://localhost:8000/api/v1/auth/register \
     -H "Content-Type: application/json" \
     -d '{"email":"newuser@example.com","username":"newuser","password":"Password123!"}'

   # Check Mailpit for verification email
   # Copy token from verification link

   # Verify email
   curl -X POST http://localhost:8000/api/v1/auth/email/verify \
     -H "Content-Type: application/json" \
     -d '{"token":"<token>"}'

   # Check user.email_verified is now True
   ```

**Success Criteria**:
- ✅ Verification email sent on registration
- ✅ Email verification updates user.email_verified
- ✅ Resend endpoint sends new verification email

---

### Phase 5: Frontend - Password Reset Pages

**Goal**: Create password reset UI flow

**Steps**:

1. **Create password reset composable**:
   ```bash
   cd src/frontend/app/composables/api
   # Create usePasswordReset.ts
   ```

2. **Create password reset request page**:
   ```bash
   cd src/frontend/app/pages/auth
   # Create forgot-password.vue
   ```

3. **Create password reset confirm page**:
   ```bash
   # Create reset-password.vue (receives token as query param)
   ```

4. **Add "Forgot password" link to login page**:
   ```bash
   cd src/frontend/app/pages
   # Edit login.vue to add link to /auth/forgot-password
   ```

5. **Test manually**:
   ```bash
   npm run dev  # Start frontend
   # Visit http://localhost:3000/login
   # Click "Forgot password"
   # Enter email, check Mailpit for email
   # Click link in email, should redirect to reset-password page
   # Enter new password, should redirect to login
   ```

**Success Criteria**:
- ✅ Forgot password page accessible from login
- ✅ Email sent and appears in Mailpit
- ✅ Reset password page validates token
- ✅ Success message shown after password reset
- ✅ Can log in with new password

---

### Phase 6: Frontend - Email Verification

**Goal**: Create email verification UI and banners

**Steps**:

1. **Create email verification composable**:
   ```bash
   cd src/frontend/app/composables/api
   # Create useEmailVerification.ts
   ```

2. **Create verification banner component**:
   ```bash
   cd src/frontend/app/components/ui
   # Create VerificationBanner.vue
   ```

3. **Create email verification pages**:
   ```bash
   cd src/frontend/app/pages/auth
   # Create verify-email.vue (receives token as query param)
   # Create verification-sent.vue (confirmation page)
   ```

4. **Add banner to layout**:
   ```bash
   cd src/frontend/app/layouts
   # Edit default.vue to show VerificationBanner for unverified users
   ```

5. **Test verification flow**:
   ```bash
   # Register new account
   # Should see verification banner after login
   # Check Mailpit for verification email
   # Click verification link
   # Should see success message and banner disappears
   ```

**Success Criteria**:
- ✅ Verification banner shows for unverified accounts
- ✅ Banner has "Resend" button that works
- ✅ Verification link redirects correctly
- ✅ Success message shown after verification
- ✅ Banner disappears after verification

---

### Phase 7: Frontend - Protected Routes

**Goal**: Implement authentication middleware for route protection

**Steps**:

1. **Create auth middleware**:
   ```bash
   cd src/frontend/app/middleware
   # Create auth.ts (checks authentication, redirects to login)
   # Create guest.ts (redirects authenticated users to dashboard)
   # Create verified.ts (checks email verification)
   ```

2. **Apply middleware to routes**:
   ```bash
   cd src/frontend/app/pages
   # Add middleware: ['auth'] to dashboard.vue
   # Add middleware: ['auth'] to settings.vue
   # Add middleware: ['guest'] to login.vue
   # Add middleware: ['auth', 'verified'] to admin pages (if any)
   ```

3. **Test route protection**:
   ```bash
   # While logged out, try to access /dashboard
   # Should redirect to /login with redirect param
   # Log in, should redirect back to /dashboard

   # While logged in, try to access /login
   # Should redirect to /dashboard
   ```

**Success Criteria**:
- ✅ Unauthenticated users redirected to login
- ✅ Redirect param preserved and used after login
- ✅ Authenticated users can't access guest pages
- ✅ Email verification requirement enforced on specific routes

---

### Phase 8: Frontend - Session Persistence

**Goal**: Implement session restoration and automatic token refresh

**Steps**:

1. **Extend auth store**:
   ```bash
   cd src/frontend/app/store
   # Edit auth.ts to add:
   #   - initializeAuth() method (called on app load)
   #   - Auto-refresh logic in refreshAccessToken()
   #   - Cross-tab sync using localStorage events
   ```

2. **Add auth initialization plugin**:
   ```bash
   cd src/frontend/app/plugins
   # Create auth-init.ts to call initializeAuth() on app load
   ```

3. **Add API interceptor for token refresh**:
   ```bash
   cd src/frontend/app/composables/api
   # Edit base.ts to add response interceptor:
   #   - Catch 401 responses
   #   - Attempt token refresh
   #   - Retry original request with new token
   #   - Redirect to login if refresh fails
   ```

4. **Test session persistence**:
   ```bash
   # Log in
   # Refresh page → should stay logged in
   # Close browser
   # Reopen and visit site → should auto-login with refresh token
   # Wait for access token to expire (15 min)
   # Make API request → should auto-refresh and succeed
   ```

**Success Criteria**:
- ✅ Session persists across page refreshes
- ✅ Session persists across browser restarts (7 days)
- ✅ Access token auto-refreshes transparently
- ✅ User redirected to login if refresh fails

---

### Phase 9: Frontend - Account Settings

**Goal**: Create account settings page with profile and password management

**Steps**:

1. **Create account settings page**:
   ```bash
   cd src/frontend/app/pages
   # Edit settings.vue to add tabs for Profile, Security
   ```

2. **Create profile settings section**:
   - Display name editor
   - Email change (with verification flow)
   - Form validation and saving

3. **Create security settings section**:
   - Password change form (requires current password)
   - Session invalidation notice

4. **Test account settings**:
   ```bash
   # Visit /settings while logged in
   # Update display name → should save and reflect in UI
   # Change password → should invalidate other sessions
   # Change email → should send verification to new email
   # Verify new email → should update user.email
   ```

**Success Criteria**:
- ✅ Settings page accessible and well-designed
- ✅ Profile updates save correctly
- ✅ Password change requires current password
- ✅ Email change sends verification
- ✅ Success/error toasts display correctly

---

### Phase 10: Error Handling & Polish

**Goal**: Add comprehensive error handling and user feedback

**Steps**:

1. **Review all error scenarios**:
   - Invalid tokens (password reset, email verification)
   - Expired tokens
   - Rate limiting
   - Network errors
   - Validation errors

2. **Ensure toast notifications**:
   ```bash
   cd src/frontend/app/composables
   # Verify useNotifications.ts is used everywhere
   # Success toasts for positive actions
   # Error toasts for failures
   # Clear, actionable messages
   ```

3. **Add loading states**:
   - Buttons show spinners during async operations
   - Forms disable during submission
   - Loading messages for long operations

4. **Test edge cases**:
   - Use expired tokens
   - Request password reset many times (rate limit)
   - Try to verify already-verified email
   - Network errors (turn off backend)

**Success Criteria**:
- ✅ All error scenarios handled gracefully
- ✅ Toast notifications appear for all actions
- ✅ Loading states show during operations
- ✅ Error messages are clear and actionable

---

## Testing the Complete Feature

### End-to-End Test Scenarios

**Scenario 1: New User Registration with Email Verification**

1. Register new account at `/register`
2. Log in → see verification banner
3. Check Mailpit for verification email
4. Click verification link → success message
5. Banner disappears
6. User.email_verified = true in database

**Scenario 2: Password Reset Flow**

1. Visit `/login`, click "Forgot password"
2. Enter email, submit
3. Check Mailpit for password reset email
4. Click reset link → redirected to reset password page
5. Enter new password, submit
6. Success message, redirected to login
7. Log in with new password → success

**Scenario 3: Account Settings Management**

1. Log in and visit `/settings`
2. Update display name → see success toast
3. Change password (provide current password)
4. Success toast, sessions invalidated notice
5. Change email → verification sent to new email
6. Check Mailpit, click verification link
7. Email updated, see success message

**Scenario 4: Protected Routes**

1. While logged out, visit `/dashboard`
2. Redirected to `/login?redirect=/dashboard`
3. Log in → redirected back to `/dashboard`
4. While logged in, visit `/login`
5. Redirected to `/dashboard`

**Scenario 5: Session Persistence**

1. Log in
2. Refresh page → stay logged in
3. Close browser, reopen → auto-login
4. Wait 15 minutes, make API request
5. Token auto-refreshes, request succeeds

---

## Common Issues & Solutions

### Issue: Emails not appearing in Mailpit

**Solution**:
```bash
# Check Mailpit is running
docker compose -f docker/docker-compose.yml ps mailpit

# Check Django email settings
cd src/backend
python manage.py shell
>>> from django.core.mail import send_mail
>>> send_mail('Test', 'Body', 'noreply@pynuxtbase.local', ['test@example.com'])

# Visit Mailpit UI: http://localhost:8025
```

### Issue: Token validation fails

**Solution**:
- Verify token is being extracted correctly from URL
- Check token hasn't expired
- Ensure token hash matches database record
- Verify constant-time comparison is used

### Issue: Middleware infinite redirect loop

**Solution**:
- Check middleware conditions carefully
- Ensure guest middleware doesn't apply to protected routes
- Verify redirect parameter is being cleared

### Issue: Session not persisting

**Solution**:
- Check refresh token cookie is being set (httpOnly)
- Verify token refresh logic in auth store
- Check initializeAuth() is being called on app load
- Ensure plugin is registered in nuxt.config.ts

---

## Next Steps

After completing this feature:

1. **Run full test suite**:
   ```bash
   # Backend
   cd src/backend && pytest

   # Frontend
   cd src/frontend && npm run test
   ```

2. **Update documentation**:
   - Update README.md with new auth features
   - Document environment variables for email
   - Add screenshots to docs/

3. **Review with team**:
   - Demo all user flows
   - Get feedback on UX
   - Security review of token handling

4. **Plan next phase**:
   - Consider adding 2FA (future feature)
   - Social OAuth integration (future feature)
   - Session management UI (future feature)

---

## Resources

- **Spec**: [spec.md](./spec.md)
- **Plan**: [plan.md](./plan.md)
- **Data Model**: [data-model.md](./data-model.md)
- **API Contracts**: [contracts/](./contracts/)
- **Research**: [research.md](./research.md)

- **Mailpit UI**: http://localhost:8025
- **API Docs**: http://localhost:8000/api/docs
- **Django Admin**: http://localhost:8000/cp/admin

- **Nuxt Documentation**: https://nuxt.com/docs
- **Django Documentation**: https://docs.djangoproject.com/
- **FastAPI Documentation**: https://fastapi.tiangolo.com/

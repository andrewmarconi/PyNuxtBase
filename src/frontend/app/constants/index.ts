// ============================================================================
// API Endpoints and Feature Flags for PyNuxtBase Frontend
// Generated from data-model.md
// ============================================================================

// API Configuration
export const API_BASE = process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:8000/api'

// API Endpoints
export const API_ENDPOINTS = {
  // Auth endpoints
  AUTH: {
    LOGIN: '/auth/login',
    REGISTER: '/auth/register',
    REFRESH: '/auth/refresh',
    LOGOUT: '/auth/logout',
    ME: '/auth/me',
    PASSWORD_RESET_REQUEST: '/auth/password/reset',
    PASSWORD_RESET_CONFIRM: '/auth/password/reset/confirm',
    PASSWORD_CHANGE: '/auth/password/change',
    EMAIL_VERIFY: '/auth/email/verify',
    EMAIL_VERIFICATION_RESEND: '/auth/email/verification/resend',
    EMAIL_STATUS: '/auth/email/status',
    USERS_ME_PROFILE: '/users/me/profile',
    USERS_ME_EMAIL: '/users/me/email',
    USERS_ME_PASSWORD: '/users/me/password',
  } as const,

  // User endpoints
  USERS: '/users',
  USER_BY_ID: (id: string) => `/users/${id}`,
} as const

// Navigation Routes
export const NAVIGATION_ROUTES = {
  HOME: '/',
  LOGIN: '/login',
  REGISTER: '/register',
  DASHBOARD: '/dashboard',
  SETTINGS: '/settings',
  USERS: '/users',
  PROFILE: '/profile',
  FORGOT_PASSWORD: '/forgot-password',
  RESET_PASSWORD: '/reset-password',
  VERIFY_EMAIL: '/verify-email',
  VERIFICATION_SENT: '/verification-sent',
} as const

// Feature Flags (Future phases)
export const FEATURE_FLAGS = {
  DARK_MODE: false,
  I18N: false,
  PWA: false,
  SOCIAL_AUTH: false,
  TWO_FACTOR: false,
} as const

// Toast Durations (ms)
export const TOAST_DURATION = {
  SUCCESS: 5000,
  ERROR: 8000,
  WARNING: 6000,
  INFO: 5000,
} as const

// Pagination Defaults
export const PAGINATION_DEFAULTS = {
  DEFAULT_PAGE: 1,
  DEFAULT_PAGE_SIZE: 20,
  MAX_PAGE_SIZE: 100,
} as const

// Validation Rules
export const VALIDATION_RULES = {
  USERNAME_MIN_LENGTH: 1,
  USERNAME_MAX_LENGTH: 150,
  NAME_MIN_LENGTH: 1,
  NAME_MAX_LENGTH: 150,
  PASSWORD_MIN_LENGTH: 8,
  EMAIL_MAX_LENGTH: 254,
} as const

// User Roles
export const USER_ROLES = {
  ADMIN: 'admin',
  STAFF: 'staff',
  USER: 'user',
} as const

// HTTP Status Codes
export const HTTP_STATUS = {
  OK: 200,
  CREATED: 201,
  NO_CONTENT: 204,
  BAD_REQUEST: 400,
  UNAUTHORIZED: 401,
  FORBIDDEN: 403,
  NOT_FOUND: 404,
  UNPROCESSABLE_ENTITY: 422,
  INTERNAL_SERVER_ERROR: 500,
} as const

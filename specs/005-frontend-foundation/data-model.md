# Data Model: Frontend Foundation

**Feature**: 005-frontend-foundation  
**Date**: 2026-01-04

## Frontend Data Structures

This section describes the frontend data structures, state management patterns, and types used in the application.

### State Management

#### Auth State (Pinia Store)

```typescript
interface AuthState {
  user: User | null
  accessToken: string | null
  isAuthenticated: boolean
  isLoading: boolean
}

interface User {
  id: string
  username: string
  email: string
  name: string
  role: 'admin' | 'staff' | 'user'
  isActive: boolean
  isStaff: boolean
  isSuperuser: boolean
  createdAt: string
  lastLogin: string | null
}
```

#### UI State

```typescript
interface Toast {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  message: string
  duration?: number
}

interface LoadingState {
  isLoading: boolean
  message?: string
}
```

### API Response Types

#### Paginated Response

```typescript
interface PaginatedResponse<T> {
  data: T[]
  total: number
  page: number
  pageSize: number
  pages: number
}
```

#### Error Response

```typescript
interface ApiError {
  detail: string
  errorCode?: string
}
```

### Component Props Types

#### Button Props

```typescript
interface ButtonProps {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger'
  size?: 'sm' | 'md' | 'lg'
  disabled?: boolean
  loading?: boolean
  type?: 'button' | 'submit' | 'reset'
}
```

#### Input Props

```typescript
interface InputProps {
  modelValue: string
  label?: string
  placeholder?: string
  error?: string
  type?: 'text' | 'email' | 'password' | 'number'
  disabled?: boolean
  required?: boolean
}
```

#### Card Props

```typescript
interface CardProps {
  title?: string
  padding?: 'none' | 'sm' | 'md' | 'lg'
  hoverable?: boolean
}
```

### Navigation Types

#### Navigation Item

```typescript
interface NavigationItem {
  label: string
  to: string
  icon?: string
  children?: NavigationItem[]
  visible?: () => boolean
}
```

#### Breadcrumb Item

```typescript
interface BreadcrumbItem {
  label: string
  to?: string
}
```

### Layout Types

#### Page Header

```typescript
interface PageHeader {
  title: string
  description?: string
  breadcrumbs?: BreadcrumbItem[]
  actions?: ButtonProps[]
}
```

## Validation Schemas (Zod)

### Login Form

```typescript
const loginSchema = z.object({
  email: z.string().email('Invalid email address'),
  password: z.string().min(8, 'Password must be at least 8 characters'),
})
```

### Register Form

```typescript
const registerSchema = z.object({
  username: z.string().min(1).max(150),
  email: z.string().email('Invalid email address'),
  name: z.string().min(1).max(150),
  password: z.string().min(8, 'Password must be at least 8 characters'),
})
```

## Constants

### API Endpoints

```typescript
const API_ENDPOINTS = {
  USERS: '/api/v1/users',
  AUTH: {
    LOGIN: '/api/v1/auth/login',
    REGISTER: '/api/v1/auth/register',
    REFRESH: '/api/v1/auth/refresh',
    LOGOUT: '/api/v1/auth/logout',
    ME: '/api/v1/auth/me',
    PASSWORD_RESET: '/api/v1/auth/password/reset',
    PASSWORD_CHANGE: '/api/v1/auth/password/change',
  },
} as const
```

### Feature Flags

```typescript
const FEATURE_FLAGS = {
  DARK_MODE: false, // Future phase
  I18N: false,      // Future phase
  PWA: false,       // Future phase
} as const
```

### Toast Duration

```typescript
const TOAST_DURATION = {
  SUCCESS: 5000,
  ERROR: 8000,
  WARNING: 6000,
  INFO: 5000,
} as const
```

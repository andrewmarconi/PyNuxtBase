// ============================================================================
// Common TypeScript Interfaces for PyNuxtBase Frontend
// Generated from data-model.md
// ============================================================================

// User Types
export interface User {
  id: string
  username: string
  email: string
  name: string
  role: UserRole
  isActive: boolean
  isStaff: boolean
  isSuperuser: boolean
  createdAt: string
  lastLogin: string | null
}

export type UserRole = 'admin' | 'staff' | 'user'

// Auth State
export interface AuthState {
  user: User | null
  accessToken: string | null
  refreshToken: string | null
  isAuthenticated: boolean
  isLoading: boolean
}

// Auth Credentials
export interface LoginCredentials {
  email: string
  password: string
}

export interface RegisterData {
  username: string
  email: string
  name: string
  password: string
}

// API Response Types
export interface ApiResponse<T> {
  data: T
  message?: string
  error?: ApiError
}

export interface ApiError {
  detail: string
  errorCode?: string
}

export interface PaginatedResponse<T> {
  data: T[]
  total: number
  page: number
  pageSize: number
  pages: number
}

// UI State Types
export interface Toast {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  message: string
  duration?: number
}

export interface LoadingState {
  isLoading: boolean
  message?: string
}

// Navigation Types
export interface NavigationItem {
  label: string
  to: string
  icon?: string
  children?: NavigationItem[]
  visible?: () => boolean
}

export interface BreadcrumbItem {
  label: string
  to?: string
}

export interface PageHeader {
  title: string
  description?: string
  breadcrumbs?: BreadcrumbItem[]
  actions?: ButtonProps[]
}

// Component Props Types
export interface ButtonProps {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger'
  size?: 'sm' | 'md' | 'lg'
  disabled?: boolean
  loading?: boolean
  type?: 'button' | 'submit' | 'reset'
  onClick?: () => void
}

export interface InputProps {
  modelValue: string
  label?: string
  placeholder?: string
  error?: string
  type?: 'text' | 'email' | 'password' | 'number' | 'tel' | 'url'
  disabled?: boolean
  required?: boolean
  name?: string
  id?: string
}

export interface CardProps {
  title?: string
  padding?: 'none' | 'sm' | 'md' | 'lg'
  hoverable?: boolean
}

// Form Types
export interface FormField {
  name: string
  value: string
  touched: boolean
  error?: string
}

export interface FormState {
  fields: Record<string, FormField>
  isSubmitting: boolean
  isValid: boolean
}

// Error Types
export interface ErrorState {
  hasError: boolean
  message?: string
  code?: string
  retryAction?: () => void
}

// Pagination Types
export interface PaginationParams {
  page?: number
  pageSize?: number
  sortBy?: string
  sortOrder?: 'asc' | 'desc'
}

export interface FilterParams {
  search?: string
  isActive?: boolean
  role?: UserRole
}

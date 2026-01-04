// ============================================================================
// Component Props TypeScript Interfaces for PyNuxtBase Frontend
// Generated from data-model.md for Phase 4 (User Story 2)
// ============================================================================

// Button Component Props
export interface ButtonProps {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger'
  size?: 'sm' | 'md' | 'lg'
  disabled?: boolean
  loading?: boolean
  type?: 'button' | 'submit' | 'reset'
  to?: string
  block?: boolean
}

// Input Component Props
export interface InputProps {
  modelValue: string | number
  label?: string
  placeholder?: string
  error?: string
  type?: 'text' | 'email' | 'password' | 'number' | 'tel' | 'url' | 'search'
  disabled?: boolean
  required?: boolean
  name?: string
  id?: string
  autocomplete?: string
}

// Card Component Props
export interface CardProps {
  title?: string
  subtitle?: string
  padding?: 'none' | 'sm' | 'md' | 'lg'
  hoverable?: boolean
  bordered?: boolean
}

// Toast Component Props
export interface ToastProps {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  message: string
  duration?: number
  persistent?: boolean
}

// Loading Component Props
export interface LoadingProps {
  size?: 'sm' | 'md' | 'lg'
  text?: string
  variant?: 'spinner' | 'dots' | 'bars' | 'skeleton'
}

// Skeleton Component Props
export interface SkeletonProps {
  variant?: 'text' | 'circular' | 'rectangular' | 'card'
  width?: string | number
  height?: string | number
  lines?: number
  animated?: boolean
}

// Modal Component Props
export interface ModalProps {
  isOpen: boolean
  title?: string
  size?: 'sm' | 'md' | 'lg' | 'xl'
  closable?: boolean
  persistent?: boolean
}

// Dropdown/ Select Props
export interface DropdownItem {
  label: string
  value: string | number
  disabled?: boolean
  divider?: boolean
}

export interface DropdownProps {
  modelValue: string | number
  items: DropdownItem[]
  placeholder?: string
  label?: string
  error?: string
  disabled?: boolean
  searchable?: boolean
}

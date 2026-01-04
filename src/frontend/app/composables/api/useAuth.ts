import { useAuthStore } from '~/store/auth'
import { useApi } from './base'
import { useNotifications } from '~/composables/useNotifications'
import { API_ENDPOINTS } from '~/constants'
import type { LoginCredentials, RegisterData, User } from '~/types'

export function useAuth() {
  const authStore = useAuthStore()
  const api = useApi()
  const notifications = useNotifications()

  async function login(credentials: LoginCredentials): Promise<boolean> {
    try {
      const response = await api.post<{ access: string; refresh: string; user: User }>(
        API_ENDPOINTS.AUTH.LOGIN,
        credentials,
        { loadingMessage: 'Signing in...' }
      )

      authStore.accessToken = response.access
      authStore.refreshToken = response.refresh
      authStore.user = response.user
      authStore.isAuthenticated = true

      return true
    } catch {
      return false
    }
  }

  async function register(data: RegisterData): Promise<boolean> {
    try {
      const response = await api.post<{ access: string; refresh: string; user: User }>(
        API_ENDPOINTS.AUTH.REGISTER,
        data,
        { loadingMessage: 'Creating account...' }
      )

      authStore.accessToken = response.access
      authStore.refreshToken = response.refresh
      authStore.user = response.user
      authStore.isAuthenticated = true

      notifications.success('Account created successfully!')
      return true
    } catch {
      return false
    }
  }

  async function logout(): Promise<void> {
    try {
      await api.post(API_ENDPOINTS.AUTH.LOGOUT, null, { requireAuth: false })
    } catch {
      notifications.error('Logout failed. Please try again.')
    } finally {
      authStore.clearAuth()
    }
  }

  async function refreshAccessToken(): Promise<boolean> {
    try {
      const response = await api.post<{ access: string }>(
        API_ENDPOINTS.AUTH.REFRESH,
        { refresh: authStore.refreshToken },
        { requireAuth: false }
      )

      authStore.accessToken = response.access
      return true
    } catch {
      authStore.clearAuth()
      notifications.error('Session expired. Please log in again.')
      return false
    }
  }

  async function getCurrentUser(): Promise<User | null> {
    try {
      const user = await api.get<User>(API_ENDPOINTS.AUTH.ME)
      authStore.user = user
      return user
    } catch {
      return null
    }
  }

  async function updatePassword(currentPassword: string, newPassword: string): Promise<boolean> {
    try {
      await api.post(API_ENDPOINTS.AUTH.PASSWORD_CHANGE, {
        current_password: currentPassword,
        new_password: newPassword,
      })

      notifications.success('Password updated successfully!')
      return true
    } catch {
      return false
    }
  }

  return {
    login,
    register,
    logout,
    refreshAccessToken,
    getCurrentUser,
    updatePassword,
  }
}

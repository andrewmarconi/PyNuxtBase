// ============================================================================
// Authentication Store for PyNuxtBase
// Pinia store for managing authentication state
// ============================================================================

import { defineStore } from 'pinia'
import type { User, AuthState, LoginCredentials, RegisterData } from '~/types'

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    user: null,
    accessToken: null,
    refreshToken: null,
    isAuthenticated: false,
    isLoading: false,
  }),

  getters: {
    currentUser: (state): User | null => state.user,
    
    isLoggedIn: (state): boolean => state.isAuthenticated,
    
    userRole: (state): string | null => state.user?.role ?? null,
    
    isAdmin: (state): boolean => state.user?.role === 'admin',
    
    isStaff: (state): boolean => state.user?.role === 'staff' || state.user?.role === 'admin',
  },

  actions: {
    async login(credentials: LoginCredentials): Promise<boolean> {
      this.isLoading = true
      try {
        const response = await $fetch<{
          access_token: string
          refresh_token: string
          user: User
        }>('/api/v1/auth/login', {
          method: 'POST',
          body: credentials,
        })

        this.accessToken = response.access_token
        this.refreshToken = response.refresh_token
        this.user = response.user
        this.isAuthenticated = true

        if (process.client) {
          document.cookie = `refresh_token=${response.refresh_token}; path=/; HttpOnly; SameSite=Lax; max-age=604800`
        }

        return true
      } catch (error) {
        console.error('Login failed:', error)
        return false
      } finally {
        this.isLoading = false
      }
    },

    async register(data: RegisterData): Promise<boolean> {
      this.isLoading = true
      try {
        await $fetch('/api/v1/auth/register', {
          method: 'POST',
          body: data,
        })
        return true
      } catch (error) {
        console.error('Registration failed:', error)
        return false
      } finally {
        this.isLoading = false
      }
    },

    async logout(): Promise<void> {
      try {
        if (this.accessToken) {
          await $fetch('/api/v1/auth/logout', {
            method: 'POST',
            headers: {
              Authorization: `Bearer ${this.accessToken}`,
            },
          })
        }
      } catch (error) {
        console.error('Logout error:', error)
      } finally {
        this.clearAuth()
      }
    },

    async refreshAccessToken(): Promise<boolean> {
      if (!this.refreshToken) return false

      try {
        const response = await $fetch<{ access_token: string }>('/api/v1/auth/refresh', {
          method: 'POST',
          body: { refresh_token: this.refreshToken },
        })

        this.accessToken = response.access_token
        return true
      } catch (error) {
        console.error('Token refresh failed:', error)
        this.clearAuth()
        return false
      }
    },

    async fetchCurrentUser(): Promise<boolean> {
      if (!this.accessToken) return false

      try {
        const user = await $fetch<User>('/api/v1/auth/me', {
          headers: {
            Authorization: `Bearer ${this.accessToken}`,
          },
        })
        this.user = user
        return true
      } catch (error) {
        console.error('Failed to fetch user:', error)
        return false
      }
    },

    clearAuth(): void {
      this.user = null
      this.accessToken = null
      this.refreshToken = null
      this.isAuthenticated = false

      if (process.client) {
        document.cookie = 'refresh_token=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT'
      }
    },

    initializeAuth(): void {
      if (process.client) {
        const cookieToken = document.cookie
          .split('; ')
          .find(row => row.startsWith('refresh_token='))
          ?.split('=')[1]

        if (cookieToken) {
          this.refreshToken = cookieToken
          this.refreshAccessToken().then(() => {
            this.fetchCurrentUser()
          })
        }
      }
    },
  },
})

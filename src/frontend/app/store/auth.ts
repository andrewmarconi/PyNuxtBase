// ============================================================================
// Authentication Store for PyNuxtBase
// Pinia store for managing authentication state with session persistence
// ============================================================================

import { defineStore } from 'pinia'
import type { User, AuthState, LoginCredentials, RegisterData } from '~/types'

const AUTH_CHANNEL = 'pynuxtbase-auth'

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
          localStorage.setItem('auth_token', response.access_token)
          this.broadcastAuthChange('login')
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
        if (process.client) {
          this.broadcastAuthChange('logout')
        }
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
        if (process.client) {
          localStorage.setItem('auth_token', response.access_token)
        }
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
        localStorage.removeItem('auth_token')
      }
    },

    async initializeAuth(): Promise<void> {
      if (!process.client) return

      const cookieToken = document.cookie
        .split('; ')
        .find(row => row.startsWith('refresh_token='))
        ?.split('=')[1]

      if (cookieToken) {
        this.refreshToken = cookieToken
        this.isLoading = true
        try {
          const success = await this.refreshAccessToken()
          if (success) {
            await this.fetchCurrentUser()
          } else {
            this.clearAuth()
          }
        } catch {
          this.clearAuth()
        } finally {
          this.isLoading = false
        }
      }

      this.setupCrossTabSync()
    },

    setupCrossTabSync(): void {
      if (!process.client) return

      window.addEventListener('storage', (event) => {
        if (event.key === 'auth_token' && event.newValue === null) {
          this.clearAuth()
        }
      })

      const channel = new BroadcastChannel(AUTH_CHANNEL)
      channel.addEventListener('message', (event) => {
        if (event.data.type === 'logout') {
          this.clearAuth()
        } else if (event.data.type === 'login') {
          if (!this.isAuthenticated) {
            this.initializeAuth()
          }
        }
      })
    },

    broadcastAuthChange(type: 'login' | 'logout'): void {
      if (!process.client) return

      const channel = new BroadcastChannel(AUTH_CHANNEL)
      channel.postMessage({ type })

      if (type === 'logout') {
        localStorage.removeItem('auth_token')
      }
    },

    async handle401AndRetry<T>(request: () => Promise<T>): Promise<T> {
      if (!this.isAuthenticated) {
        throw new Error('Not authenticated')
      }

      try {
        return await request()
      } catch (error: unknown) {
        const err = error as { status?: number }
        if (err.status === 401 && this.refreshToken) {
          const refreshed = await this.refreshAccessToken()
          if (refreshed) {
            return await request()
          }
        }
        throw error
      }
    },
  },
})

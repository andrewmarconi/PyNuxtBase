// ============================================================================
// Account Settings Composable for PyNuxtBase
// Provides account settings functionality for the frontend
// ============================================================================

import { ref, readonly } from 'vue'
import { API_ENDPOINTS } from '~/constants'
import { useAuthStore } from '~/store/auth'

export interface UserProfile {
  id: string
  email: string
  username: string
  name: string
  email_verified: boolean
  role: string
  created_at: string
  updated_at: string
}

export function useAccountSettings() {
  const isLoading = ref(false)
  const error = ref<string | null>(null)
  const profile = ref<UserProfile | null>(null)
  const authStore = useAuthStore()

  async function fetchProfile(): Promise<UserProfile | null> {
    if (!authStore.isAuthenticated || !authStore.accessToken) {
      return null
    }

    isLoading.value = true
    error.value = null

    try {
      const response = await $fetch<UserProfile>(API_ENDPOINTS.AUTH.USERS_ME_PROFILE, {
        headers: {
          Authorization: `Bearer ${authStore.accessToken}`,
        },
      })
      profile.value = response
      return response
    } catch (e: unknown) {
      const err = e as { data?: { detail?: string }; detail?: string }
      error.value = err.data?.detail || err.detail || 'Failed to fetch profile'
      return null
    } finally {
      isLoading.value = false
    }
  }

  async function updateProfile(data: { name?: string; username?: string }): Promise<boolean> {
    if (!authStore.isAuthenticated || !authStore.accessToken) {
      error.value = 'You must be logged in to update your profile'
      return false
    }

    isLoading.value = true
    error.value = null

    try {
      const response = await $fetch<UserProfile>(API_ENDPOINTS.AUTH.USERS_ME_PROFILE, {
        method: 'PATCH',
        headers: {
          Authorization: `Bearer ${authStore.accessToken}`,
        },
        body: data,
      })
      profile.value = response
      if (authStore.user) {
        authStore.user.name = response.name
        authStore.user.username = response.username
      }
      return true
    } catch (e: unknown) {
      const err = e as { data?: { detail?: string }; detail?: string }
      error.value = err.data?.detail || err.detail || 'Failed to update profile'
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function changePassword(currentPassword: string, newPassword: string): Promise<boolean> {
    if (!authStore.isAuthenticated || !authStore.accessToken) {
      error.value = 'You must be logged in to change your password'
      return false
    }

    isLoading.value = true
    error.value = null

    try {
      await $fetch(API_ENDPOINTS.AUTH.USERS_ME_PASSWORD, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${authStore.accessToken}`,
        },
        body: {
          current_password: currentPassword,
          new_password: newPassword,
        },
      })
      return true
    } catch (e: unknown) {
      const err = e as { data?: { detail?: string }; detail?: string }
      error.value = err.data?.detail || err.detail || 'Failed to change password'
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function requestEmailChange(newEmail: string): Promise<boolean> {
    if (!authStore.isAuthenticated || !authStore.accessToken) {
      error.value = 'You must be logged in to change your email'
      return false
    }

    isLoading.value = true
    error.value = null

    try {
      await $fetch(API_ENDPOINTS.AUTH.USERS_ME_EMAIL, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${authStore.accessToken}`,
        },
        body: { new_email: newEmail },
      })
      return true
    } catch (e: unknown) {
      const err = e as { data?: { detail?: string }; detail?: string }
      error.value = err.data?.detail || err.detail || 'Failed to request email change'
      return false
    } finally {
      isLoading.value = false
    }
  }

  function clearState(): void {
    error.value = null
  }

  return {
    isLoading: readonly(isLoading),
    error: readonly(error),
    profile: readonly(profile),
    fetchProfile,
    updateProfile,
    changePassword,
    requestEmailChange,
    clearState,
  }
}

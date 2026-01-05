// ============================================================================
// Email Verification Composable for PyNuxtBase
// Provides email verification functionality for the frontend
// ============================================================================

import { ref, readonly } from 'vue'
import { API_ENDPOINTS } from '~/constants'
import { useAuthStore } from '~/store/auth'

export interface EmailVerificationStatus {
  email: string
  is_verified: boolean
  verified_at: string | null
  pending_verification: boolean
  verification_sent_at: string | null
}

export function useEmailVerification() {
  const isLoading = ref(false)
  const error = ref<string | null>(null)
  const status = ref<EmailVerificationStatus | null>(null)
  const authStore = useAuthStore()

  async function verifyEmail(tokenId: string, plaintextToken: string): Promise<boolean> {
    isLoading.value = true
    error.value = null

    try {
      await $fetch(API_ENDPOINTS.AUTH.EMAIL_VERIFY, {
        method: 'POST',
        body: { token: tokenId, plaintext_token: plaintextToken },
      })
      await fetchStatus()
      return true
    } catch (e: unknown) {
      const err = e as { data?: { detail?: string }; detail?: string }
      error.value = err.data?.detail || err.detail || 'Verification failed'
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function resendVerification(): Promise<boolean> {
    if (!authStore.isAuthenticated) {
      error.value = 'You must be logged in to resend verification email'
      return false
    }

    isLoading.value = true
    error.value = null

    try {
      await $fetch(API_ENDPOINTS.AUTH.EMAIL_VERIFICATION_RESEND, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${authStore.accessToken}`,
        },
      })
      await fetchStatus()
      return true
    } catch (e: unknown) {
      const err = e as { data?: { detail?: string }; detail?: string }
      error.value = err.data?.detail || err.detail || 'Failed to resend verification email'
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function fetchStatus(): Promise<EmailVerificationStatus | null> {
    if (!authStore.isAuthenticated) {
      status.value = null
      return null
    }

    try {
      const response = await $fetch<EmailVerificationStatus>(
        API_ENDPOINTS.AUTH.EMAIL_STATUS,
        {
          headers: {
            Authorization: `Bearer ${authStore.accessToken}`,
          },
        }
      )
      status.value = response
      return response
    } catch {
      status.value = null
      return null
    }
  }

  function clearState(): void {
    error.value = null
    status.value = null
  }

  return {
    isLoading: readonly(isLoading),
    error: readonly(error),
    status: readonly(status),
    verifyEmail,
    resendVerification,
    fetchStatus,
    clearState,
  }
}

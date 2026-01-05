// ============================================================================
// Password Reset Composable for PyNuxtBase
// Provides password reset functionality for the frontend
// ============================================================================

import { ref } from 'vue'
import { API_ENDPOINTS } from '~/constants'

export function usePasswordReset() {
  const isLoading = ref(false)
  const error = ref<string | null>(null)
  const success = ref<string | null>(null)

  async function requestPasswordReset(email: string): Promise<boolean> {
    isLoading.value = true
    error.value = null
    success.value = null

    try {
      await $fetch(API_ENDPOINTS.AUTH.PASSWORD_RESET_REQUEST, {
        method: 'POST',
        body: { email },
      })
      success.value = 'If an account exists with that email, a password reset link has been sent.'
      return true
    } catch (e: unknown) {
      const err = e as { data?: { detail?: string }; detail?: string }
      error.value = err.data?.detail || err.detail || 'An unexpected error occurred'
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function confirmPasswordReset(tokenId: string, plaintextToken: string, newPassword: string): Promise<boolean> {
    isLoading.value = true
    error.value = null
    success.value = null

    try {
      await $fetch(API_ENDPOINTS.AUTH.PASSWORD_RESET_CONFIRM, {
        method: 'POST',
        body: { token: tokenId, plaintext_token: plaintextToken, new_password: newPassword },
      })
      success.value = 'Your password has been reset successfully. You can now log in.'
      return true
    } catch (e: unknown) {
      const err = e as { data?: { detail?: string }; detail?: string }
      error.value = err.data?.detail || err.detail || 'An unexpected error occurred'
      return false
    } finally {
      isLoading.value = false
    }
  }

  function clearState(): void {
    error.value = null
    success.value = null
  }

  return {
    isLoading: readonly(isLoading),
    error: readonly(error),
    success: readonly(success),
    requestPasswordReset,
    confirmPasswordReset,
    clearState,
  }
}

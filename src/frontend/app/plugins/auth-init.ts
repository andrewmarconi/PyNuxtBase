// ============================================================================
// Authentication Initialization Plugin for PyNuxtBase
// Initializes authentication state on app startup
// ============================================================================

import { useAuthStore } from '~/store/auth'

export default defineNuxtPlugin(async () => {
  const authStore = useAuthStore()

  if (process.client) {
    await authStore.initializeAuth()
  }
})

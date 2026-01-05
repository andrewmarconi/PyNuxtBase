<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { useEmailVerification } from '~/composables/api/useEmailVerification'
import { useAuthStore } from '~/store/auth'
import { useNotifications } from '~/composables/useNotifications'

const authStore = useAuthStore()
const { isLoading, resendVerification, fetchStatus, status, error } = useEmailVerification()
const notifications = useNotifications()

const showBanner = ref(true)
const isResending = ref(false)
const resendSuccess = ref(false)

onMounted(async () => {
  if (authStore.isAuthenticated) {
    await fetchStatus()
  }
})

watch(() => authStore.isAuthenticated, async (isAuth) => {
  if (isAuth) {
    await fetchStatus()
  }
})

watch(() => status.value?.is_verified, (isVerified) => {
  if (isVerified) {
    showBanner.value = false
  }
})

async function handleResend(): Promise<void> {
  isResending.value = true
  resendSuccess.value = false
  const result = await resendVerification()
  isResending.value = false
  
  if (result) {
    resendSuccess.value = true
    notifications.success('Verification email sent!')
  } else {
    notifications.error(error.value || 'Failed to send verification email')
  }
}

function dismissBanner(): void {
  showBanner.value = false
}
</script>

<template>
  <Transition
    enter-active-class="transition ease-out duration-300"
    enter-from-class="transform -translate-y-2 opacity-0"
    enter-to-class="transform translate-y-0 opacity-1"
    leave-active-class="transition ease-in duration-200"
    leave-from-class="transform translate-y-0 opacity-1"
    leave-to-class="transform -translate-y-2 opacity-0"
  >
    <div
      v-if="showBanner && authStore.isAuthenticated && status && !status.is_verified"
      class="bg-amber-50 border-l-4 border-amber-400 p-4 mb-4 mx-4 mt-4 rounded-r-lg shadow-sm"
      role="alert"
    >
      <div class="flex items-start">
        <div class="flex-shrink-0">
          <svg class="h-5 w-5 text-amber-400" viewBox="0 0 20 20" fill="currentColor">
            <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
          </svg>
        </div>
        <div class="ml-3 flex-1">
          <p class="text-sm text-amber-800 font-medium">
            Please verify your email address
          </p>
          <p class="text-sm text-amber-700 mt-1">
            We've sent a verification link to your email. Click the link to verify your account.
          </p>
          <div class="mt-3 flex items-center gap-3">
            <div v-if="resendSuccess" class="text-sm text-green-600">
              Email sent! Check your inbox.
            </div>
            <button
              v-else
              type="button"
              class="inline-flex items-center px-3 py-1.5 border border-transparent text-xs font-medium rounded-md text-amber-800 bg-amber-100 hover:bg-amber-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-amber-500 disabled:opacity-50"
              :disabled="isResending"
              @click="handleResend"
            >
              <span v-if="isResending" class="flex items-center">
                <svg class="animate-spin -ml-1 mr-2 h-3 w-3 text-amber-800" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Sending...
              </span>
              <span v-else>Resend email</span>
            </button>
            <button
              type="button"
              class="text-amber-600 hover:text-amber-800 text-sm font-medium"
              @click="dismissBanner"
            >
              Dismiss
            </button>
          </div>
        </div>
        <div class="ml-4 flex-shrink-0">
          <button
            type="button"
            class="bg-amber-50 rounded-md inline-flex text-amber-400 hover:text-amber-500 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-amber-500"
            @click="dismissBanner"
          >
            <span class="sr-only">Dismiss</span>
            <svg class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
              <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
            </svg>
          </button>
        </div>
      </div>
    </div>
  </Transition>
</template>

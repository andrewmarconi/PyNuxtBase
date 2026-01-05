<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { usePasswordReset } from '~/composables/api/usePasswordReset'
import { useNotifications } from '~/composables/useNotifications'

definePageMeta({
  middleware: ['guest']
})

const router = useRouter()
const { isLoading, error, success, requestPasswordReset, clearState } = usePasswordReset()
const notifications = useNotifications()

const email = ref('')
const emailError = ref('')

function validateEmail(): boolean {
  emailError.value = ''
  if (!email.value) {
    emailError.value = 'Email is required'
    return false
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) {
    emailError.value = 'Please enter a valid email address'
    return false
  }
  return true
}

async function handleSubmit(): Promise<void> {
  if (!validateEmail()) {
    return
  }

  const result = await requestPasswordReset(email.value)

  if (result) {
    notifications.success('Password reset email sent')
  } else {
    notifications.error(error.value || 'Failed to send password reset email')
  }
}

function goToLogin(): void {
  clearState()
  router.push('/login')
}
</script>

<template>
  <div class="min-h-[calc(100vh-4rem)] flex items-center justify-center bg-gray-50 px-4">
    <div class="w-full max-w-md">
      <div class="bg-white rounded-xl shadow-sm border border-gray-100 p-8" role="main">
        <div class="text-center mb-8">
          <h1 class="text-2xl font-bold text-gray-900 mb-2">
            Forgot Password
          </h1>
          <p class="text-gray-600">
            Enter your email address and we'll send you a link to reset your password.
          </p>
        </div>

        <div v-if="success" class="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg">
          <p class="text-green-800 text-sm">{{ success }}</p>
        </div>

        <form @submit.prevent="handleSubmit" class="space-y-6" aria-label="Password reset form">
          <UiInput
            v-model="email"
            label="Email Address"
            type="email"
            placeholder="you@example.com"
            autocomplete="email"
            required
            :error="emailError"
          />

          <UiButton
            type="submit"
            :loading="isLoading"
            block
          >
            Send Reset Link
          </UiButton>
        </form>

        <div class="mt-6 text-center">
          <p class="text-sm text-gray-600">
            Remember your password?
            <button
              type="button"
              class="text-primary-600 hover:text-primary-700 font-medium"
              @click="goToLogin"
            >
              Sign in
            </button>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

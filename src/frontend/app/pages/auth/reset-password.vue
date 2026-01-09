<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { usePasswordReset } from '~/composables/api/usePasswordReset'
import { useNotifications } from '~/composables/useNotifications'

definePageMeta({
  middleware: ['guest']
})

const router = useRouter()
const route = useRoute()
const { isLoading, error, success, confirmPasswordReset, clearState } = usePasswordReset()
const notifications = useNotifications()

const tokenId = ref('')
const plaintextToken = ref('')
const newPassword = ref('')
const confirmPassword = ref('')
const newPasswordError = ref('')
const confirmPasswordError = ref('')

onMounted(() => {
  const tokenParam = route.query.token as string | undefined
  const tParam = route.query.t as string | undefined
  if (tokenParam && tParam) {
    tokenId.value = tokenParam
    plaintextToken.value = tParam
  } else {
    notifications.error('Invalid reset link. Please request a new password reset.')
    router.push('/forgot-password')
  }
})

function validatePassword(): boolean {
  newPasswordError.value = ''
  confirmPasswordError.value = ''
  let isValid = true

  if (!newPassword.value) {
    newPasswordError.value = 'New password is required'
    isValid = false
  } else if (newPassword.value.length < 8) {
    newPasswordError.value = 'Password must be at least 8 characters'
    isValid = false
  }

  if (newPassword.value !== confirmPassword.value) {
    confirmPasswordError.value = 'Passwords do not match'
    isValid = false
  }

  return isValid
}

async function handleSubmit(): Promise<void> {
  if (!validatePassword()) {
    return
  }

  const result = await confirmPasswordReset(tokenId.value, plaintextToken.value, newPassword.value)

  if (result) {
    notifications.success('Your password has been reset successfully')
    setTimeout(() => {
      router.push('/login')
    }, 2000)
  } else {
    notifications.error(error.value || 'Failed to reset password')
  }
}

function goToForgotPassword(): void {
  clearState()
  router.push('/forgot-password')
}
</script>

<template>
  <div class="min-h-[calc(100vh-4rem)] flex items-center justify-center bg-gray-50 px-4">
    <div class="w-full max-w-md">
      <div class="bg-white rounded-xl shadow-sm border border-gray-100 p-8" role="main">
        <div class="text-center mb-8">
          <h1 class="text-2xl font-bold text-gray-900 mb-2">
            Reset Password
          </h1>
          <p class="text-gray-600">
            Enter your new password below.
          </p>
        </div>

        <div v-if="success" class="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg">
          <p class="text-green-800 text-sm">{{ success }}</p>
          <p class="text-green-600 text-sm mt-2">Redirecting to login...</p>
        </div>

        <form v-else @submit.prevent="handleSubmit" class="space-y-6" aria-label="Password reset confirmation form">
          <div>
            <UiInput
              v-model="newPassword"
              label="New Password"
              type="password"
              placeholder="Enter new password"
              autocomplete="new-password"
              required
              :error="newPasswordError"
            />
            <div class="mt-2">
              <PasswordStrengthIndicator :password="newPassword" />
            </div>
          </div>

          <UiInput
            v-model="confirmPassword"
            label="Confirm New Password"
            type="password"
            placeholder="Confirm new password"
            autocomplete="new-password"
            required
            :error="confirmPasswordError"
          />

          <UiButton
            type="submit"
            :loading="isLoading"
            block
          >
            Reset Password
          </UiButton>
        </form>

        <div v-if="!success" class="mt-6 text-center">
          <p class="text-sm text-gray-600">
            Need a new reset link?
            <button
              type="button"
              class="text-primary-600 hover:text-primary-700 font-medium"
              @click="goToForgotPassword"
            >
              Request new link
            </button>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

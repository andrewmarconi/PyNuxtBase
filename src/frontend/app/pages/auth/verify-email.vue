<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useEmailVerification } from '~/composables/api/useEmailVerification'
import { useNotifications } from '~/composables/useNotifications'

definePageMeta({
  middleware: ['guest']
})

const route = useRoute()
const router = useRouter()
const { isLoading, error, verifyEmail, fetchStatus, clearState } = useEmailVerification()
const notifications = useNotifications()

const manualToken = ref('')
const isVerified = ref(false)
const verificationError = ref<string | null>(null)
const hasToken = ref(false)
const tokenId = ref('')
const plaintextToken = ref('')

const canSubmit = computed(() => {
  return manualToken.value.length >= 32
})

onMounted(() => {
  const tokenParam = route.query.token as string | undefined
  const tParam = route.query.t as string | undefined
  if (tokenParam && tParam) {
    tokenId.value = tokenParam
    plaintextToken.value = tParam
    hasToken.value = true
    performVerification(tokenParam, tParam)
  }
})

async function performVerification(tkId: string, tk: string): Promise<void> {
  clearState()
  verificationError.value = null

  if (!tkId || !tk || tk.length < 32) {
    verificationError.value = 'Invalid verification link. Please check your email and try again.'
    return
  }

  const result = await verifyEmail(tkId, tk)
  if (result) {
    isVerified.value = true
    notifications.success('Email verified successfully!')
  } else {
    parseError()
  }
}

function parseError(): void {
  const err = error.value?.toLowerCase() || ''

  if (err.includes('expired') || err.includes('expire')) {
    verificationError.value = 'This verification link has expired. Please request a new one.'
  } else if (err.includes('already') || err.includes('verified')) {
    verificationError.value = 'This email has already been verified.'
    isVerified.value = true
  } else if (err.includes('invalid') || err.includes('token')) {
    verificationError.value = 'The verification link is invalid. Please request a new one.'
  } else {
    verificationError.value = error.value || 'Verification failed. Please try again.'
  }
}

async function handleManualSubmit(): Promise<void> {
  if (!canSubmit.value) return
  const parts = manualToken.value.split('?t=')
  if (parts.length === 2) {
    await performVerification(parts[0], parts[1])
  } else {
    verificationError.value = 'Invalid token format. Please use the link from your email.'
  }
}

function goToLogin(): void {
  router.push('/login')
}

function goToResend(): void {
  router.push('/verification-sent')
}
</script>

<template>
  <div class="min-h-[calc(100vh-4rem)] flex items-center justify-center bg-gray-50 px-4">
    <div class="w-full max-w-md">
      <div class="bg-white rounded-xl shadow-sm border border-gray-100 p-8" role="main">
        <div class="text-center mb-8">
          <div v-if="isLoading" class="flex justify-center mb-4">
            <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
          </div>

          <div v-else-if="isVerified" class="flex justify-center mb-4">
            <div class="h-16 w-16 bg-green-100 rounded-full flex items-center justify-center">
              <svg class="h-10 w-10 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
              </svg>
            </div>
          </div>

          <div v-else-if="verificationError" class="flex justify-center mb-4">
            <div class="h-16 w-16 bg-red-100 rounded-full flex items-center justify-center">
              <svg class="h-10 w-10 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </div>
          </div>

          <h1 v-if="isLoading" class="text-2xl font-bold text-gray-900 mb-2">
            Verifying Email...
          </h1>
          <h1 v-else-if="isVerified" class="text-2xl font-bold text-gray-900 mb-2">
            Email Verified!
          </h1>
          <h1 v-else class="text-2xl font-bold text-gray-900 mb-2">
            Verification Failed
          </h1>

          <p v-if="isLoading" class="text-gray-600">
            Please wait while we verify your email address.
          </p>
          <p v-else-if="isVerified" class="text-gray-600">
            Your email address has been successfully verified. You can now log in to your account.
          </p>
          <p v-else class="text-gray-600">
            {{ verificationError || 'The verification link is invalid or has expired.' }}
          </p>
        </div>

        <div v-if="isVerified" class="space-y-4">
          <UiButton block @click="goToLogin">
            Go to Login
          </UiButton>
        </div>

        <div v-else-if="verificationError" class="space-y-4">
          <UiButton block variant="primary" @click="goToResend">
            Request New Verification Email
          </UiButton>
        </div>

        <div v-else-if="!hasToken" class="space-y-4">
          <UiInput
            v-model="manualToken"
            label="Verification Token"
            type="text"
            placeholder="Paste your verification token here"
            :error="manualToken.length > 0 && manualToken.length < 32 ? 'Token must be at least 32 characters' : ''"
          />
          <UiButton
            block
            :disabled="!canSubmit || isLoading"
            :loading="isLoading"
            @click="handleManualSubmit"
          >
            Verify Email
          </UiButton>
        </div>
      </div>
    </div>
  </div>
</template>

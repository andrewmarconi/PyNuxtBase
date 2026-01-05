<script setup lang="ts">
import { useRouter } from 'vue-router'

definePageMeta({
  middleware: ['auth']
})

const router = useRouter()

function goToDashboard(): void {
  router.push('/dashboard')
}

function resendEmail(): void {
  router.push('/settings')
}
</script>

<template>
  <div class="min-h-[calc(100vh-4rem)] flex items-center justify-center bg-gray-50 px-4">
    <div class="w-full max-w-md">
      <div class="bg-white rounded-xl shadow-sm border border-gray-100 p-8" role="main">
        <div class="text-center mb-8">
          <div class="flex justify-center mb-4">
            <div class="h-16 w-16 bg-blue-100 rounded-full flex items-center justify-center">
              <svg class="h-10 w-10 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
              </svg>
            </div>
          </div>

          <h1 class="text-2xl font-bold text-gray-900 mb-2">
            Verification Email Sent
          </h1>
          <p class="text-gray-600">
            We've sent a verification email to your email address. Please check your inbox and click the verification link.
          </p>
        </div>

        <div class="space-y-4">
          <UiButton block @click="goToDashboard">
            Go to Dashboard
          </UiButton>

          <div class="text-center">
            <button
              type="button"
              class="text-primary-600 hover:text-primary-700 font-medium text-sm"
              @click="resendEmail"
            >
              Didn't receive the email? Resend
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

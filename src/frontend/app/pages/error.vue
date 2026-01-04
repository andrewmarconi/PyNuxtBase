<script setup lang="ts">
import { useRouter } from 'vue-router'

const props = defineProps<{
  error: {
    url: string
    statusCode: number
    statusMessage: string
    message: string
    data: unknown
  }
}>()

const router = useRouter()

const errorType = computed(() => {
  if (props.error.statusCode === 404) {
    return {
      title: 'Page Not Found',
      message: 'The page you are looking for does not exist.',
      icon: '🔍',
      showHome: true,
      showBack: true,
    }
  }
  if (props.error.statusCode === 401) {
    return {
      title: 'Unauthorized',
      message: 'Please log in to access this page.',
      icon: '🔒',
      showHome: false,
      showBack: true,
      redirectTo: '/login',
    }
  }
  if (props.error.statusCode === 403) {
    return {
      title: 'Access Denied',
      message: 'You do not have permission to view this page.',
      icon: '🚫',
      showHome: true,
      showBack: true,
    }
  }
  if (props.error.statusCode >= 500) {
    return {
      title: 'Server Error',
      message: 'Something went wrong on our end. Please try again later.',
      icon: '⚠️',
      showHome: true,
      showBack: true,
    }
  }
  return {
    title: 'Error',
    message: props.error.message || 'An unexpected error occurred.',
    icon: '❌',
    showHome: true,
    showBack: true,
  }
})

function goHome(): void {
  clearError({ redirect: '/' })
}

function goBack(): void {
  if (errorType.value.redirectTo) {
    clearError({ redirect: errorType.value.redirectTo })
  } else {
    router.back()
  }
}

function tryAgain(): void {
  clearError({ redirect: props.error.url })
}
</script>

<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-50 px-4" role="main">
    <div class="text-center max-w-md">
      <div class="text-6xl mb-4">{{ errorType.icon }}</div>
      <h1 class="text-3xl font-bold text-gray-900 mb-2">
        {{ errorType.title }}
      </h1>
      <p class="text-lg text-gray-600 mb-8">
        {{ errorType.message }}
      </p>
      <div class="flex flex-wrap items-center justify-center gap-3" role="group" aria-label="Error navigation">
        <UiButton
          v-if="errorType.showHome"
          variant="primary"
          @click="goHome"
        >
          Go Home
        </UiButton>
        <UiButton
          v-if="errorType.showBack"
          variant="secondary"
          @click="goBack"
        >
          {{ errorType.redirectTo ? 'Log In' : 'Go Back' }}
        </UiButton>
        <UiButton
          variant="outline"
          @click="tryAgain"
        >
          Try Again
        </UiButton>
      </div>
      <p v-if="error.statusCode" class="mt-6 text-sm text-gray-400" aria-live="polite">
        Error code: {{ error.statusCode }}
      </p>
    </div>
  </div>
</template>

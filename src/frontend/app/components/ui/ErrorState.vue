<script setup lang="ts">
const props = defineProps<{
  title?: string
  message?: string
  code?: string
  showRetry?: boolean
  retryLabel?: string
}>()

const emit = defineEmits<{
  retry: []
}>()

const defaultTitle = computed(() => {
  if (props.code === '404') return 'Page Not Found'
  if (props.code === '403') return 'Access Denied'
  if (props.code === '500') return 'Server Error'
  return 'Something went wrong'
})

const defaultMessage = computed(() => {
  if (props.code === '404') return 'The page you are looking for does not exist.'
  if (props.code === '403') return 'You do not have permission to view this resource.'
  if (props.code === '500') return 'An unexpected error occurred on our servers.'
  return props.message || 'An unexpected error occurred. Please try again later.'
})
</script>

<template>
  <div class="flex flex-col items-center justify-center py-12 px-4 text-center">
    <div class="mb-4">
      <svg
        class="w-16 h-16 mx-auto text-gray-400"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
        />
      </svg>
    </div>
    
    <h2 class="text-xl font-semibold text-gray-900 mb-2">
      {{ title || defaultTitle }}
    </h2>
    
    <p class="text-gray-600 mb-4 max-w-md">
      {{ defaultMessage }}
    </p>
    
    <div v-if="code" class="text-sm text-gray-400 mb-6">
      Error code: {{ code }}
    </div>
    
    <div v-if="showRetry" class="flex gap-3">
      <button
        @click="emit('retry')"
        class="btn btn-primary"
      >
        {{ retryLabel || 'Try Again' }}
      </button>
      <NuxtLink to="/" class="btn btn-secondary">
        Go Home
      </NuxtLink>
    </div>
    
    <slot />
  </div>
</template>

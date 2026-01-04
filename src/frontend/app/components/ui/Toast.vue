<script setup lang="ts">
import { computed } from 'vue'
import type { Toast } from '~/types'

const props = defineProps<{
  toast: Toast
}>()

const emit = defineEmits<{
  dismiss: [id: string]
}>()

interface ToastStyle {
  bg: string
  border: string
  text: string
  icon: string
}

const styles: Record<string, ToastStyle> = {
  success: {
    bg: 'bg-green-50',
    border: 'border-green-200',
    text: 'text-green-800',
    icon: 'text-green-500',
  },
  error: {
    bg: 'bg-red-50',
    border: 'border-red-200',
    text: 'text-red-800',
    icon: 'text-red-500',
  },
  warning: {
    bg: 'bg-yellow-50',
    border: 'border-yellow-200',
    text: 'text-yellow-800',
    icon: 'text-yellow-500',
  },
  info: {
    bg: 'bg-blue-50',
    border: 'border-blue-200',
    text: 'text-blue-800',
    icon: 'text-blue-500',
  },
}
const typeStyles = computed(() => {
  const result = styles[props.toast.type]
  return result ?? styles.info
})

const iconPaths: Record<string, string> = {
  success: 'M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z',
  error: 'M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z',
  warning: 'M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z',
  info: 'M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z',
}
</script>

<template>
    <div
      :class="[
        'px-4 py-3 rounded-lg shadow-lg flex items-center gap-3 min-w-[300px] max-w-md',
        'border',
        typeStyles?.bg ?? 'bg-blue-50',
        typeStyles?.border ?? 'border-blue-200',
      ]"
      role="alert"
      :aria-live="toast.type === 'error' ? 'assertive' : 'polite'"
    >
      <svg
        :class="['w-5 h-5 flex-shrink-0', typeStyles?.icon ?? 'text-blue-500']"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          :d="iconPaths[toast.type]"
        />
      </svg>
      <span :class="['flex-1', typeStyles?.text ?? 'text-blue-800']">{{ toast.message }}</span>
      <button
        @click="emit('dismiss', toast.id)"
        :class="[
          'p-1 rounded hover:bg-black/10 transition-colors',
          typeStyles?.text ?? 'text-blue-800',
        ]"
        aria-label="Dismiss"
      >
      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
      </svg>
    </button>
  </div>
</template>

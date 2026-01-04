<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(defineProps<{
  size?: 'sm' | 'md' | 'lg'
  text?: string
  variant?: 'spinner' | 'dots' | 'bars' | 'skeleton'
  fullscreen?: boolean
}>(), {
  size: 'md',
  variant: 'spinner',
  fullscreen: false,
})

const sizeClasses = computed(() => {
  const sizes: Record<string, string> = {
    sm: 'w-4 h-4',
    md: 'w-8 h-8',
    lg: 'w-12 h-12',
  }
  const result = sizes[props.size]
  return result ?? sizes.md
})

const textSizeClasses = computed(() => {
  const sizes: Record<string, string> = {
    sm: 'text-xs',
    md: 'text-sm',
    lg: 'text-base',
  }
  const result = sizes[props.size]
  return result ?? sizes.md
})

const spinnerClass = computed<string>(() => {
  return `animate-spin ${sizeClasses.value}`
})

const containerClass = computed(() => {
  if (props.fullscreen) {
    return 'fixed inset-0 z-50 flex flex-col items-center justify-center bg-white/80 backdrop-blur-sm'
  }
  return 'flex flex-col items-center justify-center gap-3'
})
</script>

<template>
  <div :class="containerClass">
    <!-- Spinner Variant -->
    <svg
      v-if="variant === 'spinner'"
      :class="spinnerClass"
      fill="none"
      viewBox="0 0 24 24"
    >
      <circle
        class="opacity-25"
        cx="12"
        cy="12"
        r="10"
        stroke="currentColor"
        stroke-width="4"
      />
      <path
        class="opacity-75"
        fill="currentColor"
        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
      />
    </svg>

    <!-- Dots Variant -->
    <div v-else-if="variant === 'dots'" class="flex gap-1">
      <div
        v-for="i in 3"
        :key="i"
        :class="[
          'rounded-full bg-primary-500',
          size === 'sm' ? 'w-1.5 h-1.5' : size === 'lg' ? 'w-3 h-3' : 'w-2 h-2',
          i === 1 ? 'animate-bounce' : i === 2 ? 'animate-bounce' : 'animate-bounce',
          `animation-delay-${i * 100}`
        ]"
        :style="{ animationDelay: `${(i - 1) * 0.15}s` }"
      />
    </div>

    <!-- Bars Variant -->
    <div v-else-if="variant === 'bars'" class="flex items-end gap-1 h-6">
      <div
        v-for="i in 4"
        :key="i"
        :class="[
          'w-1 bg-primary-500 rounded-t',
          size === 'sm' ? 'h-3' : size === 'lg' ? 'h-6' : 'h-4',
          'animate-pulse',
        ]"
        :style="{ animationDelay: `${(i - 1) * 0.1}s`, height: `${30 + (i * 15)}%` }"
      />
    </div>

    <!-- Skeleton Variant -->
    <div v-else-if="variant === 'skeleton'" class="w-full space-y-3">
      <div class="flex items-center gap-3">
        <div class="rounded-full bg-gray-200 animate-pulse" :class="sizeClasses" />
        <div class="flex-1 space-y-2">
          <div class="h-4 bg-gray-200 rounded animate-pulse w-3/4" />
          <div class="h-3 bg-gray-200 rounded animate-pulse w-1/2" />
        </div>
      </div>
    </div>

    <!-- Loading Text -->
    <p
      v-if="text"
      :class="['text-gray-500 font-medium', textSizeClasses]"
    >
      {{ text }}
    </p>
  </div>
</template>

<style scoped>
.animation-delay-100 {
  animation-delay: 0.1s;
}
.animation-delay-200 {
  animation-delay: 0.2s;
}
.animation-delay-300 {
  animation-delay: 0.3s;
}
</style>

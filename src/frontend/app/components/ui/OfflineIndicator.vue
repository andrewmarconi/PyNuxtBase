<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'

const isOnline = ref(true)
const showIndicator = ref(false)
let onlineTimer: ReturnType<typeof setTimeout> | null = null

function handleOnline(): void {
  isOnline.value = true
  showIndicator.value = true
  if (onlineTimer) clearTimeout(onlineTimer)
  onlineTimer = setTimeout(() => {
    showIndicator.value = false
  }, 3000)
}

function handleOffline(): void {
  isOnline.value = false
  showIndicator.value = true
}

onMounted(() => {
  if (process.client) {
    isOnline.value = navigator.onLine
    window.addEventListener('online', handleOnline)
    window.addEventListener('offline', handleOffline)
  }
})

onUnmounted(() => {
  if (process.client) {
    window.removeEventListener('online', handleOnline)
    window.removeEventListener('offline', handleOffline)
  }
  if (onlineTimer) clearTimeout(onlineTimer)
})
</script>

<template>
  <Transition
    enter-active-class="transition-opacity duration-300"
    enter-from-class="opacity-0"
    enter-to-class="opacity-100"
    leave-active-class="transition-opacity duration-300"
    leave-from-class="opacity-100"
    leave-to-class="opacity-0"
  >
    <div
      v-if="showIndicator && !isOnline"
      class="fixed bottom-4 left-1/2 transform -translate-x-1/2 z-50"
    >
      <div class="bg-yellow-50 border border-yellow-200 rounded-lg px-4 py-3 shadow-lg flex items-center gap-3">
        <svg
          class="w-5 h-5 text-yellow-500 flex-shrink-0"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M18.364 5.636a9 9 0 010 12.728m0 0l-2.829-2.829m2.829 2.829L21 21M15.536 8.464a5 5 0 010 7.072m0 0l-2.829-2.829m-4.243 2.829a4.978 4.978 0 01-1.414-2.83m-1.414 5.658a9 9 0 01-2.167-9.238m7.824 2.167a1 1 0 111.414 1.414m-1.414-1.414L3 3m8.293 8.293l1.414 1.414"
          />
        </svg>
        <div>
          <p class="text-sm font-medium text-yellow-800">You're offline</p>
          <p class="text-xs text-yellow-600">Some features may be unavailable</p>
        </div>
      </div>
    </div>
  </Transition>
</template>

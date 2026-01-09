<script setup lang="ts">
import { useAuthStore } from '~/store/auth'
import { useNotifications } from '~/composables/useNotifications'

const authStore = useAuthStore()
const { toasts, remove } = useNotifications()

onMounted(() => {
  authStore.initializeAuth()
})
</script>

<template>
  <UApp>
    <div class="min-h-screen flex flex-col">
      <!-- Toast Notifications -->
      <div class="fixed top-4 right-4 z-50 flex flex-col gap-2">
        <TransitionGroup name="toast">
          <div
            v-for="toast in toasts"
            :key="toast.id"
            :class="[
              'px-4 py-3 rounded-lg shadow-lg flex items-center gap-2 min-w-[300px] max-w-md',
              'border',
              toast.type === 'success' && 'bg-green-50 border-green-200 text-green-800',
              toast.type === 'error' && 'bg-red-50 border-red-200 text-red-800',
              toast.type === 'warning' && 'bg-yellow-50 border-yellow-200 text-yellow-800',
              toast.type === 'info' && 'bg-blue-50 border-blue-200 text-blue-800',
            ]"
          >
            <span class="flex-1">{{ toast.message }}</span>
            <button
              @click="remove(toast.id)"
              class="p-1 hover:bg-black/10 rounded transition-colors"
              aria-label="Dismiss"
            >
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        </TransitionGroup>
      </div>

      <!-- Main Layout -->
      <NuxtLayout>
        <NuxtPage />
      </NuxtLayout>
    </div>
  </UApp>
</template>

<style scoped>
.toast-enter-active {
  animation: toast-in 0.3s ease-out;
}

.toast-leave-active {
  animation: toast-out 0.2s ease-in forwards;
}

@keyframes toast-in {
  from {
    opacity: 0;
    transform: translateX(100%);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

@keyframes toast-out {
  from {
    opacity: 1;
    transform: translateX(0);
  }
  to {
    opacity: 0;
    transform: translateX(100%);
  }
}
</style>

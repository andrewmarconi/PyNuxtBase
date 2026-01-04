// ============================================================================
// Toast Notification Composable for PyNuxtBase
// Provides notification system for success, error, warning, and info messages
// with queue management and max toasts limit
// ============================================================================

import { ref } from 'vue'
import type { Toast } from '~/types'
import { TOAST_DURATION } from '~/constants'

const MAX_TOASTS = 5

export function useNotifications() {
  const toasts = ref<Toast[]>([])
  const toastsQueue = ref<Toast[]>([])

  function show(message: string, type: Toast['type'] = 'info', duration?: number): string {
    const id = crypto.randomUUID()
    const toast: Toast = {
      id,
      type,
      message,
      duration: duration ?? TOAST_DURATION[type.toUpperCase() as keyof typeof TOAST_DURATION],
    }

    if (toasts.value.length >= MAX_TOASTS) {
      toastsQueue.value.push(toast)
      return id
    }

    addToast(toast)
    return id
  }

  function addToast(toast: Toast): void {
    toasts.value.push(toast)

    if (toast.duration && toast.duration > 0) {
      setTimeout(() => {
        remove(toast.id)
      }, toast.duration)
    }
  }

  function processQueue(): void {
    if (toastsQueue.value.length > 0 && toasts.value.length < MAX_TOASTS) {
      const nextToast = toastsQueue.value.shift()
      if (nextToast) {
        addToast(nextToast)
        processQueue()
      }
    }
  }

  function success(message: string, duration?: number): string {
    return show(message, 'success', duration)
  }

  function error(message: string, duration?: number): string {
    return show(message, 'error', duration)
  }

  function warning(message: string, duration?: number): string {
    return show(message, 'warning', duration)
  }

  function info(message: string, duration?: number): string {
    return show(message, 'info', duration)
  }

  function remove(id: string): void {
    const index = toasts.value.findIndex(t => t.id === id)
    if (index !== -1) {
      toasts.value.splice(index, 1)
      processQueue()
    }
  }

  function clear(): void {
    toasts.value = []
    toastsQueue.value = []
  }

  return {
    toasts,
    show,
    success,
    error,
    warning,
    info,
    remove,
    clear,
  }
}

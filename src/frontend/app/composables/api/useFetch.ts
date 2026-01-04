import { useAuthStore } from '~/store/auth'
import { useNotifications } from '~/composables/useNotifications'

interface UseFetchOptions {
  requireAuth?: boolean
  timeout?: number
}

export function useFetch<T>(url: string, options: UseFetchOptions = {}) {
  const config = useRuntimeConfig()
  const authStore = useAuthStore()
  const notifications = useNotifications()
  
  const baseURL = config.public.apiBase as string
  const requireAuth = options.requireAuth ?? true
  const timeout = options.timeout ?? 30000

  const data = ref<T | null>(null)
  const error = ref<Error | null>(null)
  const isLoading = ref(false)

  async function fetchData(): Promise<void> {
    isLoading.value = true
    error.value = null

    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    }

    if (requireAuth && authStore.accessToken) {
      headers['Authorization'] = `Bearer ${authStore.accessToken}`
    }

    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), timeout)

    try {
      const response = await $fetch<T>(`${baseURL}${url}`, {
        headers,
        signal: controller.signal,
      } as object)
      
      data.value = response
      clearTimeout(timeoutId)
    } catch (err) {
      clearTimeout(timeoutId)
      const fetchError = err as { data?: { detail?: string }; statusCode?: number }
      
      if (fetchError.statusCode === 401 && requireAuth) {
        const refreshed = await authStore.refreshAccessToken()
        if (refreshed) {
          return fetchData()
        }
        authStore.clearAuth()
        notifications.error('Session expired. Please log in again.')
      }
      
      error.value = new Error(fetchError.data?.detail || 'An error occurred')
      notifications.error(error.value.message)
    } finally {
      isLoading.value = false
    }
  }

  async function refresh(): Promise<void> {
    await fetchData()
  }

  onMounted(() => {
    fetchData()
  })

  return {
    data,
    error,
    isLoading,
    refresh,
  }
}

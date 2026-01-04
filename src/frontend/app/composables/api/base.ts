// ============================================================================
// Base API Client for PyNuxtBase
// Wrapper around Nuxt's useFetch with authentication, error handling, loading states, and form preservation
// ============================================================================

import { ref } from 'vue'
import { useAuthStore } from '~/store/auth'
import { useNotifications } from '~/composables/useNotifications'

interface FetchOptions extends RequestInit {
  timeout?: number
  requireAuth?: boolean
  loadingMessage?: string
  preserveForm?: string
}

const formStatePreservation: Record<string, unknown> = {}

export function useApi() {
  const config = useRuntimeConfig()
  const baseURL = config.public.apiBase as string
  const authStore = useAuthStore()
  const notifications = useNotifications()
  const isLoading = ref(false)
  const loadingMessage = ref('')

  function preserveFormState(formId: string, state: unknown): void {
    formStatePreservation[formId] = state
  }

  function getPreservedFormState<T>(formId: string): T | null {
    return formStatePreservation[formId] as T || null
  }

  function clearPreservedFormState(formId: string): void {
    delete formStatePreservation[formId]
  }

  async function request<T>(
    endpoint: string,
    options: FetchOptions = {}
  ): Promise<T> {
    const { timeout = 30000, requireAuth = true, loadingMessage: msg, preserveForm, ...fetchOptions } = options

    isLoading.value = true
    loadingMessage.value = msg || ''

    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...fetchOptions.headers as Record<string, string>,
    }

    if (requireAuth && authStore.accessToken) {
      headers['Authorization'] = `Bearer ${authStore.accessToken}`
    }

    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), timeout)

    try {
      const response = await $fetch<T>(`${baseURL}${endpoint}`, {
        ...fetchOptions,
        headers,
        signal: controller.signal,
      } as object)

      clearTimeout(timeoutId)
      isLoading.value = false
      if (preserveForm) {
        clearPreservedFormState(preserveForm)
      }
      return response
    } catch (error: unknown) {
      clearTimeout(timeoutId)
      isLoading.value = false

      const err = error as { data?: { detail?: string }; statusCode?: number }
      
      if (err.statusCode === 401 && requireAuth) {
        const refreshed = await authStore.refreshAccessToken()
        if (refreshed) {
          return request<T>(endpoint, options)
        }
        authStore.clearAuth()
        notifications.error('Session expired. Please log in again.')
        throw new Error('UNAUTHORIZED')
      }

      const message = err.data?.detail || 'An error occurred'
      notifications.error(message)
      throw error
    }
  }

  function get<T>(endpoint: string, options?: FetchOptions): Promise<T> {
    return request<T>(endpoint, { ...options, method: 'GET' })
  }

  function post<T>(endpoint: string, body?: unknown, options?: FetchOptions): Promise<T> {
    return request<T>(endpoint, { ...options, method: 'POST', body: body as BodyInit | null | undefined })
  }

  function put<T>(endpoint: string, body?: unknown, options?: FetchOptions): Promise<T> {
    return request<T>(endpoint, { ...options, method: 'PUT', body: body as BodyInit | null | undefined })
  }

  function patch<T>(endpoint: string, body?: unknown, options?: FetchOptions): Promise<T> {
    return request<T>(endpoint, { ...options, method: 'PATCH', body: body as BodyInit | null | undefined })
  }

  function del<T>(endpoint: string, options?: FetchOptions): Promise<T> {
    return request<T>(endpoint, { ...options, method: 'DELETE' })
  }

  return {
    get,
    post,
    put,
    patch,
    delete: del,
    isLoading,
    loadingMessage,
    preserveFormState,
    getPreservedFormState,
    clearPreservedFormState,
  }
}

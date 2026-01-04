import { ref, watch, onMounted } from 'vue'

interface FormState {
  [key: string]: string | number | boolean | null | undefined
}

const STORAGE_KEY_PREFIX = 'form_preservation_'

export function useFormPreservation(formId: string) {
  const storageKey = `${STORAGE_KEY_PREFIX}${formId}`
  const isRestored = ref(false)

  function saveFormState(state: FormState): void {
    if (process.client) {
      try {
        localStorage.setItem(storageKey, JSON.stringify({
          state,
          timestamp: Date.now(),
        }))
      } catch (e) {
        console.warn('Failed to save form state:', e)
      }
    }
  }

  function loadFormState(): FormState | null {
    if (process.client) {
      try {
        const stored = localStorage.getItem(storageKey)
        if (stored) {
          const data = JSON.parse(stored)
          const expiry = 24 * 60 * 60 * 1000
          if (Date.now() - data.timestamp < expiry) {
            isRestored.value = true
            return data.state
          }
          clearFormState()
        }
      } catch (e) {
        console.warn('Failed to load form state:', e)
      }
    }
    return null
  }

  function clearFormState(): void {
    if (process.client) {
      localStorage.removeItem(storageKey)
    }
  }

  function preserveOnLeave(formRef: Record<string, unknown>): void {
    if (process.client) {
      watch(formRef, () => {
        saveFormState(formRef as FormState)
      }, { deep: true })
    }
  }

  return {
    isRestored,
    saveFormState,
    loadFormState,
    clearFormState,
    preserveOnLeave,
  }
}

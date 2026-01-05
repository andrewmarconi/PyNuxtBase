<script setup lang="ts">
definePageMeta({
  middleware: ['guest']
})

import { ref, watch, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '~/store/auth'
import { useNotifications } from '~/composables/useNotifications'
import { useFormPreservation } from '~/composables/useFormPreservation'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const notifications = useNotifications()

const FORM_ID = 'login-form'
const { isRestored, loadFormState, clearFormState } = useFormPreservation(FORM_ID)

const formData = ref({
  email: '',
  password: '',
})

const isLoading = ref(false)
const emailError = ref('')
const passwordError = ref('')

onMounted(() => {
  const savedState = loadFormState()
  if (savedState) {
    formData.value.email = (savedState.email as string) || ''
    formData.value.password = (savedState.password as string) || ''
  }
})

watch(formData, () => {
  saveFormData()
}, { deep: true })

function saveFormData(): void {
  localStorage.setItem(`form_${FORM_ID}`, JSON.stringify(formData.value))
}

function loadSavedForm(): void {
  if (process.client) {
    try {
      const saved = localStorage.getItem(`form_${FORM_ID}`)
      if (saved) {
        const data = JSON.parse(saved)
        formData.value.email = data.email || ''
        formData.value.password = data.password || ''
      }
    } catch (e) {
      console.warn('Failed to load saved form data:', e)
    }
  }
}

function clearFormData(): void {
  if (process.client) {
    localStorage.removeItem(`form_${FORM_ID}`)
  }
}

function validateForm(): boolean {
  emailError.value = ''
  passwordError.value = ''
  let isValid = true

  if (!formData.value.email) {
    emailError.value = 'Email is required'
    isValid = false
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.value.email)) {
    emailError.value = 'Please enter a valid email address'
    isValid = false
  }

  if (!formData.value.password) {
    passwordError.value = 'Password is required'
    isValid = false
  }

  return isValid
}

function getRedirectUrl(): string {
  const redirectParam = route.query.redirect as string | undefined
  if (redirectParam && redirectParam.startsWith('/') && !redirectParam.includes('://')) {
    return decodeURIComponent(redirectParam)
  }
  return '/dashboard'
}

async function handleSubmit(): Promise<void> {
  if (!validateForm()) {
    return
  }

  isLoading.value = true

  try {
    const success = await authStore.login({
      email: formData.value.email,
      password: formData.value.password,
    })

    if (success) {
      clearFormData()
      notifications.success('Welcome back!')
      router.push(getRedirectUrl())
    } else {
      notifications.error('Invalid email or password')
    }
  } catch {
    notifications.error('An unexpected error occurred. Please try again.')
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="min-h-[calc(100vh-4rem)] flex items-center justify-center bg-gray-50 px-4">
    <div class="w-full max-w-md">
      <div class="bg-white rounded-xl shadow-sm border border-gray-100 p-8" role="main">
        <div class="text-center mb-8">
          <h1 class="text-2xl font-bold text-gray-900 mb-2">
            Welcome Back
          </h1>
          <p class="text-gray-600">
            Sign in to your account to continue
          </p>
        </div>

        <form @submit.prevent="handleSubmit" class="space-y-6" aria-label="Login form">
          <UiInput
            v-model="formData.email"
            label="Email Address"
            type="email"
            placeholder="you@example.com"
            autocomplete="email"
            required
            :error="emailError"
          />

          <UiInput
            v-model="formData.password"
            label="Password"
            type="password"
            placeholder="••••••••"
            autocomplete="current-password"
            required
            :error="passwordError"
          />

          <div class="flex items-center justify-between">
            <label class="flex items-center gap-2">
              <input
                type="checkbox"
                class="w-4 h-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
              />
              <span class="text-sm text-gray-600">Remember me</span>
            </label>
            <NuxtLink
              to="/forgot-password"
              class="text-sm text-primary-600 hover:text-primary-700"
            >
              Forgot password?
            </NuxtLink>
          </div>

          <UiButton
            type="submit"
            :loading="isLoading"
            block
          >
            Sign In
          </UiButton>
        </form>

        <div class="mt-6 text-center">
          <p class="text-sm text-gray-600">
            Don't have an account?
            <NuxtLink
              to="/register"
              class="text-primary-600 hover:text-primary-700 font-medium"
            >
              Sign up
            </NuxtLink>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

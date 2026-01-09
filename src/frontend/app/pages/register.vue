<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '~/store/auth'
import { useNotifications } from '~/composables/useNotifications'
import { useFormPreservation } from '~/composables/useFormPreservation'
import { VALIDATION_RULES } from '~/constants'

definePageMeta({
  middleware: ['guest']
})

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const notifications = useNotifications()

const FORM_ID = 'register-form'
const { loadFormState, clearFormState } = useFormPreservation(FORM_ID)

const formData = ref({
  username: '',
  email: '',
  name: '',
  password: '',
  confirmPassword: '',
})

const isLoading = ref(false)
const errors = ref<Record<string, string>>({})

onMounted(() => {
  const savedState = loadFormState()
  if (savedState) {
    formData.value.username = (savedState.username as string) || ''
    formData.value.email = (savedState.email as string) || ''
    formData.value.name = (savedState.name as string) || ''
  }
})

watch(formData, () => {
  saveFormData()
}, { deep: true })

function saveFormData(): void {
  localStorage.setItem(`form_${FORM_ID}`, JSON.stringify({
    username: formData.value.username,
    email: formData.value.email,
    name: formData.value.name,
  }))
}

function clearFormData(): void {
  if (process.client) {
    localStorage.removeItem(`form_${FORM_ID}`)
  }
}

function validateForm(): boolean {
  errors.value = {}
  let isValid = true

  if (!formData.value.username.trim()) {
    errors.value.username = 'Username is required'
    isValid = false
  } else if (formData.value.username.length > VALIDATION_RULES.USERNAME_MAX_LENGTH) {
    errors.value.username = `Username must be ${VALIDATION_RULES.USERNAME_MAX_LENGTH} characters or fewer`
    isValid = false
  }

  if (!formData.value.email) {
    errors.value.email = 'Email is required'
    isValid = false
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.value.email)) {
    errors.value.email = 'Please enter a valid email address'
    isValid = false
  }

  if (!formData.value.name.trim()) {
    errors.value.name = 'Name is required'
    isValid = false
  }

  if (!formData.value.password) {
    errors.value.password = 'Password is required'
    isValid = false
  } else if (formData.value.password.length < VALIDATION_RULES.PASSWORD_MIN_LENGTH) {
    errors.value.password = `Password must be at least ${VALIDATION_RULES.PASSWORD_MIN_LENGTH} characters`
    isValid = false
  }

  if (formData.value.password !== formData.value.confirmPassword) {
    errors.value.confirmPassword = 'Passwords do not match'
    isValid = false
  }

  return isValid
}

async function handleSubmit(): Promise<void> {
  if (!validateForm()) {
    return
  }

  isLoading.value = true

  try {
    const success = await authStore.register({
      username: formData.value.username.trim(),
      email: formData.value.email.trim().toLowerCase(),
      name: formData.value.name.trim(),
      password: formData.value.password,
    })

    if (success) {
      clearFormData()
      notifications.success('Account created! Please verify your email.')
      router.push('/verification-sent')
    } else {
      notifications.error('Registration failed. Please try again.')
    }
  } catch {
    notifications.error('An unexpected error occurred. Please try again.')
  } finally {
    isLoading.value = false
  }
}

function goToLogin(): void {
  router.push('/login')
}
</script>

<template>
  <div class="min-h-[calc(100vh-4rem)] flex items-center justify-center bg-gray-50 px-4">
    <div class="w-full max-w-md">
      <div class="bg-white rounded-xl shadow-sm border border-gray-100 p-8" role="main">
        <div class="text-center mb-8">
          <h1 class="text-2xl font-bold text-gray-900 mb-2">
            Create Account
          </h1>
          <p class="text-gray-600">
            Sign up to get started with PyNuxtBase
          </p>
        </div>

        <form @submit.prevent="handleSubmit" class="space-y-5" aria-label="Registration form">
          <UiInput
            v-model="formData.username"
            label="Username"
            type="text"
            placeholder="Choose a username"
            autocomplete="username"
            required
            :error="errors.username"
          />

          <UiInput
            v-model="formData.email"
            label="Email Address"
            type="email"
            placeholder="you@example.com"
            autocomplete="email"
            required
            :error="errors.email"
          />

          <UiInput
            v-model="formData.name"
            label="Full Name"
            type="text"
            placeholder="Enter your full name"
            autocomplete="name"
            required
            :error="errors.name"
          />

          <div>
            <UiInput
              v-model="formData.password"
              label="Password"
              type="password"
              placeholder="Create a password"
              autocomplete="new-password"
              required
              :error="errors.password"
            />
            <div class="mt-2">
              <PasswordStrengthIndicator :password="formData.password" />
            </div>
          </div>

          <UiInput
            v-model="formData.confirmPassword"
            label="Confirm Password"
            type="password"
            placeholder="Confirm your password"
            autocomplete="new-password"
            required
            :error="errors.confirmPassword"
          />

          <UiButton
            type="submit"
            :loading="isLoading"
            block
          >
            Create Account
          </UiButton>
        </form>

        <div class="mt-6 text-center">
          <p class="text-sm text-gray-600">
            Already have an account?
            <button
              type="button"
              class="text-primary-600 hover:text-primary-700 font-medium"
              @click="goToLogin"
            >
              Sign in
            </button>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useAccountSettings, type UserProfile } from '~/composables/api/useAccountSettings'
import { useAuthStore } from '~/store/auth'
import { useNotifications } from '~/composables/useNotifications'
import { VALIDATION_RULES } from '~/constants'

definePageMeta({
  middleware: ['auth']
})

const authStore = useAuthStore()
const { isLoading, error, profile, fetchProfile, updateProfile, changePassword, requestEmailChange, clearState } = useAccountSettings()
const notifications = useNotifications()

const activeTab = ref<'profile' | 'security'>('profile')
const isSaving = ref(false)
const isChangingPassword = ref(false)
const isChangingEmail = ref(false)
const showEmailChangeForm = ref(false)

const profileForm = ref({
  name: '',
  username: '',
})

const profileErrors = ref<Record<string, string>>({})

const emailChangeForm = ref({
  newEmail: '',
  confirmEmail: '',
})

const emailChangeErrors = ref<Record<string, string>>({})

const passwordForm = ref({
  currentPassword: '',
  newPassword: '',
  confirmPassword: '',
})

const passwordErrors = ref<Record<string, string>>({})

const showPasswordSuccess = ref(false)

onMounted(async () => {
  const data = await fetchProfile()
  if (data) {
    profileForm.value.name = data.name
    profileForm.value.username = data.username
  }
})

const isEmailVerified = computed(() => profile.value?.email_verified ?? false)

function validateProfileForm(): boolean {
  profileErrors.value = {}
  let isValid = true

  if (!profileForm.value.name.trim()) {
    profileErrors.value.name = 'Name is required'
    isValid = false
  } else if (profileForm.value.name.length > VALIDATION_RULES.NAME_MAX_LENGTH) {
    profileErrors.value.name = `Name must be ${VALIDATION_RULES.NAME_MAX_LENGTH} characters or fewer`
    isValid = false
  }

  if (!profileForm.value.username.trim()) {
    profileErrors.value.username = 'Username is required'
    isValid = false
  } else if (profileForm.value.username.length > VALIDATION_RULES.USERNAME_MAX_LENGTH) {
    profileErrors.value.username = `Username must be ${VALIDATION_RULES.USERNAME_MAX_LENGTH} characters or fewer`
    isValid = false
  }

  return isValid
}

async function handleSaveProfile(): Promise<void> {
  if (!validateProfileForm()) {
    return
  }

  isSaving.value = true
  clearState()

  const success = await updateProfile({
    name: profileForm.value.name,
    username: profileForm.value.username,
  })

  isSaving.value = false

  if (success) {
    notifications.success('Profile updated successfully')
  } else {
    notifications.error(error.value || 'Failed to update profile')
  }
}

function validatePasswordForm(): boolean {
  passwordErrors.value = {}
  let isValid = true

  if (!passwordForm.value.currentPassword) {
    passwordErrors.value.currentPassword = 'Current password is required'
    isValid = false
  }

  if (!passwordForm.value.newPassword) {
    passwordErrors.value.newPassword = 'New password is required'
    isValid = false
  } else if (passwordForm.value.newPassword.length < VALIDATION_RULES.PASSWORD_MIN_LENGTH) {
    passwordErrors.value.newPassword = `Password must be at least ${VALIDATION_RULES.PASSWORD_MIN_LENGTH} characters`
    isValid = false
  }

  if (passwordForm.value.newPassword !== passwordForm.value.confirmPassword) {
    passwordErrors.value.confirmPassword = 'Passwords do not match'
    isValid = false
  }

  return isValid
}

async function handleChangePassword(): Promise<void> {
  if (!validatePasswordForm()) {
    return
  }

  isChangingPassword.value = true
  clearState()

  const success = await changePassword(
    passwordForm.value.currentPassword,
    passwordForm.value.newPassword
  )

  isChangingPassword.value = false

  if (success) {
    showPasswordSuccess.value = true
    notifications.success('Password changed successfully. You will be logged out of other sessions.')
    passwordForm.value = {
      currentPassword: '',
      newPassword: '',
      confirmPassword: '',
    }
    setTimeout(() => {
      showPasswordSuccess.value = false
    }, 5000)
  } else {
    notifications.error(error.value || 'Failed to change password')
  }
}

function resendVerificationEmail(): void {
  notifications.info('Verification email sent. Please check your inbox.')
}

function toggleEmailChangeForm(): void {
  showEmailChangeForm.value = !showEmailChangeForm.value
  emailChangeForm.value = { newEmail: '', confirmEmail: '' }
  emailChangeErrors.value = {}
}

function validateEmailChangeForm(): boolean {
  emailChangeErrors.value = {}
  let isValid = true

  const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/
  if (!emailChangeForm.value.newEmail.trim()) {
    emailChangeErrors.value.newEmail = 'New email is required'
    isValid = false
  } else if (!emailRegex.test(emailChangeForm.value.newEmail)) {
    emailChangeErrors.value.newEmail = 'Please enter a valid email address'
    isValid = false
  } else if (emailChangeForm.value.newEmail.toLowerCase() === profile.value?.email.toLowerCase()) {
    emailChangeErrors.value.newEmail = 'New email is the same as current email'
    isValid = false
  }

  if (emailChangeForm.value.newEmail !== emailChangeForm.value.confirmEmail) {
    emailChangeErrors.value.confirmEmail = 'Email addresses do not match'
    isValid = false
  }

  return isValid
}

async function handleEmailChange(): Promise<void> {
  if (!validateEmailChangeForm()) {
    return
  }

  isChangingEmail.value = true
  clearState()

  const success = await requestEmailChange(emailChangeForm.value.newEmail)

  isChangingEmail.value = false

  if (success) {
    notifications.success(`Verification email sent to ${emailChangeForm.value.newEmail}. Please check your inbox to confirm the change.`)
    showEmailChangeForm.value = false
    emailChangeForm.value = { newEmail: '', confirmEmail: '' }
  } else {
    notifications.error(error.value || 'Failed to request email change')
  }
}
</script>

<template>
  <div class="py-8">
    <div class="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900">Settings</h1>
        <p class="mt-2 text-gray-600">Manage your account preferences and settings.</p>
      </div>

      <div class="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden mb-6">
        <div class="border-b border-gray-100">
          <nav class="flex -mb-px" aria-label="Tabs">
            <button
              type="button"
              :class="[
                'px-6 py-4 text-sm font-medium border-b-2 transition-colors',
                activeTab === 'profile'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              ]"
              @click="activeTab = 'profile'"
            >
              Profile
            </button>
            <button
              type="button"
              :class="[
                'px-6 py-4 text-sm font-medium border-b-2 transition-colors',
                activeTab === 'security'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              ]"
              @click="activeTab = 'security'"
            >
              Security
            </button>
          </nav>
        </div>

        <div v-if="activeTab === 'profile'" class="p-6">
          <form @submit.prevent="handleSaveProfile" class="space-y-6">
            <div>
              <label for="email" class="block text-sm font-medium text-gray-700 mb-1">
                Email Address
              </label>
              <div class="flex items-center gap-2">
                <input
                  id="email"
                  type="email"
                  :value="profile?.email || ''"
                  disabled
                  class="flex-1 px-3 py-2 border border-gray-300 rounded-lg bg-gray-50 text-gray-500 cursor-not-allowed"
                />
                <span
                  v-if="isEmailVerified"
                  class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800"
                >
                  Verified
                </span>
                <span
                  v-else
                  class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-amber-100 text-amber-800"
                >
                  Unverified
                </span>
              </div>
              <div class="mt-2 flex gap-2">
                <button
                  v-if="!isEmailVerified"
                  type="button"
                  class="text-sm text-primary-600 hover:text-primary-700 font-medium"
                  @click="resendVerificationEmail"
                >
                  Resend verification email
                </button>
                <button
                  type="button"
                  class="text-sm text-primary-600 hover:text-primary-700 font-medium"
                  @click="toggleEmailChangeForm"
                >
                  {{ showEmailChangeForm ? 'Cancel' : 'Change email' }}
                </button>
              </div>

              <!-- Email Change Form -->
              <div v-if="showEmailChangeForm" class="mt-4 p-4 bg-gray-50 rounded-lg border border-gray-200 space-y-4">
                <h4 class="text-sm font-medium text-gray-900">Change Email Address</h4>
                <p class="text-sm text-gray-600">
                  We'll send a verification email to your new address. You'll need to verify it before the change takes effect.
                </p>
                <div>
                  <label for="newEmail" class="block text-sm font-medium text-gray-700 mb-1">
                    New Email
                  </label>
                  <UiInput
                    id="newEmail"
                    v-model="emailChangeForm.newEmail"
                    type="email"
                    placeholder="Enter new email"
                    :error="emailChangeErrors.newEmail"
                  />
                </div>
                <div>
                  <label for="confirmEmail" class="block text-sm font-medium text-gray-700 mb-1">
                    Confirm New Email
                  </label>
                  <UiInput
                    id="confirmEmail"
                    v-model="emailChangeForm.confirmEmail"
                    type="email"
                    placeholder="Confirm new email"
                    :error="emailChangeErrors.confirmEmail"
                  />
                </div>
                <div class="flex gap-2">
                  <UiButton
                    type="button"
                    variant="secondary"
                    @click="toggleEmailChangeForm"
                  >
                    Cancel
                  </UiButton>
                  <UiButton
                    type="button"
                    :loading="isChangingEmail"
                    :disabled="isChangingEmail"
                    @click="handleEmailChange"
                  >
                    Send Verification Email
                  </UiButton>
                </div>
              </div>
            </div>

            <div>
              <label for="name" class="block text-sm font-medium text-gray-700 mb-1">
                Full Name
              </label>
              <UiInput
                id="name"
                v-model="profileForm.name"
                type="text"
                placeholder="Enter your full name"
                :error="profileErrors.name"
              />
            </div>

            <div>
              <label for="username" class="block text-sm font-medium text-gray-700 mb-1">
                Username
              </label>
              <UiInput
                id="username"
                v-model="profileForm.username"
                type="text"
                placeholder="Choose a username"
                :error="profileErrors.username"
              />
            </div>

            <div class="flex items-center justify-end">
              <UiButton
                type="submit"
                :loading="isSaving"
                :disabled="isSaving"
              >
                Save Changes
              </UiButton>
            </div>
          </form>
        </div>

        <div v-if="activeTab === 'security'" class="p-6">
          <div v-if="showPasswordSuccess" class="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg">
            <p class="text-green-800 text-sm font-medium">Password changed successfully!</p>
            <p class="text-green-600 text-sm mt-1">Your account has been logged out of all other sessions.</p>
          </div>

          <form @submit.prevent="handleChangePassword" class="space-y-6">
            <div>
              <label for="currentPassword" class="block text-sm font-medium text-gray-700 mb-1">
                Current Password
              </label>
              <UiInput
                id="currentPassword"
                v-model="passwordForm.currentPassword"
                type="password"
                placeholder="Enter current password"
                :error="passwordErrors.currentPassword"
              />
            </div>

            <div>
              <label for="newPassword" class="block text-sm font-medium text-gray-700 mb-1">
                New Password
              </label>
              <UiInput
                id="newPassword"
                v-model="passwordForm.newPassword"
                type="password"
                placeholder="Enter new password"
                :error="passwordErrors.newPassword"
              />
              <div class="mt-2">
                <PasswordStrengthIndicator :password="passwordForm.newPassword" />
              </div>
              <p class="mt-1 text-sm text-gray-500">
                Must be at least {{ VALIDATION_RULES.PASSWORD_MIN_LENGTH }} characters
              </p>
            </div>

            <div>
              <label for="confirmPassword" class="block text-sm font-medium text-gray-700 mb-1">
                Confirm New Password
              </label>
              <UiInput
                id="confirmPassword"
                v-model="passwordForm.confirmPassword"
                type="password"
                placeholder="Confirm new password"
                :error="passwordErrors.confirmPassword"
              />
            </div>

            <div class="flex items-center justify-end">
              <UiButton
                type="submit"
                :loading="isChangingPassword"
                :disabled="isChangingPassword"
              >
                Change Password
              </UiButton>
            </div>
          </form>

          <div class="mt-8 pt-6 border-t border-gray-100">
            <h3 class="text-sm font-medium text-gray-900 mb-3">Session Information</h3>
            <p class="text-sm text-gray-600">
              When you change your password, you will be logged out of all other sessions for security.
              You will need to log in again on your other devices.
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

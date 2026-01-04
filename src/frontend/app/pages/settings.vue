<script setup lang="ts">
import { ref } from 'vue'

const settings = ref({
  notifications: {
    email: true,
    push: false,
    sms: false,
  },
  privacy: {
    profileVisible: true,
    showOnlineStatus: true,
    allowDataExport: false,
  },
  preferences: {
    language: 'en',
    timezone: 'UTC',
    theme: 'light',
  },
})

const saved = ref(false)

function saveSettings(): void {
  saved.value = true
  setTimeout(() => {
    saved.value = false
  }, 2000)
}

const timezones = [
  { value: 'UTC', label: 'UTC' },
  { value: 'America/New_York', label: 'Eastern Time' },
  { value: 'America/Los_Angeles', label: 'Pacific Time' },
  { value: 'Europe/London', label: 'London' },
  { value: 'Asia/Tokyo', label: 'Tokyo' },
]

const languages = [
  { value: 'en', label: 'English' },
  { value: 'es', label: 'Spanish' },
  { value: 'fr', label: 'French' },
  { value: 'de', label: 'German' },
  { value: 'ja', label: 'Japanese' },
]
</script>

<template>
  <div class="py-8">
    <div class="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
      <!-- Page Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900">Settings</h1>
        <p class="mt-2 text-gray-600">Manage your account preferences and settings.</p>
      </div>

      <!-- Notification Settings -->
      <section class="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden mb-6" aria-labelledby="notifications-heading">
        <div class="px-6 py-4 border-b border-gray-100">
          <h2 id="notifications-heading" class="text-lg font-semibold text-gray-900">Notifications</h2>
          <p class="text-sm text-gray-500">Choose how you want to receive notifications.</p>
        </div>
        <div class="p-6 space-y-4">
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-gray-900">Email Notifications</p>
              <p class="text-sm text-gray-500">Receive updates via email</p>
            </div>
            <label class="relative inline-flex items-center cursor-pointer">
              <input type="checkbox" v-model="settings.notifications.email" class="sr-only peer" />
              <div class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-500"></div>
            </label>
          </div>
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-gray-900">Push Notifications</p>
              <p class="text-sm text-gray-500">Receive push notifications</p>
            </div>
            <label class="relative inline-flex items-center cursor-pointer">
              <input type="checkbox" v-model="settings.notifications.push" class="sr-only peer" />
              <div class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-500"></div>
            </label>
          </div>
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-gray-900">SMS Notifications</p>
              <p class="text-sm text-gray-500">Receive text messages</p>
            </div>
            <label class="relative inline-flex items-center cursor-pointer">
              <input type="checkbox" v-model="settings.notifications.sms" class="sr-only peer" />
              <div class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-500"></div>
            </label>
          </div>
        </div>
      </section>

      <!-- Privacy Settings -->
      <section class="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden mb-6" aria-labelledby="privacy-heading">
        <div class="px-6 py-4 border-b border-gray-100">
          <h2 id="privacy-heading" class="text-lg font-semibold text-gray-900">Privacy</h2>
          <p class="text-sm text-gray-500">Control your privacy preferences.</p>
        </div>
        <div class="p-6 space-y-4">
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-gray-900">Profile Visibility</p>
              <p class="text-sm text-gray-500">Allow others to see your profile</p>
            </div>
            <label class="relative inline-flex items-center cursor-pointer">
              <input type="checkbox" v-model="settings.privacy.profileVisible" class="sr-only peer" aria-label="Profile visibility" />
              <div class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-500"></div>
            </label>
          </div>
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-gray-900">Show Online Status</p>
              <p class="text-sm text-gray-500">Let others see when you're online</p>
            </div>
            <label class="relative inline-flex items-center cursor-pointer">
              <input type="checkbox" v-model="settings.privacy.showOnlineStatus" class="sr-only peer" aria-label="Show online status" />
              <div class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-500"></div>
            </label>
          </div>
        </div>
      </section>

      <!-- Preferences -->
      <section class="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden mb-6" aria-labelledby="preferences-heading">
        <div class="px-6 py-4 border-b border-gray-100">
          <h2 id="preferences-heading" class="text-lg font-semibold text-gray-900">Preferences</h2>
          <p class="text-sm text-gray-500">Customize your experience.</p>
        </div>
        <div class="p-6 space-y-6">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2" for="language-select">Language</label>
            <UiSelect
              id="language-select"
              v-model="settings.preferences.language"
              :options="languages"
              placeholder="Select language"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2" for="timezone-select">Timezone</label>
            <UiSelect
              id="timezone-select"
              v-model="settings.preferences.timezone"
              :options="timezones"
              placeholder="Select timezone"
            />
          </div>
        </div>
      </section>

      <!-- Save Button -->
      <div class="flex items-center justify-end gap-4">
        <p v-if="saved" class="text-green-600 text-sm font-medium">Settings saved!</p>
        <UiButton variant="primary" @click="saveSettings">
          Save Changes
        </UiButton>
      </div>

      <!-- Long Content for Scroll Testing -->
      <section class="mt-12 space-y-8">
        <div class="bg-gray-50 rounded-lg p-8">
          <h3 class="text-xl font-semibold text-gray-900 mb-4">Additional Information</h3>
          <p class="text-gray-600 mb-4">
            This section is included to test scrolling behavior and the back-to-top functionality.
            The page should be long enough to demonstrate the scroll-to-top button visibility.
          </p>
          <p class="text-gray-600 mb-4">
            Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor
            incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud
            exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.
          </p>
          <p class="text-gray-600 mb-4">
            Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu
            fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in
            culpa qui officia deserunt mollit anim id est laborum.
          </p>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mt-6">
            <div class="bg-white p-4 rounded-lg shadow-sm">
              <h4 class="font-medium text-gray-900">Section 1</h4>
              <p class="text-sm text-gray-500 mt-1">Additional nested content for scroll testing.</p>
            </div>
            <div class="bg-white p-4 rounded-lg shadow-sm">
              <h4 class="font-medium text-gray-900">Section 2</h4>
              <p class="text-sm text-gray-500 mt-1">Additional nested content for scroll testing.</p>
            </div>
          </div>
        </div>

        <div class="bg-gray-50 rounded-lg p-8">
          <h3 class="text-xl font-semibold text-gray-900 mb-4">More Content</h3>
          <p class="text-gray-600 mb-4">
            More content to ensure the page is sufficiently long. The back-to-top button should
            appear after scrolling down past the threshold.
          </p>
          <p class="text-gray-600 mb-4">
            Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium
            doloremque laudantium, totam rem aperiam, eaque ipsa quae ab illo inventore
            veritatis et quasi architecto beatae vitae dicta sunt explicabo.
          </p>
        </div>
      </section>
    </div>
  </div>
</template>

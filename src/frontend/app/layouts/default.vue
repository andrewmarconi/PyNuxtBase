<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '~/store/auth'
import { useNavigation } from '~/composables/useNavigation'
import { useNotifications } from '~/composables/useNotifications'
import { NAVIGATION_ROUTES } from '~/constants'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const { isMobileMenuOpen, isScrolled, toggleMobileMenu, closeMobileMenu, handleScroll } = useNavigation()
const { toasts, remove } = useNotifications()

const filteredNavItems = computed(() => {
  return authStore.isAuthenticated
    ? [
        { label: 'Home', to: NAVIGATION_ROUTES.HOME },
        { label: 'Dashboard', to: NAVIGATION_ROUTES.DASHBOARD },
        { label: 'Users', to: NAVIGATION_ROUTES.USERS },
        { label: 'Settings', to: NAVIGATION_ROUTES.SETTINGS },
      ]
    : [
        { label: 'Home', to: NAVIGATION_ROUTES.HOME },
      ]
})

async function handleLogout(): Promise<void> {
  await authStore.logout()
  closeMobileMenu()
  router.push(NAVIGATION_ROUTES.HOME)
}

onMounted(() => {
  window.addEventListener('scroll', handleScroll)
})

onUnmounted(() => {
  window.removeEventListener('scroll', handleScroll)
})
</script>

<template>
  <div class="min-h-screen flex flex-col">
    <!-- Toast Notifications -->
    <div class="fixed top-4 right-4 z-50 flex flex-col gap-2 pointer-events-none">
      <TransitionGroup name="toast">
        <UiToast
          v-for="toast in toasts"
          :key="toast.id"
          :toast="toast"
          @dismiss="remove"
        />
      </TransitionGroup>
    </div>

    <!-- Header -->
    <header
      :class="[
        'sticky top-0 z-40 transition-all duration-200',
        isScrolled ? 'bg-white/95 backdrop-blur-sm shadow-sm' : 'bg-white',
      ]"
    >
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          <!-- Logo -->
          <div class="flex-shrink-0">
            <NuxtLink to="/" class="text-xl font-bold text-primary-600">
              PyNuxtBase
            </NuxtLink>
          </div>

          <!-- Desktop Navigation -->
          <nav class="hidden md:flex items-center gap-6">
            <NuxtLink
              v-for="item in filteredNavItems"
              :key="item.to"
              :to="item.to"
              :class="[
                'text-sm font-medium transition-colors hover:text-primary-600',
                route.path === item.to ? 'text-primary-600' : 'text-gray-600',
              ]"
            >
              {{ item.label }}
            </NuxtLink>
          </nav>

          <!-- Right Side Actions -->
          <div class="flex items-center gap-4">
            <template v-if="authStore.isAuthenticated">
              <NuxtLink
                :to="NAVIGATION_ROUTES.PROFILE"
                class="text-sm text-gray-600 hover:text-primary-600"
              >
                {{ authStore.currentUser?.name || 'Profile' }}
              </NuxtLink>
              <UiButton
                variant="secondary"
                size="sm"
                @click="handleLogout"
              >
                Logout
              </UiButton>
            </template>
            <template v-else>
              <NuxtLink
                :to="NAVIGATION_ROUTES.LOGIN"
                class="text-sm font-medium text-gray-600 hover:text-primary-600"
              >
                Log in
              </NuxtLink>
              <UiButton
                to="/login"
                variant="primary"
                size="sm"
              >
                Sign up
              </UiButton>
            </template>

            <!-- Mobile Menu Button -->
            <button
              @click="toggleMobileMenu"
              class="md:hidden p-2 rounded-lg hover:bg-gray-100 transition-colors"
              aria-label="Toggle menu"
            >
              <svg v-if="!isMobileMenuOpen" class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
              </svg>
              <svg v-else class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        </div>
      </div>

      <!-- Mobile Navigation -->
      <Transition name="slide-down">
        <div
          v-if="isMobileMenuOpen"
          class="md:hidden border-t border-gray-100 bg-white"
        >
          <nav class="px-4 py-3 space-y-1">
            <NuxtLink
              v-for="item in filteredNavItems"
              :key="item.to"
              :to="item.to"
              @click="closeMobileMenu"
              :class="[
                'block px-3 py-2 rounded-lg text-base font-medium transition-colors',
                route.path === item.to
                  ? 'bg-primary-50 text-primary-600'
                  : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900',
              ]"
            >
              {{ item.label }}
            </NuxtLink>
          </nav>
        </div>
      </Transition>
    </header>

    <!-- Main Content -->
    <main class="flex-1">
      <UiVerificationBanner />
      <slot />
    </main>

    <!-- Back to Top Button -->
    <UiBackToTop />

    <!-- Footer -->
    <footer class="bg-white border-t border-gray-200">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div class="flex flex-col md:flex-row items-center justify-between gap-4">
          <p class="text-sm text-gray-500">
            © {{ new Date().getFullYear() }} PyNuxtBase. All rights reserved.
          </p>
          <div class="flex items-center gap-6">
            <a href="#" class="text-sm text-gray-500 hover:text-gray-700">Privacy</a>
            <a href="#" class="text-sm text-gray-500 hover:text-gray-700">Terms</a>
            <a href="#" class="text-sm text-gray-500 hover:text-gray-700">Contact</a>
          </div>
        </div>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.slide-down-enter-active {
  animation: slide-down 0.2s ease-out;
}

.slide-down-leave-active {
  animation: slide-down 0.15s ease-in reverse;
}

@keyframes slide-down {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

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

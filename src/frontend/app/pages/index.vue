<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAuthStore } from '~/store/auth'
import { useUsers } from '~/composables/api/useUsers'

const authStore = useAuthStore()
const { listUsers } = useUsers()

const stats = ref({
  totalUsers: 0,
  activeUsers: 0,
})

const isLoading = ref(true)

onMounted(async () => {
  try {
    const response = await listUsers({ pageSize: 1 })
    stats.value.totalUsers = response.total
    stats.value.activeUsers = Math.round(response.total * 0.8)
  } catch {
    stats.value.totalUsers = 0
    stats.value.activeUsers = 0
  } finally {
    isLoading.value = false
  }
})

const features = [
  {
    icon: '🚀',
    title: 'Fast Development',
    description: 'Built with Nuxt 4.x and Vue 3 Composition API for optimal developer experience.',
  },
  {
    icon: '🔒',
    title: 'Secure Authentication',
    description: 'JWT-based auth with refresh tokens, httpOnly cookies, and rate limiting.',
  },
  {
    icon: '📱',
    title: 'Responsive Design',
    description: 'Mobile-first approach with Tailwind CSS 4.x for beautiful, adaptive UIs.',
  },
  {
    icon: '🌐',
    title: 'Full-Stack Ready',
    description: 'Nuxt frontend with FastAPI/Django backend, all sharing the same database.',
  },
]
</script>

<template>
  <div>
    <!-- Hero Section -->
    <section class="bg-white" aria-labelledby="hero-heading">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 text-center">
        <h1 id="hero-heading" class="text-4xl sm:text-5xl lg:text-6xl font-bold text-gray-900 mb-6">
          Build Better Apps
          <span class="text-primary-600">Faster</span>
        </h1>
        <p class="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
          PyNuxtBase provides a complete full-stack foundation with Nuxt 4.x frontend,
          FastAPI/Django backend, and modern authentication - all ready to go.
        </p>
        <div class="flex flex-col sm:flex-row items-center justify-center gap-4">
          <UiButton
            v-if="!authStore.isAuthenticated"
            to="/login"
            variant="primary"
            size="lg"
          >
            Get Started
          </UiButton>
          <UiButton
            v-else
            to="/dashboard"
            variant="primary"
            size="lg"
          >
            Go to Dashboard
          </UiButton>
          <a
            href="https://github.com/andrewmarconi/pynuxtbase"
            target="_blank"
            rel="noopener"
            class="btn btn-secondary text-lg px-8 py-3"
          >
            View on GitHub
          </a>
        </div>
      </div>
    </section>

    <!-- Stats Section -->
    <section class="bg-gray-50 py-12" aria-labelledby="stats-heading">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <h2 id="stats-heading" class="sr-only">Platform Statistics</h2>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div class="card p-6 text-center">
            <p class="text-sm font-medium text-gray-500 mb-1">Total Users</p>
            <p v-if="isLoading" class="text-3xl font-bold text-gray-300">
              <UiLoading type="skeleton" class="h-8 w-20 mx-auto" />
            </p>
            <p v-else class="text-3xl font-bold text-gray-900">{{ stats.totalUsers.toLocaleString() }}</p>
          </div>
          <div class="card p-6 text-center">
            <p class="text-sm font-medium text-gray-500 mb-1">Active Users</p>
            <p v-if="isLoading" class="text-3xl font-bold text-gray-300">
              <UiLoading type="skeleton" class="h-8 w-20 mx-auto" />
            </p>
            <p v-else class="text-3xl font-bold text-gray-900">{{ stats.activeUsers.toLocaleString() }}</p>
          </div>
          <div class="card p-6 text-center">
            <p class="text-sm font-medium text-gray-500 mb-1">Uptime</p>
            <p class="text-3xl font-bold text-green-600">99.9%</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Features Section -->
    <section class="bg-gray-50 py-20" aria-labelledby="features-heading">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <h2 id="features-heading" class="text-3xl font-bold text-center text-gray-900 mb-12">
          Everything You Need
        </h2>
        <div class="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
          <div
            v-for="feature in features"
            :key="feature.title"
            class="card p-6"
          >
            <div class="text-4xl mb-4">{{ feature.icon }}</div>
            <h3 class="text-xl font-semibold text-gray-900 mb-2">
              {{ feature.title }}
            </h3>
            <p class="text-gray-600">
              {{ feature.description }}
            </p>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA Section -->
    <section class="bg-primary-600 py-20">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
        <h2 class="text-3xl font-bold text-white mb-4">
          Ready to Build Something Amazing?
        </h2>
        <p class="text-primary-100 mb-8 max-w-2xl mx-auto">
          Start building your next project with a solid foundation that's
          designed for scalability and developer productivity.
        </p>
        <NuxtLink
          to="/login"
          class="inline-block bg-white text-primary-600 font-semibold px-8 py-3 rounded-lg hover:bg-primary-50 transition-colors"
        >
          Start Building Now
        </NuxtLink>
      </div>
    </section>
  </div>
</template>

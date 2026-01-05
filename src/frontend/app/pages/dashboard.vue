<script setup lang="ts">
definePageMeta({
  middleware: ['auth']
})

import { ref } from 'vue'

const stats = ref([
  { label: 'Total Users', value: '1,234', change: '+12%', positive: true },
  { label: 'Active Sessions', value: '56', change: '+5%', positive: true },
  { label: 'Revenue', value: '$12,345', change: '-2%', positive: false },
])

const recentActivity = ref([
  { id: 1, action: 'User registration', user: 'john@example.com', time: '5 minutes ago' },
  { id: 2, action: 'Login', user: 'jane@example.com', time: '15 minutes ago' },
  { id: 3, action: 'Password reset', user: 'bob@example.com', time: '1 hour ago' },
  { id: 4, action: 'Profile update', user: 'alice@example.com', time: '2 hours ago' },
])
</script>

<template>
  <div class="py-8">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <!-- Page Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p class="mt-2 text-gray-600">Welcome back! Here's an overview of your application.</p>
      </div>

      <!-- Stats Grid -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8" role="region" aria-label="Statistics">
        <div
          v-for="stat in stats"
          :key="stat.label"
          class="bg-white rounded-xl shadow-sm border border-gray-100 p-6 hover:shadow-md transition-shadow"
        >
          <p class="text-sm font-medium text-gray-500">{{ stat.label }}</p>
          <div class="mt-2 flex items-baseline gap-2">
            <span class="text-3xl font-bold text-gray-900">{{ stat.value }}</span>
            <span
              :class="[
                'text-sm font-medium',
                stat.positive ? 'text-green-600' : 'text-red-600',
              ]"
              :aria-label="stat.positive ? 'Positive change' : 'Negative change'"
            >
              {{ stat.change }}
            </span>
          </div>
        </div>
      </div>

      <!-- Recent Activity -->
      <div class="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden" role="region" aria-label="Recent Activity">
        <div class="px-6 py-4 border-b border-gray-100">
          <h2 class="text-lg font-semibold text-gray-900">Recent Activity</h2>
        </div>
        <ul class="divide-y divide-gray-100" role="list" aria-label="Activity list">
          <li
            v-for="activity in recentActivity"
            :key="activity.id"
            class="px-6 py-4 hover:bg-gray-50 transition-colors"
          >
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm font-medium text-gray-900">{{ activity.action }}</p>
                <p class="text-sm text-gray-500">{{ activity.user }}</p>
              </div>
              <span class="text-xs text-gray-400">{{ activity.time }}</span>
            </div>
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>

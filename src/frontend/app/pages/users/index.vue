<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useUsers } from '~/composables/api/useUsers'
import type { User, PaginationParams, FilterParams } from '~/types'

const { listUsers } = useUsers()

const users = ref<User[]>([])
const isLoading = ref(true)
const error = ref<string | null>(null)
const searchQuery = ref('')
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const totalPages = computed(() => Math.ceil(total.value / pageSize))

async function fetchUsers(): Promise<void> {
  isLoading.value = true
  error.value = null

  try {
    const params: PaginationParams & FilterParams = {
      page: currentPage.value,
      pageSize,
      search: searchQuery.value || '',
    }

    const response = await listUsers(params)
    users.value = response.data
    total.value = response.total
  } catch {
    error.value = 'Failed to load users. Please try again.'
  } finally {
    isLoading.value = false
  }
}

function handleSearch(): void {
  currentPage.value = 1
  fetchUsers()
}

function goToPage(page: number): void {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
    fetchUsers()
  }
}

function getRoleBadgeClass(role: string): string {
  const classes: Record<string, string> = {
    admin: 'bg-purple-100 text-purple-700',
    staff: 'bg-blue-100 text-blue-700',
    user: 'bg-gray-100 text-gray-700',
  }
  return classes[role] ?? 'bg-gray-100 text-gray-700'
}

function formatDate(dateString: string): string {
  return new Date(dateString).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

onMounted(() => {
  fetchUsers()
})
</script>

<template>
  <div class="py-8">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <!-- Page Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900">Users</h1>
        <p class="mt-2 text-gray-600">Manage and view all registered users.</p>
      </div>

      <!-- Search and Filters -->
      <div class="card p-4 mb-6">
        <div class="flex flex-col sm:flex-row gap-4">
          <div class="flex-1">
            <UiInput
              v-model="searchQuery"
              type="search"
              placeholder="Search users..."
              @keyup.enter="handleSearch"
            />
          </div>
          <UiButton variant="primary" @click="handleSearch" :loading="isLoading">
            Search
          </UiButton>
        </div>
      </div>

      <!-- Error State -->
      <UiErrorState
        v-if="error"
        :message="error"
        @retry="fetchUsers"
      />

      <!-- Users Table -->
      <div v-else class="card overflow-hidden">
        <div class="overflow-x-auto">
          <table class="w-full" role="table">
            <thead class="bg-gray-50 border-b border-gray-100">
              <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  User
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Role
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Joined
                </th>
                <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-100">
              <tr v-if="isLoading" v-for="i in pageSize" :key="i">
                <td colspan="5" class="px-6 py-4">
                  <UiLoading type="skeleton" class="h-6 w-full" />
                </td>
              </tr>
              <template v-else>
                <tr
                  v-for="user in users"
                  :key="user.id"
                  class="hover:bg-gray-50 transition-colors"
                >
                  <td class="px-6 py-4 whitespace-nowrap">
                    <div class="flex items-center">
                      <div class="h-10 w-10 rounded-full bg-primary-100 flex items-center justify-center">
                        <span class="text-primary-700 font-medium">
                          {{ user.name.charAt(0).toUpperCase() }}
                        </span>
                      </div>
                      <div class="ml-4">
                        <div class="text-sm font-medium text-gray-900">{{ user.name }}</div>
                        <div class="text-sm text-gray-500">{{ user.email }}</div>
                      </div>
                    </div>
                  </td>
                  <td class="px-6 py-4 whitespace-nowrap">
                    <span :class="['inline-flex px-2 py-1 text-xs font-semibold rounded-full', getRoleBadgeClass(user.role)]">
                      {{ user.role }}
                    </span>
                  </td>
                  <td class="px-6 py-4 whitespace-nowrap">
                    <span :class="['inline-flex px-2 py-1 text-xs font-semibold rounded-full', user.isActive ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-700']">
                      {{ user.isActive ? 'Active' : 'Inactive' }}
                    </span>
                  </td>
                  <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {{ formatDate(user.createdAt) }}
                  </td>
                  <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                    <UiButton variant="ghost" size="sm">
                      View
                    </UiButton>
                  </td>
                </tr>
              </template>
            </tbody>
          </table>
        </div>

        <!-- Pagination -->
        <div v-if="totalPages > 1" class="px-6 py-4 border-t border-gray-100 flex items-center justify-between">
          <div class="text-sm text-gray-500">
            Showing {{ (currentPage - 1) * pageSize + 1 }} to {{ Math.min(currentPage * pageSize, total) }} of {{ total }} users
          </div>
          <div class="flex gap-2">
            <UiButton
              variant="outline"
              size="sm"
              :disabled="currentPage === 1"
              @click="goToPage(currentPage - 1)"
            >
              Previous
            </UiButton>
            <UiButton
              variant="outline"
              size="sm"
              :disabled="currentPage === totalPages"
              @click="goToPage(currentPage + 1)"
            >
              Next
            </UiButton>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

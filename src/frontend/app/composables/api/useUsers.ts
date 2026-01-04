import { useApi } from './base'
import { useNotifications } from '~/composables/useNotifications'
import { API_ENDPOINTS } from '~/constants'
import type { User, PaginatedResponse, PaginationParams, FilterParams } from '~/types'

export function useUsers() {
  const api = useApi()
  const notifications = useNotifications()

  async function listUsers(
    params: PaginationParams & FilterParams = {}
  ): Promise<PaginatedResponse<User>> {
    const queryParams = new URLSearchParams()
    
    if (params.page) queryParams.set('page', params.page.toString())
    if (params.pageSize) queryParams.set('page_size', params.pageSize.toString())
    if (params.sortBy) queryParams.set('sort_by', params.sortBy)
    if (params.sortOrder) queryParams.set('sort_order', params.sortOrder)
    if (params.search) queryParams.set('search', params.search)
    if (params.isActive !== undefined) queryParams.set('is_active', params.isActive.toString())
    if (params.role) queryParams.set('role', params.role)

    const query = queryParams.toString()
    const endpoint = query ? `${API_ENDPOINTS.USERS}?${query}` : API_ENDPOINTS.USERS

    return api.get<PaginatedResponse<User>>(endpoint)
  }

  async function getUser(id: string): Promise<User | null> {
    try {
      return await api.get<User>(API_ENDPOINTS.USER_BY_ID(id))
    } catch {
      notifications.error('Failed to load user')
      return null
    }
  }

  async function createUser(data: Partial<User>): Promise<User | null> {
    try {
      const user = await api.post<User>(API_ENDPOINTS.USERS, data)
      notifications.success('User created successfully')
      return user
    } catch {
      return null
    }
  }

  async function updateUser(id: string, data: Partial<User>): Promise<User | null> {
    try {
      const user = await api.patch<User>(API_ENDPOINTS.USER_BY_ID(id), data)
      notifications.success('User updated successfully')
      return user
    } catch {
      return null
    }
  }

  async function deleteUser(id: string): Promise<boolean> {
    try {
      await api.delete(API_ENDPOINTS.USER_BY_ID(id))
      notifications.success('User deleted successfully')
      return true
    } catch {
      return false
    }
  }

  return {
    listUsers,
    getUser,
    createUser,
    updateUser,
    deleteUser,
  }
}

// ============================================================================
// Authentication Middleware for PyNuxtBase
// Protects routes that require authentication
// ============================================================================

import { useAuthStore } from '~/store/auth'

export default defineNuxtRouteMiddleware((to) => {
  const authStore = useAuthStore()

  const protectedRoutes = ['/dashboard', '/settings', '/users', '/profile']

  const requiresAuth = protectedRoutes.some(route => to.path.startsWith(route))

  if (requiresAuth && !authStore.isAuthenticated) {
    const redirectUrl = to.fullPath !== '/' ? `?redirect=${encodeURIComponent(to.fullPath)}` : ''
    return navigateTo(`/login${redirectUrl}`)
  }
})

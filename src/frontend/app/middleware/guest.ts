// ============================================================================
// Guest Middleware for PyNuxtBase
// Redirects authenticated users away from guest-only routes (login, register, etc.)
// ============================================================================

import { useAuthStore } from '~/store/auth'

export default defineNuxtRouteMiddleware((to) => {
  const authStore = useAuthStore()

  const guestRoutes = ['/login', '/register', '/forgot-password', '/reset-password']

  const isGuestRoute = guestRoutes.some(route => to.path === route)

  if (isGuestRoute && authStore.isAuthenticated) {
    const redirectParam = to.query.redirect as string | undefined
    const redirectUrl = redirectParam && redirectParam.startsWith('/') && !redirectParam.includes('://')
      ? redirectParam
      : '/dashboard'
    return navigateTo(redirectUrl)
  }
})

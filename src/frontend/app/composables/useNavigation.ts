import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { NAVIGATION_ROUTES } from '~/constants'

export interface NavigationItem {
  label: string
  to: string
  icon?: string
  requiresAuth?: boolean
  children?: NavigationItem[]
}

export interface NavigationState {
  isMobileMenuOpen: boolean
  isScrolled: boolean
  isOnline: boolean
  currentRoute: string
}

export function useNavigation() {
  const router = useRouter()
  const route = useRoute()

  const isMobileMenuOpen = ref(false)
  const isScrolled = ref(false)
  const isOnline = ref(true)

  function handleOnline(): void {
    isOnline.value = true
  }

  function handleOffline(): void {
    isOnline.value = false
  }

  onMounted(() => {
    if (process.client) {
      isOnline.value = navigator.onLine
      window.addEventListener('online', handleOnline)
      window.addEventListener('offline', handleOffline)
    }
  })

  onUnmounted(() => {
    if (process.client) {
      window.removeEventListener('online', handleOnline)
      window.removeEventListener('offline', handleOffline)
    }
  })

  const navigationItems: NavigationItem[] = [
    {
      label: 'Home',
      to: NAVIGATION_ROUTES.HOME,
      icon: 'i-heroicons-home',
    },
    {
      label: 'Dashboard',
      to: NAVIGATION_ROUTES.DASHBOARD,
      icon: 'i-heroicons-squares-2x2',
      requiresAuth: true,
    },
    {
      label: 'Users',
      to: NAVIGATION_ROUTES.USERS,
      icon: 'i-heroicons-users',
      requiresAuth: true,
    },
    {
      label: 'Settings',
      to: NAVIGATION_ROUTES.SETTINGS,
      icon: 'i-heroicons-cog-6-tooth',
      requiresAuth: true,
    },
  ]

  const publicItems = navigationItems.filter(item => !item.requiresAuth)

  const authItems = computed(() => {
    return navigationItems.filter(item => !item.requiresAuth)
  })

  const allItems = computed(() => {
    return navigationItems
  })

  const currentRoute = computed(() => {
    return route.path
  })

  const isActiveRoute = (itemTo: string): boolean => {
    if (itemTo === NAVIGATION_ROUTES.HOME) {
      return route.path === itemTo
    }
    return route.path.startsWith(itemTo)
  }

  function toggleMobileMenu(): void {
    isMobileMenuOpen.value = !isMobileMenuOpen.value
  }

  function closeMobileMenu(): void {
    isMobileMenuOpen.value = false
  }

  function navigateTo(path: string): void {
    closeMobileMenu()
    router.push(path)
  }

  function handleScroll(): void {
    isScrolled.value = window.scrollY > 10
  }

  function getPageTitle(): string {
    const currentPath = route.path
    const foundItem = navigationItems.find(item => item.to === currentPath || currentPath.startsWith(item.to))
    return foundItem?.label || 'PyNuxtBase'
  }

  function setPageTitle(title: string): void {
    if (process.client) {
      document.title = title
    }
  }

  function usePageTitle(defaultTitle: string): void {
    setPageTitle(defaultTitle)
  }

  return {
    isMobileMenuOpen,
    isScrolled,
    isOnline,
    currentRoute,
    navigationItems,
    publicItems,
    authItems,
    allItems,
    isActiveRoute,
    toggleMobileMenu,
    closeMobileMenu,
    navigateTo,
    handleScroll,
    getPageTitle,
    setPageTitle,
    usePageTitle,
  }
}

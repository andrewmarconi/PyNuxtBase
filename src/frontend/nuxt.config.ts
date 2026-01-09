// https://nuxt.com/docs/api/configuration/nuxt-config
import tailwindcss from '@tailwindcss/vite'

export default defineNuxtConfig({
  compatibilityDate: '2024-11-01',
  devtools: { enabled: true },
  debug: true,

  modules: [
    '@pinia/nuxt',
    '@nuxt/ui',
  ],

  css: ['~/assets/main.css'],

  vite: {
    plugins: [
      tailwindcss(),
    ],
  },

  runtimeConfig: {
    // Private keys - only available server-side
    apiSecret: '',

    // Public keys - exposed to client
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:8000/api',
    }
  },

  typescript: {
    strict: true,
    typeCheck: false,
  },

  app: {
    pageTransition: { name: 'page', mode: 'out-in' },
    head: {
      charset: 'utf-8',
      viewport: 'width=device-width, initial-scale=1',
      title: 'PyNuxtBase',
      titleTemplate: '%s | PyNuxtBase',
      meta: [
        { name: 'description', content: 'PyNuxtBase - A full-stack foundation with Nuxt 4.x frontend, FastAPI/Django backend, and modern authentication' },
        { name: 'theme-color', content: '#0284c7' },
      ],
      link: [
        { rel: 'icon', type: 'image/x-icon', href: '/favicon.ico' },
        { rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' },
      ],
    }
  },

  future: {
    compatibilityVersion: 4,
  },
})

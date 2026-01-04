// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2024-11-01',
  devtools: { enabled: true },
  debug: true,

  modules: [
    '@nuxt/ui',
  ],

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
    typeCheck: true,
  },

  app: {
    head: {
      charset: 'utf-8',
      viewport: 'width=device-width, initial-scale=1',
    }
  },

  future: {
    compatibilityVersion: 4,
  },
})

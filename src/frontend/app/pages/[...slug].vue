<script setup lang="ts">
definePageMeta({
  layout: 'default',
})
</script>

<template>
  <div class="min-h-[calc(100vh-4rem)] flex items-center justify-center bg-gray-50 px-4">
    <UiErrorState
      title="Page Not Found"
      message="The page you're looking for doesn't exist or has been moved."
      code="404"
      show-retry
      retry-label="Go Home"
      @retry="navigateTo('/')"
    />
  </div>
</template>

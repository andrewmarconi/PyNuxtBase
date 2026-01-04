<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(defineProps<{
  title?: string
  subtitle?: string
  padding?: 'none' | 'sm' | 'md' | 'lg'
  hoverable?: boolean
  bordered?: boolean
  to?: string
}>(), {
  padding: 'md',
  hoverable: false,
  bordered: true,
})

const paddingClasses = computed(() => {
  const paddings: Record<string, string> = {
    none: '',
    sm: 'p-4',
    md: 'p-6',
    lg: 'p-8',
  }
  return paddings[props.padding]
})

const cardClass = computed(() => {
  const base = 'bg-white rounded-xl shadow-sm'
  const borders = props.bordered ? 'border border-gray-100' : ''
  const hover = props.hoverable ? 'hover:shadow-md transition-shadow duration-200 cursor-pointer' : ''
  return `${base} ${borders} ${hover} ${paddingClasses.value}`
})
</script>

<template>
  <NuxtLink v-if="to" :to="to" :class="cardClass">
    <div v-if="title || subtitle" class="mb-4">
      <h3 v-if="title" class="text-lg font-semibold text-gray-900">
        {{ title }}
      </h3>
      <p v-if="subtitle" class="text-sm text-gray-500 mt-1">
        {{ subtitle }}
      </p>
    </div>
    <slot />
  </NuxtLink>
  <div v-else :class="cardClass">
    <div v-if="title || subtitle" class="mb-4">
      <h3 v-if="title" class="text-lg font-semibold text-gray-900">
        {{ title }}
      </h3>
      <p v-if="subtitle" class="text-sm text-gray-500 mt-1">
        {{ subtitle }}
      </p>
    </div>
    <slot />
  </div>
</template>

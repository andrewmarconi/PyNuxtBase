<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(defineProps<{
  variant?: 'text' | 'circular' | 'rectangular' | 'card'
  width?: string | number
  height?: string | number
  lines?: number
  animated?: boolean
}>(), {
  variant: 'text',
  lines: 1,
  animated: true,
})

const skeletonClass = computed(() => {
  const base = 'bg-gray-200 rounded'
  const animation = props.animated ? 'animate-pulse' : ''
  
  switch (props.variant) {
    case 'circular':
      return `${base} ${animation} rounded-full`
    case 'rectangular':
      return `${base} ${animation}`
    case 'card':
      return `${base} ${animation} shadow-sm`
    default:
      return `${base} ${animation}`
  }
})

const style = computed(() => {
  const width = typeof props.width === 'number' ? `${props.width}px` : props.width
  const height = typeof props.height === 'number' ? `${props.height}px` : props.height
  return {
    width: width || (props.variant === 'text' ? '100%' : undefined),
    height: height || (props.variant === 'text' ? '1rem' : undefined),
  }
})

function getLineWidth(index: number): string {
  if (props.lines === 1) return 'w-3/4'
  if (index === props.lines) return 'w-1/2'
  if (index === 1) return 'w-5/6'
  return 'w-full'
}
</script>

<template>
  <div :class="skeletonClass" :style="style">
    <template v-if="variant === 'text' && lines > 1">
      <div
        v-for="i in lines"
        :key="i"
        :class="['h-4 rounded', i < lines ? 'mb-2' : '', getLineWidth(i)]"
      />
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, useId } from 'vue'

const props = withDefaults(defineProps<{
  modelValue: string | number
  label?: string
  placeholder?: string
  error?: string
  type?: 'text' | 'email' | 'password' | 'number' | 'tel' | 'url' | 'search'
  disabled?: boolean
  required?: boolean
  name?: string
  id?: string
  autocomplete?: string
  hint?: string
}>(), {
  type: 'text',
  disabled: false,
  required: false,
})

const emit = defineEmits<{
  'update:modelValue': [value: string | number]
}>()

const uniqueId = useId()
const inputId = computed(() => props.id || uniqueId)

const inputClass = computed(() => {
  const base = 'block w-full rounded-lg border transition-colors duration-200'
  const padding = 'px-4 py-2.5'
  const text = 'text-gray-900 placeholder-gray-400'
  
  let states = 'bg-white border-gray-300 focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20'
  
  if (props.disabled) {
    states = 'bg-gray-50 border-gray-200 text-gray-500 cursor-not-allowed'
  } else if (props.error) {
    states = 'bg-white border-red-300 focus:border-red-500 focus:ring-2 focus:ring-red-500/20'
  }
  
  return `${base} ${padding} ${text} ${states}`
})

function handleInput(event: Event): void {
  const target = event.target as HTMLInputElement
  emit('update:modelValue', target.value)
}
</script>

<template>
  <div class="w-full">
    <label
      v-if="label"
      :for="inputId"
      class="block text-sm font-medium text-gray-700 mb-1.5"
    >
      {{ label }}
      <span v-if="required" class="text-red-500 ml-0.5">*</span>
    </label>
    
    <div class="relative">
      <input
        :id="inputId"
        :type="type"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :required="required"
        :name="name"
        :autocomplete="autocomplete"
        :class="inputClass"
        :aria-invalid="!!error"
        :aria-describedby="error ? `${inputId}-error` : hint ? `${inputId}-hint` : undefined"
        @input="handleInput"
      />
      
      <div v-if="$slots.append" class="absolute inset-y-0 right-0 flex items-center pr-3">
        <slot name="append" />
      </div>
    </div>
    
    <p
      v-if="hint && !error"
      :id="`${inputId}-hint`"
      class="mt-1.5 text-sm text-gray-500"
    >
      {{ hint }}
    </p>
    
    <p
      v-if="error"
      :id="`${inputId}-error`"
      class="mt-1.5 text-sm text-red-600 flex items-center gap-1"
      role="alert"
    >
      <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
        <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
      </svg>
      {{ error }}
    </p>
  </div>
</template>

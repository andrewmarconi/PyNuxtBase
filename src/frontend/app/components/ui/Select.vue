<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'

export interface SelectOption {
  label: string
  value: string | number
  disabled?: boolean
}

const props = withDefaults(defineProps<{
  modelValue: string | number
  options: SelectOption[]
  placeholder?: string
  label?: string
  error?: string
  disabled?: boolean
  searchable?: boolean
}>(), {
  placeholder: 'Select an option',
  disabled: false,
  searchable: false,
})

const emit = defineEmits<{
  'update:modelValue': [value: string | number]
}>()

const isOpen = ref(false)
const searchQuery = ref('')
const dropdownRef = ref<HTMLElement | null>(null)

const filteredOptions = computed(() => {
  if (!props.searchable || !searchQuery.value) {
    return props.options
  }
  return props.options.filter(opt => 
    opt.label.toLowerCase().includes(searchQuery.value.toLowerCase())
  )
})

const selectedOption = computed(() => {
  return props.options.find(opt => opt.value === props.modelValue)
})

function toggleDropdown(): void {
  if (props.disabled) return
  isOpen.value = !isOpen.value
  if (isOpen.value && props.searchable) {
    searchQuery.value = ''
  }
}

function selectOption(option: SelectOption): void {
  if (option.disabled) return
  emit('update:modelValue', option.value)
  isOpen.value = false
}

function handleClickOutside(event: MouseEvent): void {
  if (dropdownRef.value && !dropdownRef.value.contains(event.target as Node)) {
    isOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<template>
  <div class="w-full" ref="dropdownRef">
    <label v-if="label" :for="undefined" class="block text-sm font-medium text-gray-700 mb-1.5">
      {{ label }}
    </label>
    
    <div class="relative">
      <button
        type="button"
        :class="[
          'w-full text-left rounded-lg border transition-colors duration-200',
          'px-4 py-2.5 bg-white',
          error ? 'border-red-300 focus:border-red-500 focus:ring-2 focus:ring-red-500/20' : 'border-gray-300 focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20',
          disabled ? 'bg-gray-50 text-gray-500 cursor-not-allowed' : 'cursor-pointer',
        ]"
        :disabled="disabled"
        @click="toggleDropdown"
      >
        <span :class="selectedOption ? 'text-gray-900' : 'text-gray-400'">
          {{ selectedOption?.label || placeholder }}
        </span>
        <span class="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none">
          <svg class="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
          </svg>
        </span>
      </button>

      <Transition
        enter-active-class="transition ease-out duration-100"
        enter-from-class="transform opacity-0 scale-95"
        enter-to-class="transform opacity-100 scale-100"
        leave-active-class="transition ease-in duration-75"
        leave-from-class="transform opacity-100 scale-100"
        leave-to-class="transform opacity-0 scale-95"
      >
        <div
          v-if="isOpen"
          class="absolute z-10 w-full mt-1 bg-white border border-gray-200 rounded-lg shadow-lg max-h-60 overflow-auto"
        >
          <div v-if="searchable" class="p-2 border-b border-gray-100">
            <input
              v-model="searchQuery"
              type="text"
              :placeholder="'Search...'"
              class="w-full px-3 py-2 text-sm border border-gray-200 rounded-md focus:outline-none focus:border-primary-500"
            />
          </div>
          
          <ul class="py-1">
            <li
              v-for="option in filteredOptions"
              :key="option.value"
              :class="[
                'px-4 py-2 cursor-pointer transition-colors',
                option.value === modelValue ? 'bg-primary-50 text-primary-700' : 'text-gray-700 hover:bg-gray-50',
                option.disabled ? 'opacity-50 cursor-not-allowed' : '',
              ]"
              @click="selectOption(option)"
            >
              {{ option.label }}
            </li>
            
            <li
              v-if="filteredOptions.length === 0"
              class="px-4 py-2 text-sm text-gray-500 text-center"
            >
              No results found
            </li>
          </ul>
        </div>
      </Transition>
    </div>
    
    <p v-if="error" class="mt-1.5 text-sm text-red-600 flex items-center gap-1" role="alert">
      <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
        <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
      </svg>
      {{ error }}
    </p>
  </div>
</template>

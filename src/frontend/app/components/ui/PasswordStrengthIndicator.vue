<script setup lang="ts">
import { computed } from 'vue'
import { usePasswordStrength, getStrengthBarColor } from '~/composables/usePasswordStrength'

interface Props {
  password: string
  showFeedback?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  showFeedback: true,
})

const passwordComputed = computed(() => props.password)
const strength = usePasswordStrength(passwordComputed)
const barColor = computed(() => getStrengthBarColor(strength.value.level))
</script>

<template>
  <div v-if="password" class="space-y-2">
    <!-- Strength Bar -->
    <div class="w-full h-2 bg-gray-200 rounded-full overflow-hidden">
      <div
        :class="[barColor, 'h-full transition-all duration-300 ease-out']"
        :style="{ width: `${strength.percentage}%` }"
      />
    </div>

    <!-- Feedback Text -->
    <div v-if="showFeedback" class="flex items-center justify-between text-sm">
      <span :class="strength.color" class="font-medium capitalize">
        {{ strength.level.replace('-', ' ') }}
      </span>
      <span class="text-gray-600">
        {{ strength.feedback }}
      </span>
    </div>
  </div>
</template>

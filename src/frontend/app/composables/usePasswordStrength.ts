// ============================================================================
// Password Strength Composable for PyNuxtBase
// Provides password strength calculation and feedback
// ============================================================================

import { computed, type ComputedRef } from 'vue'

export interface PasswordStrength {
  score: number // 0-4
  level: 'weak' | 'fair' | 'good' | 'strong' | 'very-strong'
  color: string
  percentage: number
  feedback: string
}

/**
 * Calculate password strength based on various criteria
 */
export function usePasswordStrength(password: ComputedRef<string> | string): ComputedRef<PasswordStrength> {
  const passwordRef = typeof password === 'string' ? computed(() => password) : password

  return computed(() => {
    const pwd = passwordRef.value
    let score = 0

    if (!pwd) {
      return {
        score: 0,
        level: 'weak',
        color: 'text-gray-400',
        percentage: 0,
        feedback: 'Enter a password',
      }
    }

    // Length scoring
    if (pwd.length >= 8) score += 1
    if (pwd.length >= 12) score += 1
    if (pwd.length >= 16) score += 1

    // Character variety scoring
    if (/[a-z]/.test(pwd)) score += 1 // lowercase
    if (/[A-Z]/.test(pwd)) score += 1 // uppercase
    if (/\d/.test(pwd)) score += 1 // numbers
    if (/[^a-zA-Z0-9]/.test(pwd)) score += 1 // special characters

    // Common patterns penalty
    const commonPatterns = [
      /^[0-9]+$/, // all numbers
      /^[a-zA-Z]+$/, // all letters
      /(.)\1{2,}/, // repeated characters (3+ times)
      /^(123|abc|qwerty|password|admin)/i, // common sequences
    ]

    for (const pattern of commonPatterns) {
      if (pattern.test(pwd)) {
        score = Math.max(0, score - 1)
        break
      }
    }

    // Cap score at 4 for very short passwords
    if (pwd.length < 8) {
      score = Math.min(score, 1)
    }

    // Determine level, color, and feedback based on score
    let level: PasswordStrength['level']
    let color: string
    let feedback: string
    let percentage: number

    if (score <= 2) {
      level = 'weak'
      color = 'text-red-600'
      percentage = 25
      feedback = pwd.length < 8
        ? 'Too short - use at least 8 characters'
        : 'Add uppercase, numbers, and symbols'
    } else if (score <= 4) {
      level = 'fair'
      color = 'text-orange-500'
      percentage = 50
      feedback = 'Add more character variety for better security'
    } else if (score <= 6) {
      level = 'good'
      color = 'text-yellow-600'
      percentage = 75
      feedback = 'Good password - consider making it longer'
    } else if (score <= 7) {
      level = 'strong'
      color = 'text-green-600'
      percentage = 90
      feedback = 'Strong password!'
    } else {
      level = 'very-strong'
      color = 'text-green-700'
      percentage = 100
      feedback = 'Excellent password!'
    }

    return {
      score: Math.min(score, 8),
      level,
      color,
      percentage,
      feedback,
    }
  })
}

/**
 * Get background color class for strength bar
 */
export function getStrengthBarColor(level: PasswordStrength['level']): string {
  switch (level) {
    case 'weak':
      return 'bg-red-500'
    case 'fair':
      return 'bg-orange-500'
    case 'good':
      return 'bg-yellow-500'
    case 'strong':
      return 'bg-green-500'
    case 'very-strong':
      return 'bg-green-600'
    default:
      return 'bg-gray-300'
  }
}

import { describe, expect, it } from 'vitest'
import { BASAR_ACCENT, onBrandTextColor } from './brand-workspace'

// WCAG 2.x relative luminance and contrast ratio, written here on purpose
// (not imported) so the test checks the function against an independent rule.
function luminance(hex: string): number {
  const c = hex.replace(/^#/, '')
  const channel = (i: number) => {
    const v = parseInt(c.slice(i, i + 2), 16) / 255
    return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4)
  }
  return 0.2126 * channel(0) + 0.7152 * channel(2) + 0.0722 * channel(4)
}

function contrast(a: string, b: string): number {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x)
  return (hi + 0.05) / (lo + 0.05)
}

// Text on a brand fill must reach at least 4.5:1 (WCAG AA, normal text).
const MIN_CONTRAST = 4.5

const brandColors: Array<[name: string, hex: string]> = [
  ['amber (Tailwind amber-500)', '#F59E0B'],
  ['orange (Tailwind orange-500)', '#F97316'],
  ['green (Tailwind green-500)', '#22C55E'],
  // Controls: these already work and must keep working.
  ['Basar petrol accent', BASAR_ACCENT],
  ['white', '#FFFFFF'],
]

describe('onBrandTextColor', () => {
  it.each(brandColors)('text on %s (%s) has at least 4.5:1 contrast', (_name, hex) => {
    const text = onBrandTextColor(hex)
    expect(contrast(text, hex)).toBeGreaterThanOrEqual(MIN_CONTRAST)
  })
})

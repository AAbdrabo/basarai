import { defineConfig } from 'vitest/config'

// Next.js keeps JSX as-is ("jsx": "preserve" in tsconfig); Vitest must compile it itself.
export default defineConfig({
  oxc: { jsx: { runtime: 'automatic' } },
  test: { include: ['**/*.test.ts', '**/*.test.tsx'], exclude: ['node_modules/**', '.next/**'] },
})

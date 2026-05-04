import { defineConfig, externalizeDepsPlugin } from 'electron-vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { resolve } from 'path'
import { fileURLToPath } from 'url'
import { existsSync } from 'fs'

const root = fileURLToPath(new URL('.', import.meta.url))
const rendererSrc = resolve(root, 'src/renderer')

// Resolve @/* to src/renderer/* with extension probing
const rollupAlias = {
  name: 'renderer-alias',
  resolveId(source: string, importer?: string, options?: { isEntry?: boolean }) {
    if (!source.startsWith('@/')) return null
    const rel = source.slice(2)
    const base = resolve(rendererSrc, rel)
    for (const ext of ['', '.tsx', '.ts', '.jsx', '.js', '/index.tsx', '/index.ts']) {
      if (existsSync(base + ext)) return base + ext
    }
    return null
  },
}

export default defineConfig({
  main: {
    plugins: [externalizeDepsPlugin()],
    build: { outDir: 'out/main' },
  },
  preload: {
    plugins: [externalizeDepsPlugin()],
    build: { outDir: 'out/preload' },
  },
  renderer: {
    plugins: [react(), tailwindcss()],
    server: { port: 5173 },
    build: {
      outDir: 'out/renderer',
      rollupOptions: {
        plugins: [rollupAlias],
      },
    },
  },
})

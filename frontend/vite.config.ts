import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
    watch: {
      ignored: [
        '**/venv/**',
        '**/backend/**',
        '**/data/**',
        '**/reports/**',
        '**/vector_store/**',
        '**/.git/**',
        '**/node_modules/**',
      ],
    },
  },
  build: {
    outDir: 'dist',
    sourcemap: true,
  },
})

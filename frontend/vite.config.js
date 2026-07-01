import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// The backend runs on :8000 by default. In dev we proxy /api to it so the
// frontend can use relative URLs (no CORS juggling). Override the target with
// VITE_PROXY_TARGET if the backend runs elsewhere.
const target = process.env.VITE_PROXY_TARGET || 'http://localhost:8000'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': { target, changeOrigin: true },
    },
  },
})

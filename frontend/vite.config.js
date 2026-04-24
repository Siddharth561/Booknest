import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      // Proxy API calls to Django during development
      // Strip the /store prefix before forwarding so Django sees /api/... not /store/api/...
      '/store': {
        target: 'http://localhost:8000',
        rewrite: (path) => path.replace(/^\/store/, ''),
      },
      '/auth': {
        target: 'http://localhost:8000',
      },
      '/media': {
        target: 'http://localhost:8000',
      },
    },
  },
})

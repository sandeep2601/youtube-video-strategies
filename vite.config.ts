import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  // ENGINE_URL points the dashboard at an engine on another port or computer
  const engine = loadEnv(mode, '.', 'ENGINE_').ENGINE_URL ?? 'http://127.0.0.1:8010'
  return {
    plugins: [react()],
    server: {
      proxy: { '/api': engine },
      watch: { ignored: ['**/engine/**'] },
    },
    preview: { proxy: { '/api': engine } },
  }
})

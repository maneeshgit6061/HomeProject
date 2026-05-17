import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// The app is served from https://maneeshonline.com/reservation/
// so all built asset URLs must be prefixed with /reservation/.
export default defineConfig({
  plugins: [react()],
  base: '/reservation/',
  build: {
    outDir: 'dist',
    sourcemap: true,
    target: 'es2020',
  },
  server: {
    port: 5173,
    proxy: {
      // Local dev: proxy /reservation/api/* to the FastAPI dev server.
      '/reservation/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/reservation/, ''),
      },
    },
  },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './src/test/setup.js',
  },
});

import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

// npm run dev: the page on http://127.0.0.1:5173 with hot reload; /api goes to python3 -m app on 8765.
// npm run build: writes ../static, which python3 -m app serves. Commit ../static with your change.
export default defineConfig({
  plugins: [react()],
  build: { outDir: "../static", emptyOutDir: true, sourcemap: false },
  server: { host: "127.0.0.1", port: 5173, proxy: { "/api": { target: "http://127.0.0.1:8765", changeOrigin: true } } },
  test: { environment: "jsdom", globals: true },
});

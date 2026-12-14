/// <reference types="vitest/config" />
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// La page construite va dans ui/web/ : FastAPI la sert à la racine (http://127.0.0.1:8000/).
// En développement (npm run dev), les appels à l'API sont relayés vers uvicorn sur le port 8000.
const API = "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  base: "./",
  build: { outDir: "../ui/web", emptyOutDir: true, chunkSizeWarningLimit: 900 },
  server: {
    port: 5173,
    proxy: Object.fromEntries(
      ["/health", "/reseau", "/prevision", "/plan", "/scenario", "/agent", "/v1"].map((r) => [r, API]),
    ),
  },
  test: { environment: "node" },
});

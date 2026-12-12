import { defineConfig } from "vite";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL(".", import.meta.url));

// Backend API URL. Override with VITE_API_TARGET if your backend runs elsewhere.
const API_TARGET = process.env.VITE_API_TARGET || "http://localhost:4000";

export default defineConfig({
  server: {
    port: 5173,
    open: "/index.html", // auto-open the home page in the browser
    // Forward any /api/* request to the separate backend server.
    proxy: {
      "/api": { target: API_TARGET, changeOrigin: true },
    },
  },
  build: {
    // Multi-page app: list every HTML page so the build includes them all.
    rollupOptions: {
      input: {
        main: resolve(root, "index.html"),
        login: resolve(root, "login.html"),
        register: resolve(root, "register.html"),
        adminLogin: resolve(root, "admin-login.html"),
        admin: resolve(root, "admin.html"),
      },
    },
  },
});

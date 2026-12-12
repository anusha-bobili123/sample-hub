// API base URL.
// - Dev: leave VITE_API_BASE empty -> relative "/api/..." goes through the Vite proxy.
// - Production (Vercel): set VITE_API_BASE to your Render backend URL,
//   e.g. https://sample-hub-api.onrender.com
export const API_BASE = import.meta.env.VITE_API_BASE || "";

// Build a full API URL from a path like "/api/catalog".
export const apiUrl = (path) => `${API_BASE}${path}`;

// Shared logic for the login and register pages.
import { apiUrl } from "./config.js";

function showMsg(text, type) {
  const el = document.getElementById("msg");
  el.textContent = text;
  el.className = "msg " + type;
}

function goAfterAuth() {
  const dest = sessionStorage.getItem("sh_redirect") || "index.html";
  sessionStorage.removeItem("sh_redirect");
  window.location.href = dest;
}

export function initAuthPage(mode) {
  // If already signed in, no need to be here.
  if (localStorage.getItem("sh_token")) {
    goAfterAuth();
    return;
  }

  const form = document.getElementById(mode === "login" ? "loginForm" : "registerForm");
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const body = { email, password };
    if (mode === "register") body.name = document.getElementById("name").value.trim();

    const endpoint = mode === "login" ? "/api/login" : "/api/register";
    try {
      const res = await fetch(apiUrl(endpoint), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const data = await res.json();
      if (!res.ok) {
        const msg = typeof data.detail === "string" ? data.detail : "Something went wrong.";
        showMsg(msg, "error");
        return;
      }
      localStorage.setItem("sh_token", data.token);
      showMsg("Success! Redirecting…", "success");
      setTimeout(goAfterAuth, 600);
    } catch {
      showMsg("Could not reach the server. Is the backend running?", "error");
    }
  });
}

// Auto-init based on which form is present on the page.
if (document.getElementById("loginForm")) initAuthPage("login");
else if (document.getElementById("registerForm")) initAuthPage("register");

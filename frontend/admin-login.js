import { apiUrl } from "./config.js";

if (localStorage.getItem("sh_token") && localStorage.getItem("sh_is_admin") === "1") {
  window.location.href = "admin.html";
}

document.getElementById("adminForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const msg = document.getElementById("msg");
  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;
  try {
    const res = await fetch(apiUrl("/api/login"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    const data = await res.json();
    if (!res.ok) { msg.className = "msg error"; msg.textContent = (typeof data.detail === "string" && data.detail) || "Login failed."; return; }
    if (!data.user.isAdmin) { msg.className = "msg error"; msg.textContent = "This account is not an administrator."; return; }
    localStorage.setItem("sh_token", data.token);
    localStorage.setItem("sh_is_admin", "1");
    window.location.href = "admin.html";
  } catch {
    msg.className = "msg error"; msg.textContent = "Could not reach the server.";
  }
});

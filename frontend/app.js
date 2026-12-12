// Dynamic home page: catalog comes from the backend, claims update live.
import { apiUrl } from "./config.js";

const token = () => localStorage.getItem("sh_token");

function cardHtml(item) {
  const out = item.remaining <= 0;
  return `
    <div class="card" data-item="${item.id}">
      <div class="thumb">${item.icon}
        <span class="badge">${out ? "Out of stock" : item.remaining + " Remaining"}</span>
      </div>
      <div class="body">
        <div class="title">${item.title}</div>
        <button class="btn claim-btn" data-id="${item.id}" data-title="${item.title}" ${out ? "disabled" : ""}>
          ${out ? "Sold out" : "Claim Now"}
        </button>
      </div>
    </div>`;
}

function sectionHtml(section) {
  return `
    <section id="${section.key}">
      <div class="section-head">
        <h3>${section.icon} ${section.label}</h3>
      </div>
      <div class="grid">${section.items.map(cardHtml).join("")}</div>
    </section>`;
}

// --- Load catalog from backend ---
async function loadCatalog() {
  const main = document.getElementById("sections");
  try {
    const res = await fetch(apiUrl("/api/catalog"));
    const { sections } = await res.json();

    main.innerHTML = sections.map(sectionHtml).join("");

    // Sidebar category links
    document.getElementById("sideCats").innerHTML = sections
      .map((s) => `<li><a href="#${s.key}">${s.icon} ${s.label}</a></li>`)
      .join("");
  } catch {
    main.innerHTML = `<p class="loading">Couldn't reach the server. Is the backend running?</p>`;
  }
}

// --- Header login state ---
async function refreshAuthArea() {
  const area = document.getElementById("authArea");
  if (!token()) {
    area.innerHTML = `<a href="login.html" class="btn-login">Log in</a>`;
    return;
  }
  try {
    const res = await fetch(apiUrl("/api/me"), { headers: { Authorization: `Bearer ${token()}` } });
    if (!res.ok) throw new Error();
    const { user } = await res.json();
    area.innerHTML = `<span>Hi, ${user.name}</span>
      <a href="#" id="logout" class="btn-login">Log out</a>`;
    document.getElementById("logout").onclick = (e) => {
      e.preventDefault();
      localStorage.removeItem("sh_token");
      refreshAuthArea();
    };
  } catch {
    localStorage.removeItem("sh_token");
    area.innerHTML = `<a href="login.html" class="btn-login">Log in</a>`;
  }
}

// --- Claim handling (event delegation on the sections container) ---
document.getElementById("sections").addEventListener("click", async (e) => {
  const btn = e.target.closest(".btn");
  if (!btn || btn.disabled) return;

  if (!token()) {
    sessionStorage.setItem("sh_redirect", "index.html");
    window.location.href = "login.html";
    return;
  }

  btn.disabled = true;
  btn.textContent = "Claiming…";
  const res = await fetch(apiUrl("/api/claim"), {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token()}` },
    body: JSON.stringify({ itemId: btn.dataset.id, itemTitle: btn.dataset.title }),
  });
  const data = await res.json().catch(() => ({}));
  const card = btn.closest(".card");
  const badge = card.querySelector(".badge");

  if (res.ok) {
    btn.textContent = "Claimed ✓";
    if (typeof data.remaining === "number")
      badge.textContent = data.remaining + " Remaining";
  } else if (res.status === 409) {
    // already claimed
    btn.textContent = "Already claimed";
  } else {
    btn.textContent = (typeof data.detail === "string" && data.detail) || "Try again";
    btn.disabled = false;
  }
});

// Mark items this signed-in user has already claimed (so reloads stay accurate).
async function markClaimed() {
  if (!token()) return;
  try {
    const res = await fetch(apiUrl("/api/claims"), { headers: { Authorization: `Bearer ${token()}` } });
    if (!res.ok) return;
    const { claims } = await res.json();
    const claimedIds = new Set(claims.map((c) => c.itemId));
    document.querySelectorAll(".claim-btn").forEach((btn) => {
      if (claimedIds.has(btn.dataset.id)) {
        btn.textContent = "Claimed ✓";
        btn.disabled = true;
      }
    });
  } catch {
    /* ignore */
  }
}

// Load everything, then reflect what the user already claimed.
(async () => {
  await refreshAuthArea();
  await loadCatalog();
  await markClaimed();
})();

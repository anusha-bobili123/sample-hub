import { apiUrl } from "./config.js";

const token = localStorage.getItem("sh_token");

// Not signed in as admin -> go to admin login.
if (!token || localStorage.getItem("sh_is_admin") !== "1") {
  window.location.href = "admin-login.html";
}

document.getElementById("logout").onclick = (e) => {
  e.preventDefault();
  localStorage.removeItem("sh_token");
  localStorage.removeItem("sh_is_admin");
  window.location.href = "admin-login.html";
};

function fmt(ts) {
  if (!ts) return "—";
  const d = new Date(ts);
  return d.toLocaleString();
}

function esc(s) {
  return String(s ?? "").replace(/[&<>"]/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])
  );
}

const authHeaders = { Authorization: `Bearer ${token}`, "Content-Type": "application/json" };
let CATEGORIES = [];

function catLabel(key) {
  return (CATEGORIES.find((c) => c.key === key) || {}).label || key;
}

// --- Manage samples ---
async function loadItems() {
  const res = await fetch(apiUrl("/api/admin/items"), { headers: { Authorization: `Bearer ${token}` } });
  if (!res.ok) return;
  const data = await res.json();
  CATEGORIES = data.categories;

  // category dropdown for the add form
  const sel = document.getElementById("newCategory");
  if (!sel.options.length) {
    sel.innerHTML = CATEGORIES.map((c) => `<option value="${c.key}">${esc(c.label)}</option>`).join("");
  }

  const tbody = document.querySelector("#itemsTable tbody");
  tbody.innerHTML = data.items.length
    ? data.items.map((it) => `
        <tr data-id="${esc(it.id)}">
          <td>${esc(it.icon || "")}</td>
          <td><input class="cell" data-field="title" value="${esc(it.title)}" /></td>
          <td>
            <select class="cell" data-field="category">
              ${CATEGORIES.map((c) => `<option value="${c.key}" ${c.key === it.category ? "selected" : ""}>${esc(c.label)}</option>`).join("")}
            </select>
          </td>
          <td><input class="cell cell-num" data-field="remaining" type="number" min="0" value="${it.remaining}" /></td>
          <td class="row-actions">
            <button class="mini save" data-id="${esc(it.id)}">Save</button>
            <button class="mini del" data-id="${esc(it.id)}">Delete</button>
          </td>
        </tr>`
      ).join("")
    : `<tr><td colspan="5" class="empty">No samples yet. Add one above.</td></tr>`;
}

function itemMsg(text, type) {
  const el = document.getElementById("itemMsg");
  el.textContent = text;
  el.className = "msg " + type;
  if (text) setTimeout(() => { el.className = "msg"; el.textContent = ""; }, 2500);
}

// Add a sample
document.getElementById("addForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const body = {
    title: document.getElementById("newTitle").value.trim(),
    category: document.getElementById("newCategory").value,
    remaining: Number(document.getElementById("newRemaining").value),
    icon: document.getElementById("newIcon").value.trim() || "🎁",
  };
  const res = await fetch(apiUrl("/api/admin/items"), { method: "POST", headers: authHeaders, body: JSON.stringify(body) });
  const data = await res.json().catch(() => ({}));
  if (res.ok) {
    document.getElementById("newTitle").value = "";
    itemMsg("Sample added.", "success");
    loadItems();
  } else {
    itemMsg(data.detail || "Could not add.", "error");
  }
});

// Save / delete (event delegation)
document.querySelector("#itemsTable tbody").addEventListener("click", async (e) => {
  const id = e.target.dataset.id;
  if (!id) return;
  const row = e.target.closest("tr");

  if (e.target.classList.contains("save")) {
    const body = {};
    row.querySelectorAll(".cell").forEach((inp) => {
      body[inp.dataset.field] = inp.dataset.field === "remaining" ? Number(inp.value) : inp.value;
    });
    const res = await fetch(apiUrl(`/api/admin/items/${encodeURIComponent(id)}`), { method: "PATCH", headers: authHeaders, body: JSON.stringify(body) });
    const data = await res.json().catch(() => ({}));
    itemMsg(res.ok ? "Saved." : (data.detail || "Save failed."), res.ok ? "success" : "error");
    if (res.ok) loadItems();
  }

  if (e.target.classList.contains("del")) {
    if (!confirm("Delete this sample? This cannot be undone.")) return;
    const res = await fetch(apiUrl(`/api/admin/items/${encodeURIComponent(id)}`), { method: "DELETE", headers: { Authorization: `Bearer ${token}` } });
    itemMsg(res.ok ? "Deleted." : "Delete failed.", res.ok ? "success" : "error");
    if (res.ok) loadItems();
  }
});

async function load() {
  const res = await fetch(apiUrl("/api/admin/overview"), {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (res.status === 401 || res.status === 403) {
    localStorage.removeItem("sh_token");
    localStorage.removeItem("sh_is_admin");
    window.location.href = "admin-login.html";
    return;
  }

  const data = await res.json();

  // Stats cards
  document.getElementById("stats").innerHTML = `
    <div class="stat"><div class="num">${data.stats.customers}</div><div class="lbl">Customers</div></div>
    <div class="stat"><div class="num">${data.stats.claims}</div><div class="lbl">Total claims</div></div>
    <div class="stat"><div class="num">${data.stats.interested}</div><div class="lbl">Interested (claimed ≥1)</div></div>`;

  // Activity table
  const act = document.querySelector("#activityTable tbody");
  act.innerHTML = data.activity.length
    ? data.activity.map((a) => `
        <tr><td>${esc(a.name)}</td><td>${esc(a.email)}</td><td>${esc(a.item)}</td><td>${fmt(a.at)}</td></tr>`
      ).join("")
    : `<tr><td colspan="4" class="empty">No claims yet.</td></tr>`;

  // Customers table
  const cust = document.querySelector("#customersTable tbody");
  cust.innerHTML = data.customers.length
    ? data.customers.map((c) => `
        <tr>
          <td>${esc(c.name)}</td>
          <td>${esc(c.email)}</td>
          <td>${fmt(c.joinedAt)}</td>
          <td>${c.claimCount}</td>
          <td>${c.claims.map((x) => esc(x.item)).join(", ") || "—"}</td>
        </tr>`
      ).join("")
    : `<tr><td colspan="5" class="empty">No customers yet.</td></tr>`;
}

loadItems();
load();

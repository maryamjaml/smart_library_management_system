/**
 * Shared API client, JWT Auth state, Toast notifications, and UI helpers.
 */

const Auth = {
  getToken() {
    return localStorage.getItem("sl_token");
  },
  getUser() {
    try {
      return JSON.parse(localStorage.getItem("sl_user") || "null");
    } catch {
      return null;
    }
  },
  setSession(token, user) {
    localStorage.setItem("sl_token", token);
    localStorage.setItem("sl_user", JSON.stringify(user));
  },
  clear() {
    localStorage.removeItem("sl_token");
    localStorage.removeItem("sl_user");
  },
  isAdmin() {
    const u = this.getUser();
    return u && u.role === "admin";
  },
  requireLogin() {
    if (!this.getToken()) {
      window.location.href = "/login";
      return false;
    }
    return true;
  },
};

async function apiRequest(url, options = {}) {
  const token = Auth.getToken();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const response = await fetch(url, { ...options, headers });
  const data = await response.json().catch(() => ({}));

  if (response.status === 401 && !url.includes("/api/auth/login") && !url.includes("/api/auth/register")) {
    Auth.clear();
    window.location.href = "/login";
    throw new Error("Session expired. Please log in again.");
  }

  if (!response.ok) {
    throw new Error(data.error || `Request failed (${response.status})`);
  }

  return data;
}

function showToast(message, type = "success") {
  const container = document.getElementById("toastContainer");
  if (!container) return;

  const colors = {
    success: "bg-success text-white",
    danger: "bg-danger text-white",
    warning: "bg-warning text-dark",
    info: "bg-primary text-white",
  };
  const toastEl = document.createElement("div");
  toastEl.className = `toast align-items-center ${colors[type] || colors.info} border-0 show mb-2`;
  toastEl.setAttribute("role", "alert");
  toastEl.innerHTML = `
    <div class="d-flex">
      <div class="toast-body fw-medium">${escapeHtml(message)}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" onclick="this.closest('.toast').remove()"></button>
    </div>
  `;
  container.appendChild(toastEl);
  setTimeout(() => toastEl.remove(), 4200);
}

function escapeHtml(str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function availabilityBadge(book) {
  if (book.available_copies <= 0) {
    return `<span class="badge badge-unavailable rounded-pill px-2 py-1">Unavailable (0/${book.total_copies})</span>`;
  }
  if (book.available_copies <= 2) {
    return `<span class="badge badge-low rounded-pill px-2 py-1">Low Stock (${book.available_copies}/${book.total_copies})</span>`;
  }
  return `<span class="badge badge-available rounded-pill px-2 py-1">Available (${book.available_copies}/${book.total_copies})</span>`;
}

function formatDate(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
}

function formatDateTime(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
}

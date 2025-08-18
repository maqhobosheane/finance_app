import { getUserId } from "./session";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const FALLBACK_USER_ID = import.meta.env.VITE_USER_ID || ""; // still works for demo

async function api(path, options = {}) {
  const uid = getUserId() ?? FALLBACK_USER_ID;
  const res = await fetch(`${API}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(uid ? { "X-User-Id": uid } : {}),
      ...(options.headers || {}),
    },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`${res.status} ${res.statusText} - ${text}`);
  }
  return res.json();
}

// ---- public calls (no user header needed)
export const createUser = (payload) =>
  fetch(`${API}/users/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  }).then(async (r) => {
    if (!r.ok) throw new Error(`${r.status} ${r.statusText} - ${await r.text()}`);
    return r.json();
  });

// ---- authed calls (use user id header)
export const getTips = () => api("/tips/today");
export const getWeekInsights = () => api("/insights/week");
export const listCategories = () => api("/categories");
export const addTransaction = (payload) =>
  api("/transactions", { method: "POST", body: JSON.stringify(payload) });
export const createCategory = (payload) =>
  api("/categories", { method: "POST", body: JSON.stringify(payload) });
export const updateCategory = (id, payload) =>
  api(`/categories/${id}`, { method: "PATCH", body: JSON.stringify(payload) });
export const getCategoriesWithSpend = () => api("/categories/with-spend"); // if you added that endpoint later


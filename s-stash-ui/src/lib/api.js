const API = import.meta.env.VITE_API_URL;
const USER_ID = import.meta.env.VITE_USER_ID;

async function api(path, options = {}) {
  const res = await fetch(`${API}${path}`, {
    headers: {
      "Content-Type": "application/json",
      "X-User-Id": USER_ID,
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

export const getTips = () => api("/tips/today");
export const getWeekInsights = () => api("/insights/week");
export const listCategories = () => api("/categories");
export const addTransaction = (payload) =>
  api("/transactions", { method: "POST", body: JSON.stringify(payload) });

export const createCategory = (payload) =>
api("/categories", { method: "POST", body: JSON.stringify(payload) });

export const updateCategory = (id, payload) =>
api(`/categories/${id}`, { method: "PATCH", body: JSON.stringify(payload) });

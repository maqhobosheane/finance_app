const KEY = "sstash_user_id";

export function getUserId() {
  const v = localStorage.getItem(KEY);
  return v ? Number(v) : null;
}
export function setUserId(id) {
  localStorage.setItem(KEY, String(id));
}
export function clearUserId() {
  localStorage.removeItem(KEY);
}

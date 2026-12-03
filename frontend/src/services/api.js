import axios from "axios";
// الإنتاج: الواجهة والخادم من نفس الأصل فنستخدم مسارات نسبية (VITE_API_URL فارغ). التطوير المحلي: http://localhost:8000
export const API = import.meta.env.VITE_API_URL ?? (import.meta.env.DEV ? "http://localhost:8000" : "");
const http = axios.create({ baseURL: API, timeout: 180000 });
// رمز الجلسة يُحفظ في المتصفح ويُرسل مع كل طلب (Authorization: Bearer)
const TK = "ml_token";
export const getToken = () => { try { return localStorage.getItem(TK) || ""; } catch { return ""; } };
export const setToken = (t) => { try { t ? localStorage.setItem(TK, t) : localStorage.removeItem(TK); } catch { /* التخزين غير متاح */ } };
// جلسة منتهية أو رمز غير صالح أثناء الاستخدام: نمسح الرمز ونُعلم التطبيق ليعيد المستخدم لصفحة الدخول
http.interceptors.response.use((r) => r, (e) => {
  if (e.response?.status === 401 && getToken() && !e.config?.url?.includes("/api/auth/login")) { setToken(""); window.dispatchEvent(new Event("ml-logout")); }
  return Promise.reject(e);
});
http.interceptors.request.use((c) => { const t = getToken(); if (t) c.headers.Authorization = `Bearer ${t}`; return c; });
// الصور تأتي من الخادم نفسه (/api/medicine/<id>/image) بعد أن فحصها؛ لا نحمّل صورًا من مواقع خارجية أبدًا
export const imgSrc = (u) => (u ? (u.startsWith("/") ? API + u : "") : "");
export const errCode = (e) => !e.response ? "network" : typeof e.response.data?.detail === "string" ? e.response.data.detail : e.response.status === 422 ? "invalid" : "generic";
export const searchMedicine = (q) => http.post("/api/medicine/search", q).then((r) => r.data);
export const explainMedicine = (id, lang) => http.post("/api/medicine/explain", { id, lang }).then((r) => r.data);
export const sendContact = (b) => http.post("/api/contact", b).then((r) => r.data);
export const askMedicine = (id, question, lang) => http.post("/api/medicine/ask", { id, question, lang }).then((r) => r.data);
export const similarMedicines = (id) => http.get(`/api/medicine/${encodeURIComponent(id)}/similar`).then((r) => r.data);
export const registerUser = (b) => http.post("/api/auth/register", b).then((r) => r.data);
export const loginUser = (b) => http.post("/api/auth/login", b).then((r) => r.data);
export const logoutUser = () => http.post("/api/auth/logout").then((r) => r.data);
export const fetchMe = () => http.get("/api/auth/me").then((r) => r.data);
export const fetchHistory = () => http.get("/api/history").then((r) => r.data);
export const deleteHistoryItem = (id) => http.delete(`/api/history/${id}`).then((r) => r.data);
export const clearHistory = () => http.delete("/api/history").then((r) => r.data);

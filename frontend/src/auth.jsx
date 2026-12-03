import { createContext, useContext, useEffect, useState } from "react";
import { fetchMe, loginUser, registerUser, logoutUser, getToken, setToken } from "./services/api";
const Ctx = createContext();
export const useAuth = () => useContext(Ctx);
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(!getToken());   // بلا رمز محفوظ: لا داعي للانتظار
  useEffect(() => {
    if (!getToken()) return;
    fetchMe().then((r) => setUser(r.user)).catch((e) => { if (e.response?.status === 401) setToken(""); }).finally(() => setReady(true));
  }, []);
  useEffect(() => { const f = () => setUser(null); window.addEventListener("ml-logout", f); return () => window.removeEventListener("ml-logout", f); }, []);
  const accept = (r) => { setToken(r.token); setUser(r.user); return r.user; };
  const login = (b) => loginUser(b).then(accept);
  const register = (b) => registerUser(b).then(accept);
  const logout = async () => { try { await logoutUser(); } catch { /* نخرج محليًا في كل الأحوال */ } setToken(""); setUser(null); };
  return <Ctx.Provider value={{ user, ready, login, register, logout }}>{children}</Ctx.Provider>;
}

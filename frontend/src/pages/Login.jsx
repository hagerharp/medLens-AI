import { useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { errCode } from "../services/api";
import { useAuth } from "../auth.jsx";
import Icon from "../components/Icon.jsx";
import { useI18n } from "../i18n.jsx";
// صفحة واحدة لتسجيل الدخول وإنشاء الحساب (mode = "login" | "register")
export default function Login({ mode = "login" }) {
  const { t, te } = useI18n(); const { user, login, register } = useAuth(); const nav = useNavigate(); const loc = useLocation();
  const [f, setF] = useState({ name: "", email: "", password: "" }); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false); const [show, setShow] = useState(false);
  const reg = mode === "register"; const back = loc.state?.from || "/";
  if (user) return <Navigate to={back} replace />;
  const on = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const submit = async (e) => {
    e.preventDefault(); setErr(""); setBusy(true);
    try { await (reg ? register({ name: f.name.trim(), email: f.email.trim(), password: f.password }) : login({ email: f.email.trim(), password: f.password })); nav(back, { replace: true }); }
    catch (er) { setErr(te(errCode(er))); }
    setBusy(false);
  };
  return (<div className="container narrow page"><h1>{t(reg ? "a_reg_t" : "a_login_t")}</h1><p className="muted">{t(reg ? "a_reg_s" : "a_login_s")}</p>
    <form className="panel auth-form" onSubmit={submit}>
      {reg && <input placeholder={t("a_name")} value={f.name} onChange={on("name")} maxLength={100} autoComplete="name" dir="auto" />}
      <input type="email" placeholder={t("c_email")} value={f.email} onChange={on("email")} required autoComplete="email" dir="auto" />
      <div className="pw"><input type={show ? "text" : "password"} placeholder={t("a_pass")} value={f.password} onChange={on("password")} required minLength={reg ? 8 : 1} maxLength={128} autoComplete={reg ? "new-password" : "current-password"} dir="ltr" />
        <button type="button" className="pw-eye" onClick={() => setShow(!show)} aria-label={t(show ? "a_hide" : "a_show")} title={t(show ? "a_hide" : "a_show")}><Icon n={show ? "eyeoff" : "eye"} s={20} /></button></div>
      {reg && <small className="muted">{t("a_pass_hint")}</small>}
      <button className="btn" disabled={busy}>{busy ? t("a_wait") : t(reg ? "a_reg_btn" : "a_login_btn")}</button>
      {err && <p className="err" role="alert">{err}</p>}
      <p className="muted auth-alt">{reg && <>{t("a_have")} </>}<Link to={reg ? "/login" : "/register"} state={loc.state}>{t(reg ? "a_login_btn" : "a_reg_btn")}</Link></p>
    </form></div>);
}

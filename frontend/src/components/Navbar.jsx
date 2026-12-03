import { NavLink, Link } from "react-router-dom";
import { useI18n } from "../i18n.jsx";
import { useAuth } from "../auth.jsx";
import Icon from "./Icon.jsx";

// أول اسم فقط: من الاسم المسجَّل، وإن لم يوجد فمن بداية الإيميل
export const firstName = (u) => {
  const n = (u?.name || "").trim().split(/\s+/)[0];
  return n || (u?.email || "").split("@")[0].split(/[._\-+0-9]/)[0] || "";
};

export default function Navbar() {
  const { t, theme, toggleLang, toggleTheme } = useI18n(); const { user, logout } = useAuth();
  const fn = user ? firstName(user) : "";
  return (<><div className="topbar"><div className="container"><span><Icon n="shield" s={14} /> {t("top_l")}</span>{user && <Link to="/contact"><Icon n="mail" s={14} /> {t("top_r")}</Link>}</div></div>
    <header className="nav"><div className="container nav-in">
      <Link to="/" className="logo"><Icon n="pill" s={30} /><span>MedLens AI<small>{t("tag")}</small></span></Link>
      <nav className="nav-links">{user && <><NavLink to="/" end>{t("nav_home")}</NavLink><NavLink to="/about">{t("nav_about")}</NavLink>
        <NavLink to="/contact">{t("nav_contact")}</NavLink><NavLink to="/faq">{t("nav_faq")}</NavLink>
        <NavLink to="/history" className="hist-link"><Icon n="clock" s={16} /> {t("nav_history")}</NavLink></>}</nav>
      <div className="tools">
        {user ? <>
          <span className="greet" title={user.email}><span className="avatar" aria-hidden="true">{fn.charAt(0).toUpperCase()}</span>
            <span className="greet-t" dir="auto">{t("greet", { name: fn })}</span></span>
          <button className="icon-btn" onClick={logout} title={t("nav_logout")} aria-label={t("nav_logout")}><Icon n="logout" s={18} /></button>
        </> : <><Link to="/login" className="chip">{t("nav_login")}</Link><Link to="/register" className="chip solid">{t("a_reg_btn")}</Link></>}
        <button className="icon-btn" onClick={toggleLang} aria-label="Language" title="Language"><Icon n="globe" s={18} /><span className="lang-t">{t("lang_btn")}</span></button>
        <button className="icon-btn" onClick={toggleTheme} title={theme === "dark" ? t("th_light") : t("th_dark")} aria-label={theme === "dark" ? t("th_light") : t("th_dark")}>
          <Icon n={theme === "dark" ? "sun" : "moon"} s={18} /></button></div></div></header></>);
}

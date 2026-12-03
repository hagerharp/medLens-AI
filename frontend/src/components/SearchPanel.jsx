import { useEffect, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { searchMedicine, errCode } from "../services/api";
import { useI18n } from "../i18n.jsx";
import MedCard from "./MedCard.jsx";
import Icon from "./Icon.jsx";
const empty = { name: "", active_ingredient: "", strength: "", dosage_form: "" };
export default function SearchPanel() {
  const { t, te } = useI18n(); const nav = useNavigate(); const loc = useLocation();
  // تبويبان: name (اسم تجاري) | ingredient (مادة فعالة)
  const [tab, setTab] = useState("name"); const [form, setForm] = useState(empty);
  const [phase, setPhase] = useState(""); const [err, setErr] = useState("");
  const [res, setRes] = useState(null); const [provs, setProvs] = useState([]);
  const [ingQuery, setIngQuery] = useState("");
  const link = (m) => `/results?id=${encodeURIComponent(m.id)}`;
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });
  const run = async (payload) => {
    setErr(""); setPhase("search"); setRes(null);
    try { const r = await searchMedicine(payload); setProvs(r.providers);
      if (!r.matches.length && !r.reference.length) return nav("/no-match", { state: { providers: r.providers } });
      setRes(r); }
    catch (er) { setErr(te(errCode(er))); setProvs(er.response?.data?.providers || []); }
    setPhase("");
  };
  const search = (e) => {
    e.preventDefault();
    run(tab === "ingredient"
      ? { name: "", active_ingredient: ingQuery.trim(), strength: "", dosage_form: "", search_type: "ingredient" }
      : { ...form, search_type: "brand" });
  };
  // إعادة بحث من صفحة السجل: تعبئة الحقل وتشغيل البحث مباشرة
  useEffect(() => {
    const s = loc.state; if (!s?.q) return;
    if (s.type === "ingredient") { setTab("ingredient"); setIngQuery(s.q); run({ name: "", active_ingredient: s.q, strength: "", dosage_form: "", search_type: "ingredient" }); }
    else { setTab("name"); setForm({ ...empty, name: s.q }); run({ ...empty, name: s.q, search_type: "brand" }); }
  }, [loc.state?.run]);
  const busy = phase !== "";
  const tabs = [["name", "search"], ["ingredient", "pill"]];
  return (<div className="panel search"><div className="tabs" role="tablist">
      {tabs.map(([k, ic]) => <button key={k} role="tab" aria-selected={tab === k} onClick={() => { setTab(k); setErr(""); setRes(null); }}><Icon n={ic} s={20} /> {t("tab_" + k)}</button>)}</div>
    {/* تبويب البحث بالمادة الفعالة */}
    {tab === "ingredient" && <form onSubmit={search}>
      <p className="muted">{t("u_inghint")}</p>
      <input className="big" placeholder={t("f_ing")} value={ingQuery} onChange={(e) => setIngQuery(e.target.value)} dir="auto" />
      <button className="btn lg" disabled={busy || !ingQuery.trim()}><Icon n="pill" s={18} /> {phase === "search" ? t("u_going") : t("u_go")}</button>
    </form>}
    {/* تبويب البحث بالاسم */}
    {tab === "name" && <form onSubmit={search}>
      <p className="muted">{t("u_namehint")}</p>
      <input className="big" placeholder={t("f_name")} value={form.name} onChange={set("name")} dir="auto" />
      <details><summary>{t("u_adv")}</summary>
        <input placeholder={t("f_ing")} value={form.active_ingredient} onChange={set("active_ingredient")} dir="auto" />
        <div className="two"><input placeholder={t("f_str")} value={form.strength} onChange={set("strength")} dir="auto" />
          <input placeholder={t("f_form")} value={form.dosage_form} onChange={set("dosage_form")} dir="auto" /></div></details>
      <button className="btn lg" disabled={busy || (!form.name && !form.active_ingredient)}><Icon n="search" s={18} /> {phase === "search" ? t("u_going") : t("u_go")}</button>
    </form>}
    {err && <p className="err">{err}</p>}
    {res && <section aria-live="polite">
      {res.brand && <p className="note">{t("u_brand", { a: res.brand.name_ar, e: res.brand.name_en, i: res.brand.ingredients.join(", ") })}</p>}
      {res.matches.length > 0 ? <><h2>{t("u_choose")}</h2>{res.matches.map((m) => <MedCard key={m.id} m={m} to={link(m)} />)}</> : <p className="warn"><Icon n="alert" s={18} /> {t("u_noprod")}</p>}
      {res.reference.length > 0 && <><h2>{t("u_ref_h")}</h2><p className="muted">{t("u_ref_p")}</p>{res.reference.map((m) => <MedCard key={m.id} m={m} to={link(m)} />)}</>}</section>}
  </div>);
}

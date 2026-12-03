import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { fetchHistory, deleteHistoryItem, clearHistory, errCode } from "../services/api";
import { useAuth } from "../auth.jsx";
import { useI18n } from "../i18n.jsx";
import Icon from "../components/Icon.jsx";

// created_at من SQLite بتوقيت UTC بلا منطقة زمنية، نضيف Z ليُعرض بتوقيت المتصفح
const parse = (s) => { const d = new Date(String(s).replace(" ", "T") + "Z"); return isNaN(d) ? null : d; };
const dayKey = (d) => d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate();

export default function History() {
  const { t, te, lang } = useI18n(); const { user } = useAuth(); const nav = useNavigate();
  const [data, setData] = useState(null); const [err, setErr] = useState(""); const [tab, setTab] = useState("searches");
  useEffect(() => { if (user) fetchHistory().then(setData).catch((e) => setErr(te(errCode(e)))); }, [user]);
  const loc = lang === "ar" ? "ar-EG" : "en-GB";
  const time = (d) => d ? d.toLocaleTimeString(loc, { hour: "numeric", minute: "2-digit" }) : "";
  const label = (d) => {
    if (!d) return t("h_earlier");
    const now = new Date(), y = new Date(); y.setDate(now.getDate() - 1);
    if (dayKey(d) === dayKey(now)) return t("h_today");
    if (dayKey(d) === dayKey(y)) return t("h_yesterday");
    return d.toLocaleDateString(loc, { dateStyle: "medium" });
  };
  const open = (h) => h.kind === "view" ? nav(`/results?id=${encodeURIComponent(h.product_id)}`) : nav("/upload", { state: { q: h.query, type: h.search_type, run: Date.now() } });
  const del = async (id) => { try { await deleteHistoryItem(id); setData({ searches: data.searches.filter((x) => x.id !== id), views: data.views.filter((x) => x.id !== id) }); } catch (e) { setErr(te(errCode(e))); } };
  const clear = async () => { if (!window.confirm(t("h_confirm"))) return; try { await clearHistory(); setData({ searches: [], views: [] }); } catch (e) { setErr(te(errCode(e))); } };

  const items = data ? data[tab] : null;
  // تجميع العناصر حسب اليوم مع الحفاظ على الترتيب القادم من السيرفر
  const groups = [];
  (items || []).forEach((h) => {
    const d = parse(h.created_at), l = label(d), last = groups[groups.length - 1];
    if (last && last.l === l) last.rows.push({ h, d }); else groups.push({ l, rows: [{ h, d }] });
  });
  const total = data ? data.searches.length + data.views.length : 0;

  return (<div className="container narrow page hist-page">
    <div className="hist-head"><span className="hist-badge"><Icon n="clock" s={26} /></span>
      <div><h1>{t("h_t")}</h1><p className="muted">{t("h_s")}</p></div></div>
    <div className="tabs" role="tablist">{[["searches", "search", "h_tab_s"], ["views", "pill", "h_tab_v"]].map(([k, ic, l]) =>
      <button key={k} role="tab" aria-selected={tab === k} onClick={() => setTab(k)}><Icon n={ic} s={20} /> {t(l)}{data ? <em className="count">{data[k].length}</em> : null}</button>)}</div>
    {err && <p className="err" role="alert">{err}</p>}
    {!data && !err && <p className="muted">{t("r_loading")}</p>}
    {items && !items.length && <div className="panel center hist-empty"><span className="hist-badge big"><Icon n={tab === "views" ? "pill" : "search"} s={34} /></span>
      <p className="muted">{t(tab === "views" ? "h_empty_v" : "h_empty")}</p><Link to="/upload" className="btn">{t("home_cta")}</Link></div>}
    {groups.map((g) => <section key={g.l} className="hist-group"><h3 className="hist-day">{g.l}</h3>
      <div className="hist-list">{g.rows.map(({ h, d }) => {
        const isView = h.kind === "view", ing = h.search_type === "ingredient";
        return (<div className="hist-card" key={h.id}>
          <button className="hist-main" onClick={() => open(h)} title={t(isView ? "h_open" : "h_again")}>
            <span className={"hist-ico" + (isView ? " v" : ing ? " i" : "")}><Icon n={isView || ing ? "pill" : "search"} s={20} /></span>
            <span className="hist-txt" dir="auto"><b>{h.query}</b>
              <small className="muted">{!isView && <><span className="hist-pill">{t(ing ? "tab_ingredient" : "tab_name")}</span><span>{t("h_results", { n: h.results_count })}</span><span aria-hidden="true">·</span></>}<span>{time(d)}</span></small></span>
            <span className="hist-go" aria-hidden="true"><Icon n="chev" s={18} /></span></button>
          <button className="icon-btn hist-del" onClick={() => del(h.id)} aria-label={t("h_del")} title={t("h_del")}><Icon n="trash" s={16} /></button></div>);
      })}</div></section>)}
    {total > 0 && <div className="row start"><button className="btn sec danger-btn" onClick={clear}><Icon n="trash" s={16} /> {t("h_clear")}</button></div>}
  </div>);
}

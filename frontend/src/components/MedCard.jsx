import { Link, useNavigate } from "react-router-dom";
import { useI18n } from "../i18n.jsx";
import MedImage from "./MedImage.jsx";
import Icon from "./Icon.jsx";
// نفس المكوّن يُستخدم في نتائج البحث (بالصورة والبحث بالاسم) وفي رأس صفحة التفاصيل
export default function MedCard({ m, status, to, big, full }) {
  const { t, lang } = useI18n(); const nav = useNavigate(); const na = t("unavailable"); const st = status || m.status;
  const title = lang === "ar" && m.name_ar ? m.name_ar : m.name; const sub = lang === "ar" && m.name_ar ? m.name : m.name_ar;
  const desc = (lang === "ar" && m.description_ar) || m.description;
  const rows = [["m_ing", m.ingredients?.join(", ")], ["m_str", m.strengths?.join(", ")], ["m_form", m.forms?.join(", ")], ["m_maker", m.manufacturer]];
  const body = (<><MedImage src={m.image_url} alt={m.name} big={big} /><div className="med-body">
    <h3 dir="auto">{to ? <Link to={to} className="med-link">{title}</Link> : title}</h3>{sub && <small className="muted" dir="auto">{sub}</small>}
    <div className="tags">{st && <span className={"tag " + st}>{t("tg_" + st)}</span>}{m.market === "us" && <span className="tag us">{t("tg_us")}</span>}{m.ingredient_hint && <span className="tag uncertain">{t("tg_hint")}</span>}</div>
    {m.conflict && <p className="warn">{t("conflict_note")}</p>}
    <p className="desc" dir="auto">{desc ? <>{desc}{m.description_level === "ingredient" && <small className="muted"> ({t("desc_ing")})</small>}</> : <span className="muted">{t("desc_none")}</span>}</p>
    <dl>{rows.map(([k, v]) => <div key={k}><dt>{t(k)}</dt><dd dir="auto">{v || na}</dd></div>)}
      <div><dt>{t("m_src")}</dt><dd>{m.source_url ? <a href={m.source_url} target="_blank" rel="noreferrer" onClick={(e) => e.stopPropagation()}>{m.source_label} <Icon n="ext" s={13} /></a> : m.source_label}</dd></div></dl>
    {to && <Link to={to} className="btn sm more">{t("view_details")}</Link>}</div></>);
  return <div className={"med" + (to ? " click" : "") + (full ? " full" : "")} onClick={to ? () => nav(to) : undefined}>{body}</div>;
}

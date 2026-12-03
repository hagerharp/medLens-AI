import { useEffect, useState } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { explainMedicine, similarMedicines, errCode } from "../services/api";
import { useI18n } from "../i18n.jsx";
import MedCard from "../components/MedCard.jsx";
import AskBox from "../components/AskBox.jsx";
import Icon from "../components/Icon.jsx";

const SEC = [
  ["uses", "r_uses"],
  ["how_it_works", "r_how"],
  ["administration_food", "r_admin_food"],
  ["common_side_effects", "r_common"],
  ["serious_warnings", "r_serious", "danger"],
  ["contraindications", "r_contra"],
  ["interactions", "r_inter"],
  ["cautions", "r_caution"],
  ["precautions", "r_prec"],
  ["pregnancy_breastfeeding", "r_preg"],
];

export default function Results() {
  const { t, te, lang } = useI18n();
  const [p] = useSearchParams();
  const nav = useNavigate();
  const id = p.get("id");
  const [d, setD] = useState(null);
  const [err, setErr] = useState("");
  const [open, setOpen] = useState("uses");
  const [similar, setSimilar] = useState([]);

  useEffect(() => {
    if (!id) return nav("/upload");
    setD(null); setErr(""); setSimilar([]);
    explainMedicine(id, lang).then(setD).catch((e) => setErr(errCode(e)));
    // جلب الأدوية المشابهة بشكل مستقل (لا تؤثر أخطاؤها على الصفحة الرئيسية)
    similarMedicines(id).then((r) => setSimilar(r.similar || [])).catch(() => {});
  }, [id, lang]);

  if (err) return (
    <div className="container narrow page center">
      <p className="err">{te(err)}</p>
      <button className="btn" onClick={() => nav("/upload")}>{t("retry")}</button>
    </div>
  );
  if (!d) return <div className="container narrow page center"><p className="muted">{t("r_loading")}</p></div>;

  const x = d.explanation;
  const st = d.product.status || "uncertain";
  const lv = d.label?.product_level;

  return (
    <div className="container narrow page">
      <h1>{t({ confirmed: "r_ok", ingredient: "r_ing", uncertain: "r_unc", reference: "r_ref" }[st])}</h1>
      {st === "uncertain" && <p className="warn"><Icon n="alert" s={18} /> {t("r_warn")}</p>}
      {d.product.market === "us" && <p className="warn"><Icon n="alert" s={18} /> {t("r_usnote")}</p>}

      <MedCard m={d.product} status={st} big full />

      {d.label && !lv && <p className="note">{t("r_ingnote")}</p>}
      {d.label && lv && d.label.ingredient_level && <p className="note">{t("r_mixnote")}</p>}
      {!d.label && <p className="note">{t("r_nolabel")}</p>}
      {d.ai_error && <p className="err">{te(d.ai_error)}</p>}

      {x && <>
        {x.summary && <div className="panel"><h3>{t("r_sum")}</h3><p>{x.summary}</p></div>}
        {SEC.map(([k, l, c]) => (
          <div className={"acc " + (c || "")} key={k}>
            <button onClick={() => setOpen(open === k ? "" : k)} aria-expanded={open === k}>
              <span>{t(l)}</span><Icon n={open === k ? "minus" : "plus"} s={16} />
            </button>
            {open === k && (
              x[k]?.length
                ? <ul>{x[k].map((s, j) => <li key={j}>{s}</li>)}</ul>
                : <p className="muted">{t("r_none")}</p>
            )}
          </div>
        ))}
        {x.dropped > 0 && <p className="muted">{t("r_dropped", { n: x.dropped })}</p>}
      </>}

      {/* أدوية مشابهة (نفس المادة الفعالة) */}
      {similar.length > 0 && (
        <div className="panel">
          <h3>{t("r_similar")}</h3>
          <p className="muted">{t("r_similar_note")}</p>
          <div className="similar-grid">
            {similar.map((m) => (
              <MedCard key={m.id} m={m} to={`/results?id=${encodeURIComponent(m.id)}`} />
            ))}
          </div>
        </div>
      )}

      <AskBox id={id} medicineName={d.product.name} />

      <div className="panel"><h3>{t("r_sources")}</h3><ul className="src">
        {d.product.source_url && (
          <li><a href={d.product.source_url} target="_blank" rel="noreferrer">
            {t("r_prod")}: {d.product.source_label} <Icon n="ext" s={13} />
          </a></li>
        )}
        {d.label?.sources.map((s) => (
          <li key={s.url}>
            <a href={s.url} target="_blank" rel="noreferrer">{s.label} <Icon n="ext" s={13} /></a>
            {s.date && <small className="muted"> — {t(s.level === "product" ? "lv_product" : "lv_ing")}{s.date ? " — " + t("r_date", { d: s.date }) : ""}</small>}
          </li>
        ))}
      </ul></div>
      <p className="disclaimer">{t("r_disc")}</p>
    </div>
  );
}

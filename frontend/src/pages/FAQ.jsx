import { useState } from "react";
import { useI18n } from "../i18n.jsx";
import Icon from "../components/Icon.jsx";
export default function FAQ() {
  const { t } = useI18n(); const [open, setOpen] = useState(1);
  return (<div className="container narrow page"><h1>{t("faq_t")}</h1>
    {[1, 2, 3, 4, 5].map((i) => <div className="acc" key={i}><button onClick={() => setOpen(open === i ? 0 : i)} aria-expanded={open === i}>
      <span>{t("q" + i)}</span><Icon n={open === i ? "minus" : "plus"} s={16} /></button>{open === i && <p>{t("a" + i)}</p>}</div>)}</div>);
}

import { useI18n } from "../i18n.jsx";
export default function About() {
  const { t } = useI18n();
  return (<div className="container narrow page"><h1>{t("a_t")}</h1><p>{t("a_p1")}</p><p>{t("a_p2")}</p><p className="note">{t("home_note")}</p>
    <h2>{t("a_flow")}</h2><ol className="steps panel">{[1, 2, 3, 4, 5].map((i) => <li key={i}><span>{t("s" + i)}</span></li>)}</ol></div>);
}

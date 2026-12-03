import { Link } from "react-router-dom";
import { useI18n } from "../i18n.jsx";
import SearchPanel from "../components/SearchPanel.jsx";
import Icon from "../components/Icon.jsx";
export default function Home() {
  const { t } = useI18n();
  return (<>
    <section className="hero"><div className="container"><div className="hero-text"><h1>MedLens AI</h1><h2>{t("home_t2")}</h2><p>{t("home_s2")}</p></div>
      <SearchPanel /></div></section>
    <div className="container"><div className="features">{[["shield", 1], ["bolt", 2], ["pill", 3], ["lock", 4]].map(([ic, i]) =>
      <div key={i}><Icon n={ic} s={34} /><span><b>{t(`ft${i}t`)}</b><small>{t(`ft${i}d`)}</small></span></div>)}</div>
      <section className="why"><div className="why-img" role="img" aria-label="" /><div><h2>{t("why_t")}</h2><p>{t("why_p")}</p><Link to="/about" className="btn">{t("why_more")}</Link></div></section>
      <p className="note">{t("home_note")}</p></div></>);
}

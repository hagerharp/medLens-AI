import { Link, useLocation } from "react-router-dom";
import { useI18n } from "../i18n.jsx";
import Icon from "../components/Icon.jsx";
export default function Notice({ kind }) {
  const { t } = useI18n(); const { state } = useLocation(); const nm = kind === "nomatch";
  return (<div className="container narrow page center"><div className="big-ico"><Icon n="alert" s={44} /></div>
    <h1>{nm ? t("n_t") : t("e_t")}</h1><p className="muted">{nm ? t("n_b") : t("e_b")}</p>
    <div className="row"><Link className="btn sec" to="/">  {t("home_back")}</Link><Link className="btn" to="/upload">{t("retry")}</Link></div></div>);
}

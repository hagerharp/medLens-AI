import { Link } from "react-router-dom";
import { useI18n } from "../i18n.jsx";
export default function Footer() {
  const { t } = useI18n();
  return (<footer><div className="container"><div className="flinks"><Link to="/">{t("nav_home")}</Link><Link to="/about">{t("nav_about")}</Link><Link to="/contact">{t("nav_contact")}</Link></div><p>{t("foot")}</p></div></footer>);
}

import { useEffect, useState } from "react";
import { useI18n } from "../i18n.jsx";
import { imgSrc } from "../services/api";
import Icon from "./Icon.jsx";
// حالات: لا صورة موثّقة (placeholder صريح) | جارٍ التحميل (هيكل رمادي) | تعذّر التحميل (نفس الـ placeholder). لا تُعرض أي صورة بديلة أو عشوائية أبدًا.
export default function MedImage({ src, alt, big }) {
  const { t } = useI18n(); const url = imgSrc(src); const [st, setSt] = useState(url ? "loading" : "none");
  useEffect(() => { setSt(url ? "loading" : "none"); }, [url]);
  const cls = "img" + (big ? " big" : "");
  if (st === "none" || st === "bad") return <div className={cls + " ph"} role="img" aria-label={t("no_image")}><Icon n="pill" s={30} /><small>{t("no_image")}</small></div>;
  return <div className={cls + (st === "loading" ? " loading" : "")}><img src={url} alt={alt} decoding="async" onLoad={() => setSt("ok")} onError={() => setSt("bad")} style={{ opacity: st === "ok" ? 1 : 0 }} /></div>;
}

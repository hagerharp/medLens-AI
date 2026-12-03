import { useState } from "react";
import { sendContact, errCode } from "../services/api";
import { useI18n } from "../i18n.jsx";
export default function Contact() {
  const { t, te } = useI18n();
  const [f, setF] = useState({ name: "", email: "", message: "" }); const [st, setSt] = useState(null); const [busy, setBusy] = useState(false);
  const on = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const submit = async (e) => { e.preventDefault(); setBusy(true); setSt(null);
    try { await sendContact(f); setSt({ ok: true, m: t("c_ok") }); setF({ name: "", email: "", message: "" }); }
    catch (er) { setSt({ ok: false, m: te(errCode(er)) }); }
    setBusy(false); };
  return (<div className="container narrow page"><h1>{t("c_t")}</h1><p className="muted">{t("c_s")}</p>
    <form className="panel" onSubmit={submit}>
      <input placeholder={t("c_name")} value={f.name} onChange={on("name")} required minLength={2} dir="auto" />
      <input type="email" placeholder={t("c_email")} value={f.email} onChange={on("email")} required dir="auto" />
      <textarea rows="5" placeholder={t("c_msg")} value={f.message} onChange={on("message")} required minLength={5} dir="auto" />
      <button className="btn" disabled={busy}>{busy ? t("c_sending") : t("c_send")}</button>
      {st && <p className={st.ok ? "ok" : "err"}>{st.m}</p>}</form></div>);
}

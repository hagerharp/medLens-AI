import { useState, useEffect, useRef } from "react";
import { askMedicine, errCode } from "../services/api";
import { useI18n } from "../i18n.jsx";

// أسئلة سريعة شائعة (يمكن الضغط عليها مباشرة)
const QUICK_AR = [
  "بيستخدم في إيه؟",
  "آخده إمتى؟",
  "قبل الأكل ولا بعده؟",
  "إيه أعراضه الجانبية؟",
  "مين مينفعش يستخدمه؟",
  "هل يسبب النعاس؟",
];
const QUICK_EN = [
  "What is it used for?",
  "When should I take it?",
  "Before or after food?",
  "What are the side effects?",
  "Who should not use it?",
  "Does it cause drowsiness?",
];

export default function AskBox({ id, medicineName }) {
  const { t, te, lang } = useI18n();
  const [q, setQ] = useState("");
  const [busy, setBusy] = useState(false);
  const [log, setLog] = useState([]);
  const bottomRef = useRef(null);

  // reset chat when medicine changes
  useEffect(() => { setLog([]); setQ(""); }, [id]);

  // scroll to bottom after each new message
  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [log]);

  const send = async (question) => {
    const text = (question ?? q).trim();
    if (text.length < 3 || busy) return;
    setBusy(true); setQ("");
    try {
      const r = await askMedicine(id, text, lang);
      setLog((l) => [...l, { q: text, a: r.answer }]);
    } catch (er) {
      setLog((l) => [...l, { q: text, err: te(errCode(er)) }]);
    }
    setBusy(false);
  };

  const onSubmit = (e) => { e.preventDefault(); send(); };
  const quickList = lang === "ar" ? QUICK_AR : QUICK_EN;

  return (
    <div className="panel ask-box">
      <h3>{t("ask_t")}</h3>
      {medicineName && <p className="ask-context">{lang === "ar" ? `الأسئلة عن: ${medicineName}` : `Questions about: ${medicineName}`}</p>}
      <p className="muted">{t("ask_hint")}</p>

      {/* أسئلة سريعة */}
      <div className="chips">
        {quickList.map((chip) => (
          <button key={chip} type="button" className="chip" onClick={() => send(chip)} disabled={busy}>
            {chip}
          </button>
        ))}
      </div>

      {/* سجل المحادثة */}
      {log.length > 0 && (
        <div className="ask-log">
          {log.map((m, i) => (
            <div className="ask-item" key={i}>
              <b dir="auto" className="ask-q">{m.q}</b>
              {m.err
                ? <p className="err">{m.err}</p>
                : m.a && m.a.length > 0
                  ? <div className="ask-a">
                      {m.a.map((item, j) => (
                        <div key={j} className="ask-answer-item">
                          <p>{typeof item === "string" ? item : item.t}</p>
                          {typeof item === "object" && item.q && (
                            <blockquote className="ask-quote">{item.q}</blockquote>
                          )}
                        </div>
                      ))}
                    </div>
                  : <p className="muted">{t("ask_none")}</p>}
            </div>
          ))}
          <div ref={bottomRef} />
        </div>
      )}

      {/* حقل الإدخال */}
      <form className="ask" onSubmit={onSubmit}>
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder={t("ask_ph")}
          maxLength={300}
          dir="auto"
          disabled={busy}
        />
        <button className="btn" disabled={busy || q.trim().length < 3}>
          {busy ? t("ask_going") : t("ask_go")}
        </button>
      </form>
    </div>
  );
}

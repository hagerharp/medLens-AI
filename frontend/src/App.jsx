import { Routes, Route, Navigate, Outlet, useLocation } from "react-router-dom";
import Navbar from "./components/Navbar.jsx";
import Footer from "./components/Footer.jsx";
import Home from "./pages/Home.jsx";
import Upload from "./pages/Upload.jsx";
import Results from "./pages/Results.jsx";
import About from "./pages/About.jsx";
import Contact from "./pages/Contact.jsx";
import FAQ from "./pages/FAQ.jsx";
import Notice from "./pages/Notice.jsx";
import Login from "./pages/Login.jsx";
import History from "./pages/History.jsx";
import { useAuth } from "./auth.jsx";
import { useI18n } from "./i18n.jsx";
// كل صفحات الموقع خلف تسجيل الدخول؛ الزائر يُحوَّل لـ /login ثم يعود للصفحة التي طلبها
function RequireAuth() {
  const { user, ready } = useAuth(); const { t } = useI18n(); const loc = useLocation();
  if (!ready) return <div className="container narrow page center"><p className="muted">{t("r_loading")}</p></div>;
  if (!user) return <Navigate to="/login" state={{ from: loc.pathname + loc.search }} replace />;
  return <Outlet />;
}
export default function App() {
  return (<><Navbar /><main>
    <Routes>
      <Route path="/login" element={<Login />} /><Route path="/register" element={<Login mode="register" />} />
      <Route element={<RequireAuth />}>
        <Route path="/" element={<Home />} /><Route path="/upload" element={<Upload />} />
        <Route path="/results" element={<Results />} /><Route path="/about" element={<About />} />
        <Route path="/faq" element={<FAQ />} /><Route path="/contact" element={<Contact />} /><Route path="/history" element={<History />} />
        <Route path="/no-match" element={<Notice kind="nomatch" />} />
        <Route path="*" element={<Notice kind="error" />} />
      </Route>
    </Routes></main><Footer /></>);
}

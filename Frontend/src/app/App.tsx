import {
  BrowserRouter,
  Routes,
  Route,
  useLocation,
  Navigate,
} from "react-router-dom";
import { AppSidebar } from "./components/AppSidebar";
import { Overview } from "./pages/Overview";
import { Upload } from "./pages/Upload";
import { Repository } from "./pages/Repository";
import { Matching } from "./pages/Matching";
import { Comparison } from "./pages/Comparison";
import { LoginPage } from "./pages/LoginPage";

function AppShell() {
  const location = useLocation();
  const isAuth = location.pathname === "/auth";

  return (
    <div className="dark flex h-screen bg-[#020617] text-slate-100">
      {!isAuth && <AppSidebar />}

      <main className="flex-1 overflow-y-auto bg-gradient-to-br from-slate-950 via-slate-950 to-slate-900">
        <Routes>
          {/* LOGIN (no sidebar when path === /auth) */}
          <Route path="/auth" element={<LoginPage />} />

          {/* APP PAGES (shown when path != /auth) */}
          {!isAuth && (
            <>
              <Route path="/overview" element={<Overview />} />
              <Route path="/upload" element={<Upload />} />
              <Route path="/repository" element={<Repository />} />
              <Route path="/matching" element={<Matching />} />
              <Route path="/comparison" element={<Comparison />} />
            </>
          )}

          {/* ROOT should always go to login FIRST */}
          <Route path="/" element={<Navigate to="/auth" replace />} />

          {/* any unknown route -> login */}
          <Route path="*" element={<Navigate to="/auth" replace />} />
        </Routes>
      </main>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppShell />
    </BrowserRouter>
  );
}

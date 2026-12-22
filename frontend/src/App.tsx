import { useLayoutEffect, type ReactNode } from "react";
import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import { useAuth } from "./contexts/AuthContext";
import { AppShell } from "./components/AppShell";
import { LandingPage } from "./pages/LandingPage";
import { LoginPage } from "./pages/LoginPage";
import { CommandCenterPage } from "./pages/CommandCenterPage";
import { CasesPage } from "./pages/CasesPage";
import { WorkspacePage } from "./pages/WorkspacePage";
import { CustomerChatPage } from "./pages/CustomerChatPage";

function RequireOpsAuth({ children }: { children: ReactNode }) {
  const { token, identity } = useAuth();
  const location = useLocation();
  if (!token || !identity) {
    return (
      <Navigate
        to="/login"
        replace
        state={{ from: location.pathname }}
      />
    );
  }
  return children;
}

export function App() {
  const { pathname } = useLocation();
  const { identity } = useAuth();
  useLayoutEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [pathname]);
  return (
    <Routes>
      <Route index element={<LandingPage />} />
      <Route path="/login" element={identity ? <Navigate to="/console" replace /> : <LoginPage />} />
      <Route path="/chat" element={<CustomerChatPage />} />
      <Route path="/chat/:caseId" element={<CustomerChatPage />} />

      <Route
        element={
          <RequireOpsAuth>
            <AppShell />
          </RequireOpsAuth>
        }
      >
        <Route path="/console" element={<CommandCenterPage />} />
        <Route path="/cases" element={<CasesPage />} />
        <Route path="/workspace" element={<WorkspacePage />} />
        <Route path="/workspace/:caseId" element={<WorkspacePage />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

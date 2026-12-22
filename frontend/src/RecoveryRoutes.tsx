import { type ReactNode } from "react";
import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import { useAuth } from "./contexts/AuthContext";
import { AppShell } from "./components/AppShell";
import { MotionConfig } from "motion/react";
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

export default function RecoveryRoutes() {
  const { identity, restoring } = useAuth();
  if (restoring) return <p role="status" className="p-6">Opening RelayNDR…</p>;
  return (
    <MotionConfig reducedMotion="user">
      <Routes>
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
    </MotionConfig>
  );
}

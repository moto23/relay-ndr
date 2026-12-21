import type { ReactNode } from "react";
import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import { useAuth } from "./contexts/AuthContext";
import { AppShell } from "./components/AppShell";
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
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/chat" element={<CustomerChatPage />} />
      <Route path="/chat/:caseId" element={<CustomerChatPage />} />

      <Route
        element={
          <RequireOpsAuth>
            <AppShell />
          </RequireOpsAuth>
        }
      >
        <Route index element={<CommandCenterPage />} />
        <Route path="/cases" element={<CasesPage />} />
        <Route path="/workspace" element={<WorkspacePage />} />
        <Route path="/workspace/:caseId" element={<WorkspacePage />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

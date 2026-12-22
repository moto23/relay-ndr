import { lazy, Suspense, useLayoutEffect } from "react";
import { Route, Routes, useLocation } from "react-router-dom";
import { LandingPage } from "./pages/LandingPage";

const RecoveryRoutes = lazy(() => import("./RecoveryRoutes"));

export function App() {
  const { pathname } = useLocation();
  useLayoutEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [pathname]);
  return (
    <Routes>
      <Route index element={<LandingPage />} />
      <Route path="*" element={
        <Suspense fallback={<p role="status" className="p-6">Opening RelayNDR…</p>}>
          <RecoveryRoutes />
        </Suspense>
      } />
    </Routes>
  );
}

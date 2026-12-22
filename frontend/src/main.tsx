import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AuthProvider } from "./contexts/AuthContext";
import { ApiError } from "./lib/api";
import { App } from "./App";
import "./index.css";

// Font delivery must not block the first render or depend on inline handlers.
const fonts = document.querySelector<HTMLLinkElement>("#relay-fonts");
if (fonts) {
  if (fonts.sheet) fonts.media = "all";
  else fonts.addEventListener("load", () => { fonts.media = "all"; }, { once: true });
}

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 10_000,
      refetchOnWindowFocus: false,
      retry: (failureCount, error) => {
        if (
          error instanceof ApiError &&
          [401, 403, 404, 409, 422, 503].includes(error.status)
        ) {
          return false;
        }
        return failureCount < 1;
      },
    },
  },
});

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BrowserRouter>
          <App />
        </BrowserRouter>
      </AuthProvider>
    </QueryClientProvider>
  </StrictMode>,
);

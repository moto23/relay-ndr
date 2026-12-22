import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { useQueryClient } from "@tanstack/react-query";
import { ApiError, endReviewer, fetchIdentity, postReviewerSession } from "../lib/api";
import type { Identity } from "../types/api";

/**
 * Only the public reviewer uses a separate HttpOnly cookie and a non-secret selector.
 * Operations and customer tokens are stored strictly in React state (memory only).
 * They are never persisted to localStorage, sessionStorage, cookies, URLs, or logs.
 */
interface AuthContextValue {
  token: string | null;
  identity: Identity | null;
  reviewer: boolean;
  restoring: boolean;
  signIn: (token: string, expiresAt?: string) => Promise<Identity>;
  signOut: () => Promise<boolean>;
  setDemoFlag: (demo: boolean) => void;
  getCustomerToken: (caseId: string) => string | null;
  setCustomerToken: (caseId: string, token: string) => void;
  clearCustomerToken: (caseId: string) => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();
  const [token, setToken] = useState<string | null>(null);
  const [identity, setIdentity] = useState<Identity | null>(null);
  const [expiresAt, setExpiresAt] = useState<string | null>(null);
  const reviewer = expiresAt !== null;
  const [restoring, setRestoring] = useState(true);
  const [logoutFailed, setLogoutFailed] = useState(false);
  const [customerTokens, setCustomerTokens] = useState<Record<string, string>>(
    {},
  );

  const signIn = useCallback(
    async (rawToken: string, expiresAt?: string) => {
      const cleaned = rawToken.trim();
      const verified = await fetchIdentity(cleaned);
      queryClient.clear();
      setCustomerTokens({});
      setToken(cleaned);
      setIdentity(verified);
      setExpiresAt(expiresAt ?? null);
      return verified;
    },
    [queryClient],
  );

  useEffect(() => {
    let current = true;
    async function restore() {
      try {
        const session = await postReviewerSession("resume");
        if (current) await signIn(session.access_token, session.expires_at);
      } catch {
        // No valid reviewer cookie. Never create a replacement on refresh.
      } finally {
        if (current) setRestoring(false);
      }
    }
    void restore();
    return () => { current = false; };
  }, [signIn]);

  const clear = useCallback(() => {
    setLogoutFailed(false);
    setToken(null);
    setIdentity(null);
    setExpiresAt(null);
    setCustomerTokens({});
    queryClient.clear();
  }, [queryClient]);

  const signOut = useCallback(async () => {
    if (reviewer && token) {
      try {
        await endReviewer(token);
      } catch (error) {
        if (!(error instanceof ApiError && error.status === 401)) {
          setLogoutFailed(true);
          return false;
        }
      }
      if ("BroadcastChannel" in window) {
        const channel = new BroadcastChannel("relay-review");
        channel.postMessage(token);
        channel.close();
      }
    }
    clear();
    return true;
  }, [clear, reviewer, token]);

  useEffect(() => {
    if (!expiresAt) return;
    const channel = "BroadcastChannel" in window ? new BroadcastChannel("relay-review") : null;
    if (channel) channel.onmessage = event => { if (event.data === token) clear(); };
    const restored = (event: PageTransitionEvent) => {
      if (event.persisted) window.location.reload();
    };
    window.addEventListener("pageshow", restored);
    const timeout = window.setTimeout(
      clear,
      Math.max(0, Date.parse(expiresAt) - Date.now()),
    );
    return () => {
      window.clearTimeout(timeout);
      channel?.close();
      window.removeEventListener("pageshow", restored);
    };
  }, [expiresAt, clear, token]);

  const setDemoFlag = useCallback((demo: boolean) => {
    setIdentity((prev) => (prev && prev.demo !== demo ? { ...prev, demo } : prev));
  }, []);

  const getCustomerToken = useCallback(
    (caseId: string) => customerTokens[caseId] ?? null,
    [customerTokens],
  );

  const setCustomerToken = useCallback((caseId: string, accessToken: string) => {
    const cleaned = accessToken.trim();
    if (!cleaned) return;
    setCustomerTokens((prev) => ({ ...prev, [caseId]: cleaned }));
  }, []);

  const clearCustomerToken = useCallback((caseId: string) => {
    setCustomerTokens((prev) => {
      if (!(caseId in prev)) return prev;
      const next = { ...prev };
      delete next[caseId];
      return next;
    });
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      token,
      identity,
      reviewer,
      restoring,
      signIn,
      signOut,
      setDemoFlag,
      getCustomerToken,
      setCustomerToken,
      clearCustomerToken,
    }),
    [
      token,
      identity,
      reviewer,
      restoring,
      signIn,
      signOut,
      setDemoFlag,
      getCustomerToken,
      setCustomerToken,
      clearCustomerToken,
    ],
  );

  return (
    <AuthContext.Provider value={value}>
      {logoutFailed && <p role="alert" className="p-3">Sign out failed. Check your connection and try again.</p>}
      {children}
    </AuthContext.Provider>
  );
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return ctx;
}

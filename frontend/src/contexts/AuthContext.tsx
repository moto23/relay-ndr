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
import { fetchIdentity } from "../lib/api";
import type { Identity } from "../types/api";

/**
 * Operations and customer tokens are stored strictly in React state (memory only).
 * They are never persisted to localStorage, sessionStorage, cookies, URLs, or logs.
 */
interface AuthContextValue {
  token: string | null;
  identity: Identity | null;
  reviewer: boolean;
  signIn: (token: string, expiresAt?: string) => Promise<Identity>;
  signOut: () => void;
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

  const signOut = useCallback(() => {
    setToken(null);
    setIdentity(null);
    setExpiresAt(null);
    setCustomerTokens({});
    queryClient.clear();
  }, [queryClient]);

  useEffect(() => {
    if (!expiresAt) return;
    const timeout = window.setTimeout(
      signOut,
      Math.max(0, Date.parse(expiresAt) - Date.now()),
    );
    return () => window.clearTimeout(timeout);
  }, [expiresAt, signOut]);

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
      signIn,
      signOut,
      setDemoFlag,
      getCustomerToken,
      setCustomerToken,
      clearCustomerToken,
    ],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return ctx;
}

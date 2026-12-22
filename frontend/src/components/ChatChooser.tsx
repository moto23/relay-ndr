import { shipmentName } from "../lib/status";
import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowLeft, MessageCircle } from "lucide-react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useAuth } from "../contexts/AuthContext";
import { fetchCases, postCustomerAccess } from "../lib/api";
import { formatReason } from "../lib/status";
import { Button } from "./ui/Button";
import { ModeBadge } from "./ui/ModeBadge";
import { ErrorBanner } from "./ui/ErrorBanner";
import { StatusBadge } from "./ui/StatusBadge";

export function ChatChooser() {
  const {
    identity,
    token,
    reviewer,
    setCustomerToken,
    getCustomerToken,
    signOut,
  } = useAuth();
  const [offset, setOffset] = useState(0);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState<unknown>(null);
  const pending = useRef(false);
  const active = useRef(false);
  useEffect(() => {
    active.current = true;
    return () => {
      active.current = false;
    };
  }, []);
  const client = useQueryClient();
  const navigate = useNavigate();
  const cases = useQuery({
    queryKey: ["cases", "choose", offset],
    queryFn: ({ signal }) => fetchCases(token!, { limit: 20, offset }, signal),
    enabled: identity?.role === "operator",
  });
  async function open(id: string) {
    if (pending.current || !token || identity?.role !== "operator") return;
    if (getCustomerToken(id)) return navigate("/chat/" + id);
    if (
      !reviewer &&
      !window.confirm(
        "Opening chat replaces this shipment’s existing customer access. Continue?",
      )
    )
      return;
    pending.current = true;
    setBusy(id);
    setError(null);
    try {
      const result = await postCustomerAccess(token, id);
      if (!active.current) return;
      client.removeQueries({ queryKey: ["chat", id] });
      setCustomerToken(id, result.access_token);
      navigate("/chat/" + id);
    } catch (e) {
      setError(e);
    } finally {
      pending.current = false;
      setBusy("");
    }
  }
  return (
    <main className="mx-auto max-w-2xl px-5 py-12">
      <div className="mb-10 flex justify-between">
        <Link to="/console" className="flex items-center gap-2 text-sm">
          <ArrowLeft size={15} />
          Return to console
        </Link>
        <ModeBadge demo={!!identity?.demo} />
      </div>
      <h1 className="mb-3 text-3xl font-semibold tracking-tight">
        Customer chat
      </h1>
      {identity?.role !== "operator" ? (
        <p>
          Only operators can open customer conversations.{" "}
          <Link className="underline" to="/cases">
            View cases
          </Link>
        </p>
      ) : (
        <>
          <p className="mb-6 text-ink-secondary">
            Choose a shipment to open its conversation. You can return to the same investigation from chat.
          </p>
          {cases.error || error ? (
            <ErrorBanner
              error={cases.error ?? error}
              onSignOut={signOut}
              onRetry={() => {
                setError(null);
                void cases.refetch();
              }}
            />
          ) : null}
          {cases.isLoading && <p role="status">Loading shipments…</p>}
          {cases.data?.total === 0 && <p>No shipments available.</p>}
          {cases.data?.items.map((item) => (
            <button
              key={item.id}
              type="button"
              disabled={!!busy || item.status === "stopped"}
              onClick={() => void open(item.id)}
              className="mb-2 flex w-full items-center gap-3 rounded-xl border border-border-subtle bg-surface p-4 text-left hover:bg-surface-elevated disabled:opacity-60"
            >
              <MessageCircle size={18} className="shrink-0 text-accent" />
              <span className="min-w-0 flex-1 break-words font-medium">
                {shipmentName(item.awb, reviewer)}
                <span className="block text-sm font-normal text-ink-secondary">
                  {formatReason(item.reason)}
                </span>
              </span>
              {busy === item.id ? (
                "Opening…"
              ) : (
                <StatusBadge status={item.status} />
              )}
            </button>
          ))}
          {cases.data && cases.data.total > 20 && (
            <div className="flex justify-between">
              <Button disabled={!offset} onClick={() => setOffset(offset - 20)}>
                Previous
              </Button>
              <Button
                disabled={offset + 20 >= cases.data.total}
                onClick={() => setOffset(offset + 20)}
              >
                Next
              </Button>
            </div>
          )}
        </>
      )}
    </main>
  );
}

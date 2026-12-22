import { ChatChooser } from "../components/ChatChooser";
import { VoiceControls } from "../components/VoiceControls";
import {
  useCallback,
  useEffect,
  useRef,
  useState,
  type FormEvent,
  type KeyboardEvent,
} from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import {
  AlertCircle,
  AlertTriangle,
  ArrowLeft,
  Ban,
  CheckCheck,
  CheckCircle2,
  Clock,
  Eye,
  EyeOff,
  Headphones,
  KeyRound,
  Lock,
  LogOut,
  RefreshCw,
  RotateCcw,
  Send,
  ShieldAlert,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { ApiError, fetchCaseDetail, fetchChat, postChatMessage, postCustomerAccess } from "../lib/api";
import { shipmentName, formatReason } from "../lib/status";
import {
  createUuid,
  formatClock,
  isValidUuid,
  shortId,
} from "../lib/format";
import { BrandMark } from "../components/BrandMark";
import { Button } from "../components/ui/Button";
import { ErrorBanner } from "../components/ui/ErrorBanner";
import { ModeBadge } from "../components/ui/ModeBadge";
import { Skeleton } from "../components/ui/Skeleton";
import { StatusBadge } from "../components/ui/StatusBadge";

interface PendingMessage {
  key: string;
  text: string;
  sentAt: number;
  state: "sending" | "failed";
  error?: string;
}

const MAX_MESSAGE_LENGTH = 2000;

export function CustomerChatPage() {
  const { caseId: routeCaseId } = useParams<{ caseId: string }>();
  return <CustomerChatSession key={routeCaseId ?? ""} routeCaseId={routeCaseId} />;
}

function CustomerChatSession({ routeCaseId }: { routeCaseId?: string }) {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const reducedMotion = useReducedMotion();
  const {
    identity,
    token,
    reviewer,
    getCustomerToken,
    setCustomerToken,
    clearCustomerToken,
  } = useAuth();

  // Entry form state (used when no token is held in memory for this case).
  const [caseInput, setCaseInput] = useState(routeCaseId ?? "");
  const [tokenInput, setTokenInput] = useState("");
  const [showToken, setShowToken] = useState(false);
  const [entryError, setEntryError] = useState<string | null>(null);
  const [connecting, setConnecting] = useState(false);

  // Composer & pending send queue state.
  const [draft, setDraft] = useState("");
  const [pending, setPending] = useState<PendingMessage[]>([]);
  const [noReplyNotice, setNoReplyNotice] = useState<string | null>(null);

  const endRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
  }, []);

  useEffect(() => {
    if (routeCaseId) {
      setCaseInput(routeCaseId);
    }
  }, [routeCaseId]);

  const customerToken = routeCaseId ? getCustomerToken(routeCaseId) : null;
  // Recover only this reviewer's own case. The server rotates customer access.
  const restoreChat = useQuery({
    queryKey: ["review-chat-access", routeCaseId],
    queryFn: () => postCustomerAccess(token!, routeCaseId!),
    enabled: Boolean(reviewer && token && routeCaseId && !customerToken),
    staleTime: Infinity,
    gcTime: 0,
    retry: false,
  });
  useEffect(() => {
    if (reviewer && routeCaseId && !customerToken && restoreChat.data) {
      setCustomerToken(routeCaseId, restoreChat.data.access_token);
    }
  }, [reviewer, routeCaseId, customerToken, restoreChat.data, setCustomerToken]);

  const shipment = useQuery({
    queryKey: ["case", routeCaseId],
    queryFn: ({ signal }) => fetchCaseDetail(token!, routeCaseId!, signal),
    enabled: Boolean(reviewer && token && routeCaseId && customerToken),
  });

  const chatQuery = useQuery({
    queryKey: ["chat", routeCaseId],
    queryFn: ({ signal }) => fetchChat(customerToken!, routeCaseId!, signal),
    enabled: Boolean(routeCaseId && customerToken),
    refetchInterval: query => query.state.data?.status === "human" && !query.state.error ? 5000 : false,
    retry: (failureCount, error) => {
      if (error instanceof ApiError && [401, 403, 404].includes(error.status)) {
        return false;
      }
      return failureCount < 1;
    },
  });

  const chatData = chatQuery.data;
  const status = chatData?.status ?? "";
  const isStopped = status === "stopped";
  const isSending = pending.some((m) => m.state === "sending");

  useEffect(() => {
    if (!endRef.current) return;
    window.scrollTo({ top: document.documentElement.scrollHeight, behavior: reducedMotion ? "instant" : "smooth" });
  }, [chatData?.history.length, pending.length, reducedMotion]);

  const autoResizeTextarea = useCallback(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight + 2, 132)}px`;
  }, []);

  async function handleConnect(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setEntryError(null);

    const cleanedCase = caseInput.trim();
    const cleanedToken = tokenInput.trim();

    if (!cleanedCase || !isValidUuid(cleanedCase)) {
      setEntryError("Enter a valid case ID.");
      return;
    }
    if (!cleanedToken) {
      setEntryError("Paste your customer access token.");
      return;
    }

    setConnecting(true);
    try {
      const result = await fetchChat(cleanedToken, cleanedCase);
      setCustomerToken(cleanedCase, cleanedToken);
      queryClient.setQueryData(["chat", cleanedCase], result);
      setTokenInput("");
      setPending([]);
      setNoReplyNotice(null);
      navigate(`/chat/${cleanedCase}`, { replace: true });
    } catch (err) {
      if (err instanceof ApiError) {
        if (err.status === 404) {
          setEntryError(
            "Session unavailable. Check your case ID and use the latest access token.",
          );
        } else {
          setEntryError(`${err.detail} ${err.recovery}`);
        }
      } else {
        setEntryError("Unable to verify the chat session. Check your connection and try again.");
      }
    } finally {
      setConnecting(false);
    }
  }

  function handleDisconnect() {
    if (routeCaseId) {
      clearCustomerToken(routeCaseId);
      queryClient.removeQueries({ queryKey: ["chat", routeCaseId] });
    }
    setPending([]);
    setDraft("");
    setNoReplyNotice(null);
    setEntryError(null);
    navigate("/chat", { replace: true });
  }

  async function deliverMessage(message: PendingMessage) {
    if (!routeCaseId || !customerToken) return;
    setNoReplyNotice(null);

    try {
      const result = await postChatMessage(
        customerToken,
        routeCaseId,
        message.key,
        message.text,
      );
      if (identity) {
        void queryClient.invalidateQueries({ queryKey: ["case", routeCaseId] });
        void queryClient.invalidateQueries({ queryKey: ["cases"] });
        void queryClient.invalidateQueries({ queryKey: ["metrics"] });
      }
      await chatQuery.refetch();
      setPending((prev) => prev.filter((item) => item.key !== message.key));
      if (result.messages.length === 0) {
        setNoReplyNotice(
          result.status === "stopped"
            ? "Message received. Automated replies are suppressed after opt-out."
            : result.status === "human"
              ? "Message delivered to the operations team. Automated replies are paused during human review."
              : "Message delivered.",
        );
      }
    } catch (err) {
      const detail =
        err instanceof ApiError
          ? `${err.detail} ${err.recovery}`
          : "Message could not be sent. Retry to deliver with the same idempotency key.";
      setPending((prev) =>
        prev.map((item) =>
          item.key === message.key
            ? { ...item, state: "failed", error: detail }
            : item,
        ),
      );
    }
  }

  function submitDraft() {
    const text = draft.trim();
    if (!text || isStopped || isSending) return;
    if (text.length > MAX_MESSAGE_LENGTH) return;

    const item: PendingMessage = {
      key: createUuid(),
      text,
      sentAt: Date.now(),
      state: "sending",
    };
    setPending((prev) => [...prev, item]);
    setDraft("");
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
    void deliverMessage(item);
  }

  function handleComposerSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    submitDraft();
  }

  function handleComposerKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
      event.preventDefault();
      submitDraft();
    }
  }

  function retryMessage(key: string) {
    const target = pending.find((m) => m.key === key);
    if (!target) return;
    const retrying: PendingMessage = { ...target, state: "sending", error: undefined };
    setPending((prev) => prev.map((m) => (m.key === key ? retrying : m)));
    void deliverMessage(retrying);
  }

  function discardFailed(key: string) {
    setPending((prev) => prev.filter((m) => m.key !== key));
  }

  if (reviewer && routeCaseId && !customerToken && !restoreChat.isError) {
    return <p role="status" className="p-6">Restoring conversation…</p>;
  }
  if (identity && !customerToken) return <ChatChooser />;
  if (!routeCaseId || !customerToken) {
    return (
      <div className="entrance-lighting flex min-h-dvh flex-col justify-center px-4 py-10 sm:px-6">
        <div className="mx-auto w-full max-w-md">
          <div className="mb-6 flex items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <BrandMark size={32} />
              <div>
                <h1 className="text-lg font-semibold tracking-[-0.02em] text-ink-primary">
                  Delivery support chat
                </h1>
                <p className="text-xs text-ink-secondary">
                  Private shipment conversation
                </p>
              </div>
            </div>
            <Link
              to="/login"
              className="inline-flex items-center gap-1 text-xs font-medium text-ink-secondary hover:text-ink-primary"
            >
              <ArrowLeft className="h-3.5 w-3.5" strokeWidth={2} aria-hidden="true" />
              <span>Sign in</span>
            </Link>
          </div>

          <section className="rounded-[var(--radius-panel)] border border-border-default bg-surface p-6 shadow-[var(--shadow-surface)]">
            <p className="mb-4 text-sm leading-relaxed text-ink-secondary">
              Enter the details your delivery team shared with you.
            </p>

            {entryError ? (
              <div
                role="alert"
                className="mb-4 flex items-start gap-2.5 rounded-[var(--radius-card)] border border-coral-border bg-coral-soft p-3 text-xs leading-relaxed text-ink-primary"
              >
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-coral" strokeWidth={2} aria-hidden="true" />
                <span>{entryError}</span>
              </div>
            ) : null}

            <form onSubmit={handleConnect} noValidate className="space-y-4">
              <div>
                <label
                  htmlFor="chat-case-id"
                  className="mb-1.5 block text-sm font-medium text-ink-primary"
                >
                  Case ID
                </label>
                <input
                  id="chat-case-id"
                  type="text"
                  autoComplete="off"
                  spellCheck={false}
                  value={caseInput}
                  onChange={(e) => {
                    setCaseInput(e.target.value);
                    if (entryError) setEntryError(null);
                  }}
                  placeholder="Paste your case ID"
                  className="h-11 w-full rounded-[var(--radius-control)] border border-border-control bg-canvas px-3.5 font-mono text-base text-ink-primary placeholder:text-ink-muted focus:border-accent sm:text-sm"
                />
              </div>

              <div>
                <label
                  htmlFor="chat-customer-token"
                  className="mb-1.5 flex items-center gap-1.5 text-sm font-medium text-ink-primary"
                >
                  <KeyRound className="h-3.5 w-3.5 text-ink-muted" strokeWidth={1.75} aria-hidden="true" />
                  <span>Customer access token</span>
                </label>
                <div className="relative">
                  <input
                    id="chat-customer-token"
                    type={showToken ? "text" : "password"}
                    autoComplete="off"
                    spellCheck={false}
                    value={tokenInput}
                    onChange={(e) => {
                      setTokenInput(e.target.value);
                      if (entryError) setEntryError(null);
                    }}
                    placeholder="Paste your access token"
                    className="h-11 w-full rounded-[var(--radius-control)] border border-border-control bg-canvas px-3.5 pe-11 font-mono text-base text-ink-primary placeholder:font-sans placeholder:text-ink-muted focus:border-accent sm:text-sm"
                  />
                  <button
                    type="button"
                    onClick={() => setShowToken((prev) => !prev)}
                    aria-label={showToken ? "Hide token" : "Show token"}
                    className="btn-press absolute inset-y-1 end-1 inline-flex w-9 cursor-pointer items-center justify-center rounded-[var(--radius-control)] text-ink-secondary hover:bg-surface-hover hover:text-ink-primary"
                  >
                    {showToken ? (
                      <EyeOff className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />
                    ) : (
                      <Eye className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />
                    )}
                  </button>
                </div>
                <p className="mt-2 flex items-start gap-1.5 text-xs text-ink-muted">
                  <Lock className="mt-0.5 h-3.5 w-3.5 shrink-0" strokeWidth={1.75} aria-hidden="true" />
                  <span>
                    Use the latest token. Reloading this page clears your access.
                  </span>
                </p>
              </div>

              <Button
                type="submit"
                variant="primary"
                loading={connecting}
                className="w-full"
              >
                {connecting ? "Connecting…" : "Open delivery chat"}
              </Button>
            </form>
          </section>
        </div>
      </div>
    );
  }

  return (
    <div className="flex min-h-dvh flex-col bg-canvas text-ink-primary">
      <div className="chat-shell mx-auto flex flex-1 w-full max-w-3xl flex-col border-border-subtle sm:border-x">
        {/* Chat header */}
        <header className="glass-chrome sticky top-0 z-20 flex items-center justify-between gap-3 border-b border-border-subtle px-3.5 py-3 sm:px-5">
          <div className="flex min-w-0 items-center gap-3">
            {identity ? (
              <Link
                to={`/workspace/${routeCaseId}`}
                aria-label="Back to investigation workspace"
                className="btn-press inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-border-default bg-surface-elevated text-ink-secondary hover:text-ink-primary"
              >
                <ArrowLeft className="h-4 w-4" strokeWidth={2} aria-hidden="true" />
              </Link>
            ) : null}
            <span className="hidden min-[380px]:inline-flex"><BrandMark size={30} /></span>
            <div className="min-w-0">
              <div className="flex flex-wrap items-center gap-2">
                <h1 className="truncate text-sm font-semibold text-ink-primary">
                  {reviewer && shipment.data ? shipmentName(shipment.data.awb, true) : "RelayNDR Support"}
                </h1>
              </div>
              <div className="mt-0.5 flex flex-wrap items-center gap-2 text-xs text-ink-muted">
                {chatData ? <ModeBadge demo={chatData.demo} compact /> : null}
                {!chatData?.demo && <span className="font-mono" title={routeCaseId}>
                  Case {shortId(routeCaseId, 8)}
                </span>}
                {status ? <StatusBadge status={status} className="py-0 text-[0.6875rem]" /> : null}
              </div>
            </div>
          </div>

          <div className="flex shrink-0 items-center gap-1.5">
            <Button
              variant="ghost"
              size="icon"
              className="h-8 w-8"
              onClick={() => void chatQuery.refetch()}
              loading={chatQuery.isFetching}
              aria-label="Refresh messages"
            >
              {!chatQuery.isFetching ? (
                <RefreshCw className="h-4 w-4" strokeWidth={1.75} />
              ) : null}
            </Button>
            <Button
              variant="ghost"
              size="sm"
              className="h-8 px-2.5"
              onClick={handleDisconnect}
              aria-label="Leave chat"
              icon={<LogOut className="h-3.5 w-3.5" strokeWidth={1.75} />}
            >
              <span className="hidden sm:inline">Leave</span>
            </Button>
          </div>
        </header>

        {identity && (
          <nav aria-label="Recovery navigation" className="chat-navigation">
            <Link to={`/workspace/${routeCaseId}`}>Investigation</Link>
            <Link to="/chat">Switch shipment</Link>
            <Link to="/console">Console</Link>
          </nav>
        )}
        {/* Contextual status banner */}
        {status === "stopped" ? (
          <div
            role="status"
            className="flex items-start gap-2.5 border-b border-coral-border bg-coral-soft px-4 py-2.5 text-xs text-ink-primary"
          >
            <Ban className="mt-0.5 h-4 w-4 shrink-0 text-coral" strokeWidth={2} aria-hidden="true" />
            <span>
              You opted out of messages for this shipment. Automated replies and new messages are disabled.
            </span>
          </div>
        ) : status === "human" ? (
          <div
            role="status"
            className="flex items-start gap-2.5 border-b border-accent-border bg-accent-soft px-4 py-2.5 text-xs text-ink-primary"
          >
            <Headphones className="mt-0.5 h-4 w-4 shrink-0 text-accent" strokeWidth={2} aria-hidden="true" />
            <span>
              An operations specialist is handling your shipment. Automated replies are paused, and your messages still reach the team.
            </span>
          </div>
        ) : status === "handoff" || status === "provider_unavailable" ? (
          <div
            role="status"
            className="flex items-start gap-2.5 border-b border-amber-border bg-amber-soft px-4 py-2.5 text-xs text-ink-primary"
          >
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber" strokeWidth={2} aria-hidden="true" />
            <span>
              Automated assistance is paused and your case has been handed off to an operations specialist.
            </span>
          </div>
        ) : status === "submitted" ? (
          <div
            role="status"
            className="flex items-start gap-2.5 border-b border-amber-border bg-amber-soft px-4 py-2.5 text-xs text-ink-primary"
          >
            <Clock className="mt-0.5 h-4 w-4 shrink-0 text-amber" strokeWidth={2} aria-hidden="true" />
            <span>
              Your confirmed request is queued for carrier verification. Status updates once verified.
            </span>
          </div>
        ) : status === "verified" ? (
          <div
            role="status"
            className="flex items-start gap-2.5 border-b border-accent-border bg-accent-soft px-4 py-2.5 text-xs text-ink-primary"
          >
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-accent" strokeWidth={2} aria-hidden="true" />
            <span>
              Your delivery update has been verified.
            </span>
          </div>
        ) : status === "rejected" || status === "escalated" ? (
          <div
            role="status"
            className="flex items-start gap-2.5 border-b border-coral-border bg-coral-soft px-4 py-2.5 text-xs text-ink-primary"
          >
            <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0 text-coral" strokeWidth={2} aria-hidden="true" />
            <span>
              Your delivery request needs manual review by our operations team.
            </span>
          </div>
        ) : null}

        {/* Chat stream */}
        <main className="chat-backdrop flex-1 px-3.5 py-5 sm:px-6">
          {reviewer && shipment.data && (
            <p className="mb-5 text-center text-xs font-medium text-ink-secondary">
              {shipment.data.brand} · {formatReason(shipment.data.reason)}
            </p>
          )}
          {chatQuery.isLoading ? (
            <div className="space-y-4">
              <Skeleton className="h-16 w-3/4 rounded-2xl" />
              <Skeleton className="ms-auto h-12 w-1/2 rounded-2xl" />
              <Skeleton className="h-16 w-2/3 rounded-2xl" />
            </div>
          ) : chatQuery.isError ? (
            <ErrorBanner
              error={chatQuery.error}
              title={
                chatQuery.error instanceof ApiError && chatQuery.error.status === 404
                  ? "Chat session unavailable"
                  : "Unable to load messages"
              }
              onRetry={() => void chatQuery.refetch()}
              onSignOut={handleDisconnect}
            />
          ) : chatData ? (
            <div className="space-y-3">
              <div className="mb-4 text-center">
                <span className="inline-flex items-center gap-1.5 rounded-full border border-border-subtle bg-surface/90 px-3 py-1 text-[0.6875rem] text-ink-muted">
                  <Lock className="h-3 w-3" strokeWidth={1.75} aria-hidden="true" />
                  <span>Private conversation</span>
                </span>
              </div>

              {chatData.history.length === 0 && pending.length === 0 ? (
                <p className="py-12 text-center text-sm text-ink-muted">
                  No messages yet. Send a message below to continue delivery recovery.
                </p>
              ) : null}

              <AnimatePresence initial={false}>
                {chatData.history.map((turn, idx) => {
                  const isCustomer = turn.role === "customer";
                  const prevRole = idx > 0 ? chatData.history[idx - 1]?.role : undefined;
                  const showSpeaker = prevRole !== turn.role;
                  return (
                    <motion.div
                      key={`turn-${idx}-${turn.role}`}
                      initial={reducedMotion ? false : { opacity: 0.45, x: isCustomer ? 6 : -6, y: 4 }}
                      animate={{ opacity: 1, x: 0, y: 0 }}
                      transition={{ duration: 0.23, ease: [0.22, 1, 0.36, 1] }}
                      className={`flex flex-col ${isCustomer ? "items-end" : "items-start"} ${
                        showSpeaker && idx > 0 ? "pt-1.5" : ""
                      }`}
                    >
                      {showSpeaker ? (
                        <span className="mb-1 px-1 text-[0.6875rem] font-medium text-ink-muted">
                          {isCustomer ? "You" : turn.role === "operator" ? "Delivery specialist" : "RelayNDR"}
                        </span>
                      ) : null}
                      <div
                        className={`message-bubble max-w-[88%] rounded-[1rem] border px-3.5 py-2.5 text-[0.90625rem] sm:max-w-[76%] ${
                          isCustomer
                            ? "rounded-be-[0.25rem] border-chat-outgoing-border bg-chat-outgoing text-ink-primary"
                            : "rounded-bs-[0.25rem] border-chat-incoming-border bg-chat-incoming text-ink-primary"
                        }`}
                      >
                        <bdi className="script-copy whitespace-pre-wrap break-words">
                          {turn.text}
                        </bdi>
                        {isCustomer ? (
                          <div className="mt-1 flex items-center justify-end gap-1 text-[0.6875rem] text-accent/90">
                            <CheckCheck className="h-3.5 w-3.5" strokeWidth={2} aria-hidden="true" />
                            <span className="sr-only">Delivered</span>
                          </div>
                        ) : null}
                      </div>
                    </motion.div>
                  );
                })}

                {pending.map((msg) => (
                  <motion.div
                    key={msg.key}
                    initial={reducedMotion ? false : { opacity: 0, y: 8 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.23, ease: [0.22, 1, 0.36, 1] }}
                    className="flex flex-col items-end gap-1"
                  >
                    <div
                      className={`max-w-[86%] rounded-[1rem] rounded-be-[0.25rem] border px-3.5 py-2.5 text-sm leading-relaxed sm:max-w-[76%] ${
                        msg.state === "failed"
                          ? "border-coral-border bg-coral-soft text-ink-primary"
                          : "border-chat-outgoing-border/80 bg-chat-outgoing/85 text-ink-primary"
                      }`}
                    >
                      <bdi className="script-copy whitespace-pre-wrap break-words">
                        {msg.text}
                      </bdi>
                      <div className="mt-1 flex items-center justify-end gap-1.5 text-[0.6875rem]">
                        <span className="tabular-nums text-ink-secondary">
                          {formatClock(msg.sentAt)}
                        </span>
                        {msg.state === "sending" ? (
                          <span className="inline-flex items-center gap-1 text-amber">
                            <Clock className="h-3 w-3" strokeWidth={2} aria-hidden="true" />
                            <span>Sending</span>
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-coral">
                            <AlertCircle className="h-3 w-3" strokeWidth={2} aria-hidden="true" />
                            <span>Failed</span>
                          </span>
                        )}
                      </div>
                    </div>

                    {msg.state === "failed" ? (
                      <div className="flex flex-wrap items-center justify-end gap-2 px-1 text-xs">
                        {msg.error ? (
                          <span role="alert" className="text-coral">
                            {msg.error}
                          </span>
                        ) : null}
                        <Button
                          variant="secondary"
                          size="sm"
                          className="h-7 px-2.5"
                          onClick={() => retryMessage(msg.key)}
                          icon={<RotateCcw className="h-3 w-3" strokeWidth={2} />}
                        >
                          Retry
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-7 px-2"
                          onClick={() => discardFailed(msg.key)}
                        >
                          Dismiss
                        </Button>
                      </div>
                    ) : null}
                  </motion.div>
                ))}
              </AnimatePresence>

              {noReplyNotice ? (
                <p
                  role="status"
                  className="mx-auto max-w-md rounded-full border border-border-default bg-surface/90 px-3.5 py-1.5 text-center text-xs text-ink-secondary"
                >
                  {noReplyNotice}
                </p>
              ) : null}

              <div ref={endRef} />
            </div>
          ) : null}
        </main>

        {/* Composer */}
        <footer className="composer sticky bottom-0 z-10 border-t border-border-subtle bg-surface px-3.5 py-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] sm:px-5">
          {reviewer && shipment.data && status === "open" && shipment.data.reason === "COD_NOT_READY" && !draft && !isSending && (
            <button type="button" className="draft-suggestion" onClick={() => {
              setDraft("Can I pay online instead?");
              textareaRef.current?.focus();
            }}>Draft a request to pay online</button>
          )}
          {chatData && !chatQuery.isError && !isStopped && !isSending && (
            <VoiceControls
              languageHint={shipment.data?.language}
              key={status}
              reply={status !== "human" && chatData.history.at(-1)?.role === "assistant"
                ? chatData.history.at(-1)?.text : undefined}
              appendDraft={text => {
                setDraft(current => current ? `${current} ${text}` : text);
                textareaRef.current?.focus();
                requestAnimationFrame(autoResizeTextarea);
              }}
            />
          )}
          <form onSubmit={handleComposerSubmit} className="flex items-end gap-2.5">
            <div className="min-w-0 flex-1">
              <label htmlFor="chat-composer" className="sr-only">
                Message RelayNDR support
              </label>
              <textarea
                ref={textareaRef}
                id="chat-composer"
                rows={1}
                maxLength={MAX_MESSAGE_LENGTH}
                disabled={isStopped || chatQuery.isError}
                value={draft}
                onChange={(e) => {
                  setDraft(e.target.value);
                  autoResizeTextarea();
                }}
                onKeyDown={handleComposerKeyDown}
                placeholder={
                  isStopped
                    ? "Messaging disabled"
                    : "Write a message…"
                }
                className="script-copy block max-h-32 min-h-[2.75rem] w-full resize-none rounded-[0.875rem] border border-border-control bg-surface px-3.5 py-2.5 text-base text-ink-primary placeholder:text-ink-muted focus:border-accent disabled:cursor-not-allowed disabled:opacity-50 sm:text-sm"
              />
            </div>

            <Button
              type="submit"
              variant="primary"
              disabled={!draft.trim() || draft.trim().length > MAX_MESSAGE_LENGTH || isStopped || isSending || chatQuery.isError}
              aria-label="Send message"
              className="h-11 w-11 shrink-0 rounded-full p-0"
            >
              <Send className="h-4 w-4" strokeWidth={2} aria-hidden="true" />
            </Button>
          </form>

          <div className="mt-1.5 flex items-center justify-between px-1 text-[0.6875rem] text-ink-muted">
            <span>Enter to send · Shift+Enter for new line</span>
            {draft.length > 1600 ? (
              <span
                className={`tabular-nums ${
                  draft.length >= MAX_MESSAGE_LENGTH ? "text-coral" : "text-amber"
                }`}
              >
                {draft.length} / {MAX_MESSAGE_LENGTH}
              </span>
            ) : null}
          </div>
        </footer>
      </div>
    </div>
  );
}

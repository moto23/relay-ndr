import { shipmentName } from "../lib/status";
import { useEffect, useMemo, useState } from "react";
import { useReviewFilters, useSaveFilters } from "../lib/useReviewFilters";
import { Link, useNavigate, useParams } from "react-router-dom";
import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import {
  AlertTriangle,
  Ban,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clock,
  Headphones,
  Inbox,
  MessageSquare,
  Pause,
  Play,
  RefreshCw,
  ShieldAlert,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { ApiError, fetchCaseDetail, fetchCases } from "../lib/api";
import {
  formatClock,
  formatCount,
  formatTimestamp,
  shortId,
} from "../lib/format";
import {
  KNOWN_STATUSES,
  LANGUAGES,
  PENDING_LEDGER_STATES,
  formatLanguage,
  formatLanguageShort,
  formatReason,
  getStatusMeta,
} from "../lib/status";
import type { Language, ManualResult } from "../types/api";
import { Button } from "../components/ui/Button";
import { CopyButton } from "../components/ui/CopyButton";
import { EmptyState } from "../components/ui/EmptyState";
import { ErrorBanner } from "../components/ui/ErrorBanner";
import { Skeleton } from "../components/ui/Skeleton";
import { StatusBadge } from "../components/ui/StatusBadge";
import { RelayLine } from "../components/RelayLine";
import { ReviewerChatButton } from "../components/ReviewerChatButton";
import { AuditTimeline } from "../components/workspace/AuditTimeline";
import { ResolutionPanel } from "../components/workspace/ResolutionPanel";

type MobilePane = "queue" | "conversation" | "resolution";

const QUEUE_LIMIT = 20;
const DETAIL_POLL_MS = 5_000;

export function WorkspacePage() {
  const { caseId } = useParams<{ caseId: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { token, identity, reviewer, setDemoFlag, signOut } = useAuth();
  const reducedMotion = useReducedMotion();

  const saved = useReviewFilters(reviewer);
  const [queueStatus, setQueueStatus] = useState<string>(saved.status);
  const [queueLang, setQueueLang] = useState<Language | "">(saved.language);
  useSaveFilters(reviewer, saved.setParams, { status: queueStatus, language: queueLang });
  const [queueOffset, setQueueOffset] = useState(0);
  const [mobilePane, setMobilePane] = useState<MobilePane>(
    caseId ? "conversation" : "queue",
  );
  const [pollEnabled, setPollEnabled] = useState(true);
  const [latestWrites, setLatestWrites] = useState<Record<string, ManualResult>>({});

  useEffect(() => {
    for (const panel of document.querySelectorAll("#panel-conversation, #panel-resolution")) {
      panel.scrollTop = 0;
    }
  }, [caseId]);

  useEffect(() => {
    if (caseId) {
      setMobilePane("conversation");
    }
  }, [caseId]);

  const queueQuery = useQuery({
    queryKey: ["cases", "queue", { queueStatus, queueLang, queueOffset }],
    queryFn: ({ signal }) =>
      fetchCases(
        token!,
        {
          status: queueStatus || undefined,
          language: queueLang || undefined,
          offset: queueOffset,
          limit: QUEUE_LIMIT,
        },
        signal,
      ),
    enabled: Boolean(token),
    placeholderData: keepPreviousData,
  });

  // Auto-select the first case when opening /workspace without an ID.
  useEffect(() => {
    if (!caseId && queueQuery.data && queueQuery.data.items.length > 0) {
      const first = queueQuery.data.items[0];
      if (first) {
        navigate(`/workspace/${first.id}`, { replace: true });
      }
    }
  }, [caseId, queueQuery.data, navigate]);

  const activeWrite = caseId ? latestWrites[caseId] ?? null : null;

  const detailQuery = useQuery({
    queryKey: ["case", caseId],
    queryFn: ({ signal }) => fetchCaseDetail(token!, caseId!, signal),
    enabled: Boolean(token && caseId),
    refetchInterval: (query) => {
      if (!pollEnabled) return false;
      const data = query.state.data;
      if (!data) return false;
      const hasPending =
        data.status === "human" ||
        data.status === "submitted" ||
        data.timeline.some((item) => PENDING_LEDGER_STATES.has(item.state)) ||
        (activeWrite !== null && PENDING_LEDGER_STATES.has(activeWrite.state));
      return hasPending ? DETAIL_POLL_MS : false;
    },
  });

  useEffect(() => {
    if (detailQuery.data) setDemoFlag(detailQuery.data.demo);
    else if (queueQuery.data) setDemoFlag(queueQuery.data.demo);
  }, [detailQuery.data, queueQuery.data, setDemoFlag]);

  // Clear local pending write banner once server reports verified/rejected/escalated.
  useEffect(() => {
    if (!caseId || !detailQuery.data || !activeWrite) return;
    if (["verified", "rejected", "escalated"].includes(detailQuery.data.status)) {
      setLatestWrites((prev) => {
        if (!(caseId in prev)) return prev;
        const next = { ...prev };
        delete next[caseId];
        return next;
      });
    }
  }, [caseId, detailQuery.data, activeWrite]);

  const queueItems = queueQuery.data?.items ?? [];
  const queueTotal = queueQuery.data?.total ?? 0;
  const detail = detailQuery.data;
  const demo = detail?.demo ?? queueQuery.data?.demo ?? identity?.demo ?? false;

  const isPollingPending = useMemo(() => {
    if (!detail) return false;
    return (
      detail.status === "human" ||
      detail.status === "submitted" ||
      (activeWrite !== null && PENDING_LEDGER_STATES.has(activeWrite.state))
    );
  }, [detail, activeWrite]);

  async function refreshAll() {
    await Promise.all([
      detail ? detailQuery.refetch() : Promise.resolve(),
      queryClient.invalidateQueries({ queryKey: ["cases"] }),
      queryClient.invalidateQueries({ queryKey: ["metrics"] }),
      queryClient.invalidateQueries({ queryKey: ["chat", caseId] }),
    ]);
  }

  return (
    <div className="workspace-shell flex min-h-0 flex-col">
      {/* Mobile / tablet pane switcher */}
      <div className="flex items-center justify-between gap-2 border-b border-border-subtle bg-rail px-3 py-2 lg:hidden">
        <div
          role="tablist"
          aria-label="Workspace panels"
          className="grid w-full grid-cols-3 gap-1 rounded-[var(--radius-control)] border border-border-subtle bg-canvas p-1"
        >
          {(
            [
              { id: "queue", label: "Queue" },
              { id: "conversation", label: "Chat" },
              { id: "resolution", label: "Resolve & Log" },
            ] as const
          ).map((tab, index, tabs) => {
            const active = mobilePane === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                role="tab"
                id={`pane-tab-${tab.id}`}
                aria-controls={`panel-${tab.id}`}
                aria-selected={active}
                tabIndex={active ? 0 : -1}
                onClick={() => setMobilePane(tab.id)}
                onKeyDown={(e) => {
                  let nextIndex: number | null = null;
                  if (e.key === "ArrowRight") nextIndex = (index + 1) % tabs.length;
                  else if (e.key === "ArrowLeft")
                    nextIndex = (index - 1 + tabs.length) % tabs.length;
                  else if (e.key === "Home") nextIndex = 0;
                  else if (e.key === "End") nextIndex = tabs.length - 1;
                  if (nextIndex !== null) {
                    e.preventDefault();
                    const nextTab = tabs[nextIndex];
                    if (nextTab) {
                      setMobilePane(nextTab.id);
                      document.getElementById(`pane-tab-${nextTab.id}`)?.focus();
                    }
                  }
                }}
                className={`min-h-10 cursor-pointer rounded-[0.375rem] px-2 text-xs font-medium transition-colors duration-150 ${
                  active
                    ? "bg-surface-elevated text-ink-primary"
                    : "text-ink-secondary hover:text-ink-primary"
                }`}
              >
                {tab.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Three-panel investigation grid */}
      <div className="investigation grid min-h-0 flex-1 grid-cols-1 grid-rows-[minmax(0,1fr)] lg:grid-cols-[296px_minmax(0,1fr)_356px] xl:grid-cols-[316px_minmax(0,1fr)_380px]">
        {/* Panel 1: Case Queue */}
        <aside
          id="panel-queue"
          aria-label="Case queue" tabIndex={0}
          className={`flex min-h-0 flex-col border-e border-border-subtle bg-rail ${
            mobilePane === "queue" ? "flex" : "hidden lg:flex"
          }`}
        >
          <div className="space-y-2.5 border-b border-border-subtle p-3.5">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <h1 className="text-sm font-semibold text-ink-primary">
                  Case queue
                </h1>
                <span className="tabular-nums rounded-full border border-border-default bg-surface px-2 py-0.5 text-[0.6875rem] font-medium text-ink-secondary">
                  {formatCount(queueTotal)}
                </span>
              </div>
              <Button
                variant="ghost"
                size="icon"
                className="h-7 w-7"
                onClick={() => void queueQuery.refetch()}
                loading={queueQuery.isFetching}
                aria-label="Refresh case queue"
              >
                {!queueQuery.isFetching ? (
                  <RefreshCw className="h-3.5 w-3.5" strokeWidth={2} />
                ) : null}
              </Button>
            </div>

            <div className="grid grid-cols-2 gap-2">
              <div>
                <label htmlFor="queue-status" className="sr-only">
                  Filter queue by status
                </label>
                <select
                  id="queue-status"
                  value={queueStatus}
                  onChange={(e) => {
                    setQueueStatus(e.target.value);
                    setQueueOffset(0);
                  }}
                  className="h-8 w-full rounded-[var(--radius-control)] border border-border-control bg-canvas px-2 text-xs text-ink-primary focus:border-accent"
                >
                  <option value="">Statuses</option>
                  {KNOWN_STATUSES.map((s) => (
                    <option key={s} value={s}>
                      {getStatusMeta(s).label}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label htmlFor="queue-lang" className="sr-only">
                  Filter queue by language
                </label>
                <select
                  id="queue-lang"
                  value={queueLang}
                  onChange={(e) => {
                    setQueueLang(e.target.value as Language | "");
                    setQueueOffset(0);
                  }}
                  className="h-8 w-full rounded-[var(--radius-control)] border border-border-control bg-canvas px-2 text-xs text-ink-primary focus:border-accent"
                >
                  <option value="">Languages</option>
                  {LANGUAGES.map((l) => (
                    <option key={l.value} value={l.value}>
                      {l.label}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          <div className="flex-1 p-2.5">
            {queueQuery.isLoading ? (
              <div className="space-y-2">
                {Array.from({ length: 5 }).map((_, i) => (
                  <Skeleton key={i} className="h-[74px] w-full rounded-[var(--radius-card)]" />
                ))}
              </div>
            ) : queueQuery.isError ? (
              <ErrorBanner
                error={queueQuery.error}
                onRetry={() => void queueQuery.refetch()}
                onSignOut={signOut}
              />
            ) : queueItems.length === 0 ? (
              <div className="p-3 text-center text-xs text-ink-muted">
                No cases match this queue filter.
              </div>
            ) : (
              <ul className="space-y-1.5">
                {queueItems.map((item) => {
                  const selected = item.id === caseId;
                  return (
                    <li key={item.id}>
                      <Link
                        to={`/workspace/${item.id}`}
                        onClick={() => setMobilePane("conversation")}
                        aria-current={selected ? "page" : undefined}
                        className={`block rounded-[var(--radius-card)] border px-3 py-3 no-underline transition-colors duration-150 ${
                          selected
                            ? "border-accent-border bg-accent-soft"
                            : "border-transparent bg-transparent hover:border-border-subtle hover:bg-surface"
                        }`}
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="truncate text-sm font-semibold text-ink-primary">
                            {shipmentName(item.awb, reviewer)}
                          </span>
                          <span className="shrink-0 text-[0.6875rem] font-medium text-ink-muted">
                            {formatLanguageShort(item.language)}
                          </span>
                        </div>
                        <div className="mt-1 truncate text-xs text-ink-secondary">
                          {formatReason(item.reason)}
                        </div>
                        <div className="mt-2 flex items-center justify-between gap-2">
                          <StatusBadge status={item.status} />
                          <span className="tabular-nums shrink-0 text-[0.6875rem] text-ink-muted">
                            {formatTimestamp(item.opened_at)}
                          </span>
                        </div>
                      </Link>
                    </li>
                  );
                })}
              </ul>
            )}
          </div>

          <div className="flex items-center justify-between border-t border-border-subtle px-3 py-2 text-xs text-ink-muted">
            <Button
              variant="ghost"
              size="sm"
              className="h-7 px-2"
              disabled={queueOffset === 0}
              onClick={() => setQueueOffset((o) => Math.max(0, o - QUEUE_LIMIT))}
              icon={<ChevronLeft className="h-3.5 w-3.5" strokeWidth={2} />}
            >
              Prev
            </Button>
            <span className="tabular-nums">
              {queueTotal === 0
                ? "0"
                : `${queueOffset + 1}–${Math.min(queueOffset + queueItems.length, queueTotal)} / ${queueTotal}`}
            </span>
            <Button
              variant="ghost"
              size="sm"
              className="h-7 px-2"
              disabled={queueOffset + QUEUE_LIMIT >= queueTotal}
              onClick={() => setQueueOffset((o) => o + QUEUE_LIMIT)}
            >
              <span>Next</span>
              <ChevronRight className="h-3.5 w-3.5" strokeWidth={2} aria-hidden="true" />
            </Button>
          </div>
        </aside>

        {/* Panel 2: Multilingual Conversation */}
        <section
          id="panel-conversation"
          aria-label="Conversation transcript" tabIndex={0}
          className={`flex min-h-0 min-w-0 flex-col bg-canvas ${
            mobilePane === "conversation" ? "flex" : "hidden lg:flex"
          }`}
        >
          {!caseId ? (
            <div className="flex flex-1 items-center justify-center p-6">
              <EmptyState
                icon={<Inbox className="h-5 w-5" strokeWidth={1.75} />}
                title="Select a case to investigate"
                description="Choose a shipment from the queue to inspect its multilingual transcript, audit timeline, and allowed resolutions."
              />
            </div>
          ) : detailQuery.isLoading ? (
            <div className="space-y-4 p-5">
              <Skeleton className="h-14 w-full" />
              <Skeleton className="h-20 w-3/4" />
              <Skeleton className="ms-auto h-16 w-2/3" />
              <Skeleton className="h-20 w-4/5" />
            </div>
          ) : detailQuery.isError ? (
            <div className="p-5">
              <ErrorBanner
                error={detailQuery.error}
                title={
                  detailQuery.error instanceof ApiError && detailQuery.error.status === 404
                    ? "Case unavailable"
                    : "Unable to load case detail"
                }
                onRetry={() => void detailQuery.refetch()}
                onSignOut={signOut}
              />
            </div>
          ) : detail ? (
            <>
              {/* Case header */}
              <div key={detail.id} className="case-header border-b border-border-subtle bg-surface/90 px-4 py-3.5 sm:px-5">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="min-w-0 space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <h2 className="break-all text-base font-semibold tracking-tight text-ink-primary">
                        {shipmentName(detail.awb, reviewer)}
                      </h2>
                      <StatusBadge status={detail.status} />

                    </div>
                    <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-ink-secondary">
                      <span>{formatReason(detail.reason)}</span>
                      <span>{detail.brand}</span>
                      <span>{formatLanguage(detail.language)}</span>
                      {!reviewer && <span className="inline-flex items-center gap-1 font-mono text-ink-muted">
                        <span title={detail.id}>ID {shortId(detail.id, 8)}</span>
                        <CopyButton
                          value={detail.id}
                          label="case UUID"
                          compact
                          className="h-5 px-1"
                        />
                      </span>}
                    </div>
                  </div>

                  <div className="flex shrink-0 items-center gap-1.5">
                    {detailQuery.dataUpdatedAt > 0 ? (
                      <span className="tabular-nums hidden text-[0.6875rem] text-ink-muted sm:inline">
                        {formatClock(detailQuery.dataUpdatedAt)}
                      </span>
                    ) : null}
                    {isPollingPending ? (
                      <Button
                        variant="ghost"
                        size="sm"
                        className="h-8"
                        onClick={() => setPollEnabled((p) => !p)}
                        aria-pressed={pollEnabled}
                        icon={
                          pollEnabled ? (
                            <Pause className="h-3.5 w-3.5" strokeWidth={2} />
                          ) : (
                            <Play className="h-3.5 w-3.5" strokeWidth={2} />
                          )
                        }
                      >
                        {pollEnabled ? "Pause updates" : "Resume updates"}
                      </Button>
                    ) : null}
                    <Button
                      variant="secondary"
                      size="sm"
                      className="h-8"
                      onClick={() => void refreshAll()}
                      loading={detailQuery.isFetching}
                      icon={<RefreshCw className="h-3.5 w-3.5" strokeWidth={2} />}
                    >
                      Refresh
                    </Button>
                  </div>
                </div>

                {/* Backend-derived recovery lifecycle line */}
                <RelayLine
                  mode="status"
                  status={detail.status}
                  timeline={detail.timeline}
                  demo={demo}
                  className="mt-3"
                />

                {/* Contextual state banner */}
                <StateNoticeBanner status={detail.status} demo={demo} className="mt-2.5" />
              </div>

              {/* Plain-text multilingual transcript */}
              <div className="chat-backdrop flex-1 px-4 py-5 sm:px-6">
                {detail.history.length === 0 ? (
                  <EmptyState
                    icon={<MessageSquare className="h-5 w-5" strokeWidth={1.75} />}
                    title="No transcript turns recorded"
                    description="Customer replies and assistant prompts for this case will appear here as plain text."
                  />
                ) : (
                  <div className="mx-auto max-w-2xl space-y-3.5">
                    <AnimatePresence initial={false}>
                      {detail.history.map((turn, index) => {
                        const isCustomer = turn.role === "customer";
                        return (
                          <motion.div
                            key={`${detail.id}-${index}-${turn.role}`}
                            initial={reducedMotion ? false : { opacity: 0, y: 6 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.18, ease: [0.2, 0, 0, 1] }}
                            className={`flex flex-col ${
                              isCustomer ? "items-end" : "items-start"
                            }`}
                          >
                            <span className="mb-1 px-1 text-[0.6875rem] font-medium text-ink-muted">
                              {isCustomer ? "Customer" : turn.role === "operator" ? "Operator" : "RelayNDR assistant"}
                            </span>
                            <div
                              className={`message-bubble max-w-[88%] rounded-[0.875rem] border px-4 py-2.5 text-sm leading-relaxed sm:max-w-[78%] ${
                                isCustomer
                                  ? "rounded-be-[0.25rem] border-chat-outgoing-border bg-chat-outgoing text-ink-primary"
                                  : "rounded-bs-[0.25rem] border-chat-incoming-border bg-chat-incoming text-ink-primary"
                              }`}
                            >
                              <bdi className="script-copy whitespace-pre-wrap break-words">
                                {turn.text}
                              </bdi>
                            </div>
                          </motion.div>
                        );
                      })}
                    </AnimatePresence>

                  </div>
                )}
              </div>
              {reviewer && detail.status !== "stopped" && (
                <div className="recovery-launch">
                  <div>
                    <strong>{detail.status === "verified" ? "Review the customer reply"
                      : detail.status === "human" ? "Continue with the specialist"
                      : detail.status === "confirm" ? "A decision is waiting" : "Step into customer chat"}</strong>
                    <p>{detail.status === "open" && detail.reason === "COD_NOT_READY"
                      ? "Try asking to pay online. You can review the offer before confirming."
                      : "Return here to see how each reply affects this shipment."}</p>
                  </div>
                  <ReviewerChatButton key={detail.id} id={detail.id} />
                </div>
              )}
            </>
          ) : null}
        </section>

        {/* Panel 3: Resolution & Audit Timeline */}
        <aside
          id="panel-resolution"
          aria-label="Resolution controls and audit timeline" tabIndex={0}
          className={`flex min-h-0 flex-col border-s border-border-subtle bg-surface ${
            mobilePane === "resolution" ? "flex" : "hidden lg:flex"
          }`}
        >
          <div className="border-b border-border-subtle px-4 py-3.5">
            <h2 className="text-sm font-semibold text-ink-primary">
              Recovery workspace
            </h2>
          </div>

          <div className="flex-1 space-y-5 p-4">
            {!caseId ? (
              <p className="text-xs text-ink-muted">
                No case selected.
              </p>
            ) : detailQuery.isLoading ? (
              <div className="space-y-3">
                <Skeleton className="h-24 w-full" />
                <Skeleton className="h-44 w-full" />
              </div>
            ) : detail ? (
              <>
                {reviewer && detail.status !== "stopped" && mobilePane === "resolution" && (
                  <div className="lg:hidden"><ReviewerChatButton key={detail.id} id={detail.id} /></div>
                )}
                <ResolutionPanel
                  key={detail.id}
                  detail={detail}
                  onUpdated={() => refreshAll()}
                  latestWrite={activeWrite}
                  onPendingWrite={(result) => {
                    setLatestWrites((prev) => ({ ...prev, [detail.id]: result }));
                    setPollEnabled(true);
                  }}
                />

                <div className="border-t border-border-subtle pt-5" key={`timeline-${detail.id}`}>
                  <div className="mb-3 flex items-center justify-between gap-2">
                    <h3 className="text-xs font-semibold uppercase tracking-[0.05em] text-ink-secondary">
                      Decision timeline
                    </h3>
                    <span className="tabular-nums text-[0.6875rem] text-ink-muted">
                      {detail.timeline.length} event
                      {detail.timeline.length === 1 ? "" : "s"}
                    </span>
                  </div>
                  <details className="mb-4 rounded-[var(--radius-control)] bg-rail p-3 text-xs">
                    <summary className="cursor-pointer font-medium">
                      Conversation history · {detail.history.length} messages
                    </summary>
                    <ol aria-label="Conversation history, oldest first" className="mt-3 space-y-3">
                      {detail.history.map((turn, index) => (
                        <li key={index} className="break-words">
                          <strong className="capitalize text-ink-secondary">{turn.role}</strong>
                          <p dir="auto" className="mt-1 whitespace-pre-wrap">{turn.text}</p>
                        </li>
                      ))}
                    </ol>
                  </details>
                  <AuditTimeline items={detail.timeline} showIds={!reviewer} />
                </div>
              </>
            ) : null}
          </div>
        </aside>
      </div>
    </div>
  );
}

function StateNoticeBanner({
  status,
  demo,
  className = "",
}: {
  status: string;
  demo: boolean;
  className?: string;
}) {
  if (status === "human") {
    return (
      <div className={`flex items-start gap-2 rounded-[var(--radius-control)] border border-accent-border bg-accent-soft px-3 py-2 text-xs text-ink-primary ${className}`}>
        <Headphones className="mt-0.5 h-3.5 w-3.5 shrink-0 text-accent" strokeWidth={2} aria-hidden="true" />
        <span>
          A specialist owns this case. Automated replies and reminders are paused.
        </span>
      </div>
    );
  }
  if (status === "handoff" || status === "provider_unavailable") {
    return (
      <div className={`flex items-start gap-2 rounded-[var(--radius-control)] border border-amber-border bg-amber-soft px-3 py-2 text-xs text-ink-primary ${className}`}>
        <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber" strokeWidth={2} aria-hidden="true" />
        <span>
          {status === "provider_unavailable"
            ? "Model provider is unavailable. Take over the case to resolve it manually."
            : "Conversation handed off to the operations desk. Review transcript and take over to resolve."}
        </span>
      </div>
    );
  }
  if (status === "submitted") {
    return (
      <div className={`flex items-start gap-2 rounded-[var(--radius-control)] border border-amber-border bg-amber-soft px-3 py-2 text-xs text-ink-primary ${className}`}>
        <Clock className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber" strokeWidth={2} aria-hidden="true" />
        <span>
          Waiting for the carrier to verify the update.
        </span>
      </div>
    );
  }
  if (status === "verified") {
    return (
      <div className={`flex items-start gap-2 rounded-[var(--radius-control)] border border-accent-border bg-accent-soft px-3 py-2 text-xs text-ink-primary ${className}`}>
        <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-accent" strokeWidth={2} aria-hidden="true" />
        <span>
          {demo
            ? "The requested change was verified."
            : "The carrier verified this change."}
        </span>
      </div>
    );
  }
  if (status === "rejected" || status === "escalated") {
    return (
      <div className={`flex items-start gap-2 rounded-[var(--radius-control)] border border-coral-border bg-coral-soft px-3 py-2 text-xs text-ink-primary ${className}`}>
        <ShieldAlert className="mt-0.5 h-3.5 w-3.5 shrink-0 text-coral" strokeWidth={2} aria-hidden="true" />
        <span>
          Update {status}. Review this shipment.
        </span>
      </div>
    );
  }
  if (status === "stopped") {
    return (
      <div className={`flex items-start gap-2 rounded-[var(--radius-control)] border border-coral-border bg-coral-soft px-3 py-2 text-xs text-ink-primary ${className}`}>
        <Ban className="mt-0.5 h-3.5 w-3.5 shrink-0 text-coral" strokeWidth={2} aria-hidden="true" />
        <span>
          Customer opted out (STOP). Replies and outreach are suppressed across this contact.
        </span>
      </div>
    );
  }
  return null;
}

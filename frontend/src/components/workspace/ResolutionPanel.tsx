import { useEffect, useMemo, useRef, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { useMutation } from "@tanstack/react-query";
import {
  AlertTriangle,
  Ban,
  CalendarDays,
  CheckCircle2,
  Clock,
  CreditCard,
  ExternalLink,
  Headphones,
  KeyRound,
  Lock,
  RotateCcw,
  ShieldAlert,
  ShieldCheck,
} from "lucide-react";
import { useAuth } from "../../contexts/AuthContext";
import {
  postCustomerAccess,
  postOperatorReply,
  postResolveCase,
  postTakeover,
} from "../../lib/api";
import {
  createUuid,
  formatFullTimestamp,
  getReattemptDateBounds,
  isSundayInIST,
  shortId,
} from "../../lib/format";
import {
  PENDING_LEDGER_STATES,
  canTakeOver,
  formatAction,
  humanizeToken,
} from "../../lib/status";
import type {
  CaseDetail,
  ManualActionKind,
  ManualCommand,
  ManualResult,
  Slot,
} from "../../types/api";
import { Button } from "../ui/Button";
import { ConfirmDialog } from "../ui/ConfirmDialog";
import { CopyButton } from "../ui/CopyButton";
import { ErrorBanner } from "../ui/ErrorBanner";

interface ResolutionPanelProps {
  detail: CaseDetail;
  onUpdated: () => Promise<unknown>;
  onPendingWrite: (result: ManualResult) => void;
  latestWrite: ManualResult | null;
}

const SLOTS: { value: Slot; label: string }[] = [
  { value: "morning", label: "Morning" },
  { value: "afternoon", label: "Afternoon" },
  { value: "evening", label: "Evening" },
];

export function ResolutionPanel({
  detail,
  onUpdated,
  onPendingWrite,
  latestWrite,
}: ResolutionPanelProps) {
  const { token, identity, reviewer, getCustomerToken, setCustomerToken, signOut } = useAuth();
  const navigate = useNavigate();
  const isOperator = identity?.role === "operator";

  const dateBounds = useMemo(() => getReattemptDateBounds(), []);
  const allowedActions = useMemo(
    () =>
      detail.allowed_manual_actions.filter(
        (a): a is ManualActionKind =>
          a === "reattempt" || a === "prepaid" || a === "return_to_origin",
      ),
    [detail.allowed_manual_actions],
  );

  const [selectedAction, setSelectedAction] = useState<ManualActionKind | "">("");
  const [day, setDay] = useState(dateBounds.defaultDay);
  const [slot, setSlot] = useState<Slot>("morning");
  const [confirmed, setConfirmed] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  // Preserve idempotency UUID across retries of the identical intent.
  const idempotencyRef = useRef<{ signature: string; key: string } | null>(null);

  const [confirmTakeoverOpen, setConfirmTakeoverOpen] = useState(false);
  const [confirmRotateOpen, setConfirmRotateOpen] = useState(false);
  const [confirmRtoOpen, setConfirmRtoOpen] = useState(false);
  const [issuedToken, setIssuedToken] = useState<string | null>(null);

  // Reset local form state when switching cases.
  useEffect(() => {
    setSelectedAction(allowedActions[0] ?? "");
    setConfirmed(false);
    setFormError(null);
    setIssuedToken(null);
    idempotencyRef.current = null;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [detail.id]);

  // Keep selected action valid when allowed_manual_actions changes (e.g. after takeover).
  useEffect(() => {
    if (
      allowedActions.length > 0 &&
      (!selectedAction || !allowedActions.includes(selectedAction))
    ) {
      setSelectedAction(allowedActions[0] ?? "");
    }
  }, [allowedActions, selectedAction]);

  const [reply, setReply] = useState("");
  const replyKey = useRef<string | null>(null);
  const sendReply = useMutation({
    mutationFn: (text: string) => {
      replyKey.current ??= createUuid();
      return postOperatorReply(token!, detail.id, replyKey.current, text);
    },
    onSuccess: async () => {
      replyKey.current = null;
      setReply("");
      await onUpdated();
    },
  });

  const takeoverMutation = useMutation({
    mutationFn: () => postTakeover(token!, detail.id),
    onSuccess: async () => {
      setConfirmTakeoverOpen(false);
      await onUpdated();
    },
    onError: () => {
      setConfirmTakeoverOpen(false);
    },
  });

  const accessMutation = useMutation({
    mutationFn: (caseId: string) => postCustomerAccess(token!, caseId),
    onSuccess: (res, caseId) => {
      setConfirmRotateOpen(false);
      setCustomerToken(caseId, res.access_token);
      if (reviewer) {
        navigate(`/chat/${caseId}`, {
          state: { fromWorkspace: true, caseId },
        });
      } else if (caseId === detail.id) {
        setIssuedToken(res.access_token);
      }
    },
    onError: () => {
      setConfirmRotateOpen(false);
    },
  });

  const resolveMutation = useMutation({
    mutationFn: ({
      command,
      key,
    }: {
      command: ManualCommand;
      key: string;
    }) =>
      postResolveCase(token!, detail.id, key, {
        customer_confirmed: true,
        command,
      }),
    onSuccess: async (result) => {
      setConfirmRtoOpen(false);
      setConfirmed(false);
      setFormError(null);
      idempotencyRef.current = null;
      onPendingWrite(result);
      await onUpdated();
    },
    onError: () => {
      setConfirmRtoOpen(false);
    },
  });

  function buildCommand(): ManualCommand | null {
    if (!selectedAction) return null;
    if (selectedAction === "reattempt") {
      return { kind: "reattempt", day, slot };
    }
    return { kind: selectedAction };
  }

  function submitResolution() {
    const command = buildCommand();
    if (!command) return;
    const signature = `${detail.id}:${JSON.stringify(command)}`;
    if (!idempotencyRef.current || idempotencyRef.current.signature !== signature) {
      idempotencyRef.current = { signature, key: createUuid() };
    }
    resolveMutation.mutate({ command, key: idempotencyRef.current.key });
  }

  function handleFormSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError(null);

    if (!selectedAction) {
      setFormError("Select an allowed resolution action.");
      return;
    }
    if (selectedAction === "reattempt") {
      if (!day) {
        setFormError("Choose a delivery date.");
        return;
      }
      if (day < dateBounds.min || day > dateBounds.max) {
        setFormError(
          `Choose a date between ${dateBounds.min} and ${dateBounds.max}.`,
        );
        return;
      }
      if (isSundayInIST(day)) {
        setFormError("Sundays are unavailable for re-attempt. Choose another day.");
        return;
      }
    }
    if (!confirmed) {
      setFormError(
        "Confirm that the customer explicitly approved this resolution before submitting.",
      );
      return;
    }

    if (selectedAction === "return_to_origin") {
      setConfirmRtoOpen(true);
      return;
    }
    submitResolution();
  }

  function openCustomerChatWithToken() {
    if (!issuedToken) return;
    setCustomerToken(detail.id, issuedToken);
    navigate(`/chat/${detail.id}`, {
      state: { fromWorkspace: true, caseId: detail.id },
    });
  }

  const showTakeover = isOperator && canTakeOver(detail.status);
  const showManualForm =
    isOperator && detail.status === "human" && allowedActions.length > 0;
  const hasPendingLedger =
    detail.status === "submitted" ||
    (latestWrite !== null && PENDING_LEDGER_STATES.has(latestWrite.state));

  return (
    <div className="resolution-controls space-y-5">
      {/* Write-back verification status card */}
      {hasPendingLedger ? (
        <div
          role="status"
          className="rounded-[var(--radius-card)] border border-amber-border bg-amber-soft p-3.5"
        >
          <div className="flex items-start gap-2.5">
            <Clock
              className="mt-0.5 h-4 w-4 shrink-0 text-amber"
              strokeWidth={2}
              aria-hidden="true"
            />
            <div className="min-w-0 flex-1 space-y-1">
              <p className="text-xs font-semibold text-amber">
                Write-back queued — awaiting verification
              </p>
              <p className="text-xs leading-relaxed text-ink-primary/90">
                {detail.demo
                  ? "Waiting for simulated verification."
                  : "Polling the case for carrier verification. Do not assume TMS completion until status reads Verified."}
              </p>
              {latestWrite ? (
                <div className="mt-2 flex flex-wrap items-center gap-2 pt-1">
                  <span className="rounded-full border border-amber-border bg-canvas/50 px-2 py-0.5 text-[0.6875rem] font-medium text-amber">
                    {humanizeToken(latestWrite.state)}
                  </span>
                  <code
                    title={latestWrite.operation_id}
                    className="font-mono text-[0.6875rem] text-ink-secondary"
                  >
                    {shortId(latestWrite.operation_id, 12)}
                  </code>
                  <CopyButton
                    value={latestWrite.operation_id}
                    label="operation ID"
                    compact
                    className="h-6 px-1.5"
                  />
                </div>
              ) : null}
            </div>
          </div>
        </div>
      ) : null}

      {detail.status === "verified" ? (
        <div className="rounded-[var(--radius-card)] border border-accent-border bg-accent-soft p-3.5">
          <div className="flex items-start gap-2.5">
            <CheckCircle2
              className="mt-0.5 h-4 w-4 shrink-0 text-accent"
              strokeWidth={2}
              aria-hidden="true"
            />
            <div className="space-y-0.5">
              <p className="text-xs font-semibold text-accent">
                {detail.demo ? "Simulated recovery verified" : "TMS write-back verified"}
              </p>
              <p className="text-xs leading-relaxed text-ink-secondary">
                See the audit timeline for details.
              </p>
            </div>
          </div>
        </div>
      ) : null}

      {detail.status === "rejected" || detail.status === "escalated" ? (
        <div className="rounded-[var(--radius-card)] border border-coral-border bg-coral-soft p-3.5">
          <div className="flex items-start gap-2.5">
            <ShieldAlert
              className="mt-0.5 h-4 w-4 shrink-0 text-coral"
              strokeWidth={2}
              aria-hidden="true"
            />
            <div className="space-y-0.5">
              <p className="text-xs font-semibold text-coral">
                {detail.status === "rejected"
                  ? "Write-back rejected"
                  : "Escalated for manual review"}
              </p>
              <p className="text-xs leading-relaxed text-ink-secondary">
                Inspect the audit timeline below and coordinate directly with the carrier before retrying.
              </p>
            </div>
          </div>
        </div>
      ) : null}

      {detail.status === "stopped" ? (
        <div className="rounded-[var(--radius-card)] border border-coral-border bg-coral-soft p-3.5">
          <div className="flex items-start gap-2.5">
            <Ban
              className="mt-0.5 h-4 w-4 shrink-0 text-coral"
              strokeWidth={2}
              aria-hidden="true"
            />
            <div className="space-y-0.5">
              <p className="text-xs font-semibold text-coral">
                Contact opted out (STOP)
              </p>
              <p className="text-xs leading-relaxed text-ink-secondary">
                Automated outreach, takeover, manual resolution, and customer token issuance are disabled for this contact.
              </p>
            </div>
          </div>
        </div>
      ) : null}

      {/* Role notice for viewers */}
      {!isOperator ? (
        <div className="rounded-[var(--radius-card)] border border-border-default bg-canvas/50 p-3.5">
          <div className="flex items-start gap-2.5">
            <Lock
              className="mt-0.5 h-4 w-4 shrink-0 text-ink-muted"
              strokeWidth={1.75}
              aria-hidden="true"
            />
            <div className="space-y-1">
              <p className="text-sm font-semibold text-ink-primary">
                Viewer access (read-only)
              </p>
              <p className="text-xs leading-relaxed text-ink-secondary">
                Only operators can start a chat, take over or resolve a case.
              </p>
            </div>
          </div>
        </div>
      ) : null}

      {/* Mutation errors */}
      {takeoverMutation.isError ? (
        <ErrorBanner
          error={takeoverMutation.error}
          title="Takeover failed"
          onRetry={() => void onUpdated()}
          retryLabel="Refresh case"
          onSignOut={signOut}
        />
      ) : null}
      {accessMutation.isError ? (
        <ErrorBanner
          error={accessMutation.error}
          title="Could not issue customer token"
          onRetry={() => void onUpdated()}
          retryLabel="Refresh case"
          onSignOut={signOut}
        />
      ) : null}
      {resolveMutation.isError ? (
        <ErrorBanner
          error={resolveMutation.error}
          title="Manual resolution rejected"
          onRetry={() => submitResolution()}
          retryLabel="Retry same request"
          onSignOut={signOut}
        />
      ) : null}

      {/* Operator takeover action */}
      {showTakeover ? (
        <div className="space-y-3 rounded-[var(--radius-panel)] bg-rail p-4">
          <div className="flex items-center gap-2">
            <Headphones className="h-4 w-4 text-accent" strokeWidth={2} aria-hidden="true" />
            <h3 className="text-sm font-semibold text-ink-primary">
              Human takeover
            </h3>
          </div>
          <p className="text-xs leading-relaxed text-ink-secondary">
            Pause automated replies and reminders to resolve this case manually. Customer messages still appear here.
          </p>
          <Button
            variant="primary"
            size="sm"
            className="w-full"
            onClick={() => setConfirmTakeoverOpen(true)}
            loading={takeoverMutation.isPending}
            icon={<Headphones className="h-3.5 w-3.5" strokeWidth={2} />}
          >
            Take over case
          </Button>
        </div>
      ) : null}

      {isOperator && detail.status === "human" && detail.reply_options?.length > 0 && (
        <form
          className="space-y-2"
          onSubmit={event => {
            event.preventDefault();
            if (!sendReply.isPending && detail.reply_options.includes(reply)) sendReply.mutate(reply);
          }}
        >
          <label htmlFor="operator-reply" className="text-sm font-semibold">Reply to customer</label>
          <select
            id="operator-reply"
            value={reply}
            disabled={sendReply.isPending}
            onChange={event => {
              setReply(event.target.value);
              replyKey.current = null;
              sendReply.reset();
            }}
            className="block h-10 w-full rounded-[var(--radius-control)] border border-border-control bg-surface px-2 text-sm"
          >
            <option value="">Choose a reply</option>
            {detail.reply_options.map(text => <option key={text}>{text}</option>)}
          </select>
          {detail.reply_options.includes(reply) && <p className="script-copy text-sm">{reply}</p>}
          <Button type="submit" size="sm" className="w-full" disabled={!detail.reply_options.includes(reply)}
            loading={sendReply.isPending}>Send reply</Button>
          {sendReply.isSuccess && <p role="status" className="text-xs text-accent">Reply sent in chat.</p>}
          {sendReply.isError && <ErrorBanner error={sendReply.error} onSignOut={signOut} />}
        </form>
      )}

      {/* Manual resolution form */}
      {detail.status === "human" && detail.taken_over_at ? (
        <p className="flex items-center gap-1.5 text-xs text-ink-secondary">
          <ShieldCheck className="h-3.5 w-3.5 shrink-0 text-accent" strokeWidth={2} aria-hidden="true" />
          <span>
            Owned by operator since{" "}
            <span className="tabular-nums text-ink-primary">
              {formatFullTimestamp(detail.taken_over_at)}
            </span>
          </span>
        </p>
      ) : null}

      {showManualForm ? (
        <form
          onSubmit={handleFormSubmit}
          noValidate
          className="space-y-4 rounded-[var(--radius-card)] border border-border-default bg-surface-elevated/50 p-4"
        >
          <div>
            <h3 className="text-sm font-semibold text-ink-primary">
              Manual resolution
            </h3>
            <p className="mt-1 text-xs leading-relaxed text-ink-secondary">
              For address changes, use customer chat.
            </p>
          </div>

          <fieldset className="space-y-2">
            <legend className="mb-1.5 text-xs font-medium text-ink-secondary">
              Resolution action
            </legend>
            {allowedActions.map((action) => {
              const active = selectedAction === action;
              const isRto = action === "return_to_origin";
              const Icon =
                action === "reattempt"
                  ? CalendarDays
                  : action === "prepaid"
                    ? CreditCard
                    : RotateCcw;
              return (
                <label
                  key={action}
                  className={`flex cursor-pointer items-center gap-2.5 rounded-[var(--radius-control)] border px-3 py-2.5 text-xs font-medium transition-colors duration-150 ${
                    active
                      ? isRto
                        ? "border-coral-border bg-coral-soft text-coral"
                        : "border-accent-border bg-accent-soft text-accent"
                      : "border-border-default bg-canvas/50 text-ink-primary hover:bg-surface-hover/50"
                  }`}
                >
                  <input
                    type="radio"
                    name="manual_action"
                    value={action}
                    checked={active}
                    onChange={() => {
                      setSelectedAction(action);
                      setFormError(null);
                    }}
                    className="h-3.5 w-3.5 accent-accent"
                  />
                  <Icon className="h-3.5 w-3.5 shrink-0" strokeWidth={2} aria-hidden="true" />
                  <span>{formatAction(action)}</span>
                </label>
              );
            })}
          </fieldset>

          {selectedAction === "reattempt" ? (
            <div className="space-y-3">
              <div>
                <label
                  htmlFor="reattempt-day"
                  className="mb-1 block text-xs font-medium text-ink-secondary"
                >
                  Delivery day
                </label>
                <input
                  id="reattempt-day"
                  type="date"
                  value={day}
                  min={dateBounds.min}
                  max={dateBounds.max}
                  onChange={(e) => {
                    setDay(e.target.value);
                    setFormError(null);
                  }}
                  className="h-10 w-full rounded-[var(--radius-control)] border border-border-control bg-canvas px-3 text-base text-ink-primary focus:border-accent sm:text-sm"
                />
                <p className="mt-1 text-[0.6875rem] text-ink-muted">
                  Today through +3 days ({dateBounds.min} to {dateBounds.max}), excluding Sundays.
                </p>
              </div>

              <fieldset>
                <legend className="mb-1.5 text-xs font-medium text-ink-secondary">
                  Delivery window
                </legend>
                <div className="grid grid-cols-3 gap-1.5">
                  {SLOTS.map((item) => {
                    const active = slot === item.value;
                    return (
                      <label
                        key={item.value}
                        className={`flex h-9 cursor-pointer items-center justify-center rounded-[var(--radius-control)] border text-xs font-medium transition-colors duration-150 ${
                          active
                            ? "border-accent-border bg-accent-soft text-accent"
                            : "border-border-default bg-canvas/50 text-ink-secondary hover:text-ink-primary"
                        }`}
                      >
                        <input
                          type="radio"
                          name="reattempt_slot"
                          value={item.value}
                          checked={active}
                          onChange={() => setSlot(item.value)}
                          className="sr-only"
                        />
                        {item.label}
                      </label>
                    );
                  })}
                </div>
              </fieldset>
            </div>
          ) : null}

          {selectedAction === "return_to_origin" ? (
            <div className="flex items-start gap-2 rounded-[var(--radius-control)] border border-coral-border bg-coral-soft px-3 py-2 text-xs text-ink-primary">
              <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-coral" strokeWidth={2} aria-hidden="true" />
              <span>
                Returning to origin cancels delivery for this shipment and initiates reverse movement.
              </span>
            </div>
          ) : null}

          <label className="flex cursor-pointer items-start gap-2.5 text-xs leading-relaxed text-ink-primary">
            <input
              type="checkbox"
              checked={confirmed}
              onChange={(e) => {
                setConfirmed(e.target.checked);
                setFormError(null);
              }}
              className="mt-0.5 h-4 w-4 shrink-0 rounded accent-accent"
            />
            <span>Customer explicitly confirmed this resolution.</span>
          </label>

          {formError ? (
            <p role="alert" className="text-xs font-medium text-coral">
              {formError}
            </p>
          ) : null}

          <Button
            type="submit"
            variant={selectedAction === "return_to_origin" ? "danger" : "primary"}
            size="sm"
            loading={resolveMutation.isPending}
            className="w-full"
          >
            {resolveMutation.isPending
              ? "Queueing resolution…"
              : selectedAction === "return_to_origin"
                ? "Queue return to origin"
                : "Queue manual resolution"}
          </Button>
        </form>
      ) : isOperator && detail.status === "human" && allowedActions.length === 0 ? (
        <div className="rounded-[var(--radius-card)] border border-border-default bg-canvas/50 p-3.5 text-xs text-ink-secondary">
          No manual actions are allowed for this case’s brand policy and NDR reason.
        </div>
      ) : null}

      {/* Customer chat token rotation */}
      {isOperator && detail.status !== "stopped" ? (
        <div className="space-y-2.5 px-1 py-1">
          <div className="flex items-center gap-2">
            <KeyRound className="h-4 w-4 text-ink-secondary" strokeWidth={1.75} aria-hidden="true" />
            <h3 className="text-sm font-semibold text-ink-primary">
              Customer chat access
            </h3>
          </div>
          <p className="text-xs leading-relaxed text-ink-secondary">
            {reviewer
              ? "Continue as the customer."
              : "Generate a shipment-scoped token for this chat. Issuing rotates the existing token."}
          </p>

          <Button
            variant="secondary"
            size="sm"
            className="w-full"
            onClick={() => {
              if (!reviewer) setConfirmRotateOpen(true);
              else if (getCustomerToken(detail.id)) navigate(`/chat/${detail.id}`);
              else accessMutation.mutate(detail.id);
            }}
            loading={accessMutation.isPending}
            icon={<KeyRound className="h-3.5 w-3.5" strokeWidth={1.75} />}
          >
            {reviewer
              ? "Open customer chat"
              : issuedToken ? "Rotate customer token" : "Issue customer token"}
          </Button>

          {issuedToken ? (
            <div className="space-y-2 rounded-[var(--radius-control)] border border-accent-border bg-canvas/80 p-3">
              <p className="text-[0.6875rem] font-medium text-accent">
                Token held in memory only — deliver over a trusted channel.
              </p>
              <div className="flex items-center gap-2">
                <code className="min-w-0 flex-1 truncate font-mono text-xs text-ink-primary">
                  {issuedToken}
                </code>
                <CopyButton
                  value={issuedToken}
                  label="customer access token"
                  compact
                />
              </div>
              <Button
                variant="secondary"
                size="sm"
                className="w-full"
                onClick={openCustomerChatWithToken}
                icon={<ExternalLink className="h-3.5 w-3.5" strokeWidth={2} />}
              >
                Open in customer chat
              </Button>
            </div>
          ) : null}
        </div>
      ) : null}

      <ConfirmDialog
        open={confirmTakeoverOpen}
        title="Take over this case?"
        description="Automated replies and reminder scheduling will freeze immediately. You can then submit a confirmed manual resolution from allowed policy actions. Customer messages will still appear in the transcript."
        confirmLabel="Take over case"
        loading={takeoverMutation.isPending}
        onConfirm={() => takeoverMutation.mutate()}
        onClose={() => setConfirmTakeoverOpen(false)}
      />

      <ConfirmDialog
        open={confirmRotateOpen}
        title="Issue customer chat token?"
        description="Issuing a new shipment-scoped token immediately rotates and invalidates any previous customer chat token for this case. The token stays in memory only and is never stored in browser storage."
        confirmLabel="Issue token"
        loading={accessMutation.isPending}
        onConfirm={() => accessMutation.mutate(detail.id)}
        onClose={() => setConfirmRotateOpen(false)}
      />

      <ConfirmDialog
        open={confirmRtoOpen}
        title="Queue return to origin?"
        description="This queues an RTO write-back in the recovery ledger for this shipment. Confirm that the customer explicitly requested or confirmed returning the order."
        confirmLabel="Queue return to origin"
        tone="danger"
        loading={resolveMutation.isPending}
        onConfirm={submitResolution}
        onClose={() => setConfirmRtoOpen(false)}
      />
    </div>
  );
}

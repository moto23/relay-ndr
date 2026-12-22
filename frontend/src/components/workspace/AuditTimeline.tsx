import {
  AlertTriangle,
  CheckCircle2,
  Clock,
  Headphones,
  History,
  Workflow,
  Sparkles,
  ShieldAlert,
} from "lucide-react";
import type { TimelineItem } from "../../types/api";
import { formatFullTimestamp, shortId } from "../../lib/format";
import {
  PENDING_LEDGER_STATES,
  formatAction,
  formatLanguage,
  formatReason,
  humanizeToken,
} from "../../lib/status";
import { CopyButton } from "../ui/CopyButton";

const origins: Record<string, string> = {
  automation: "Automation",
  rules: "Rules",
  local_classifier: "Local classifier",
  classifier_overruled: "Policy override",
  rules_fallback: "Rules fallback",
  llm_assisted: "LLM-assisted",
  llm_overruled: "LLM proposal blocked",
  operator: "Operator",
};

const outcomes: Record<string, string> = {
  opening: "Opening prepared",
  language_detected: "Language change detected",
  language_fallback: "Language restricted by policy",
  reminder: "Reminder prepared",
  silent_handoff: "Handed to the team",
  automation_paused: "Reply paused",
  suppressed: "Opt-out enforced",
  promise_refused: "Unsupported promise refused",
  conversation_closed: "Conversation closed",
  customer_confirmed: "Customer confirmed",
  operator_attested: "Operator attested consent",
  recheck_required: "Confirmation needs review",
  stale_confirmation: "Outdated confirmation ignored",
  declined: "Customer declined",
  clarify: "Clarification requested",
  desk_handoff: "Routed to a specialist",
  policy_blocked: "Blocked by policy",
  policy_allowed: "Allowed by policy",
  collecting: "Collecting delivery details",
  confirmation_requested: "Confirmation requested",
};

function describeDecision(item: TimelineItem) {
  const [language, subject] = item.reason.split(":");
  if (item.state === "language_detected") return formatLanguage(language!);
  if (item.state === "language_fallback") {
    return `Detected ${formatLanguage(subject!)} · Using ${formatLanguage(language!)}`;
  }
  const topic = item.state === "opening" ? formatReason(subject!) : formatAction(subject!);
  const policy = ["confirmation_requested", "customer_confirmed", "operator_attested"].includes(item.state)
    ? " · Policy passed" : "";
  return `${formatLanguage(language!)} · ${topic}${policy}`;
}

function TimelineNodeIcon({ state, action }: { state: string; action: string }) {
  if (origins[action]) {
    const Icon = action === "llm_assisted" ? Sparkles : action === "operator" ? Headphones : Workflow;
    return <span className="decision-icon"><Icon size={14} aria-hidden="true" /></span>;
  }
  if (action === "takeover" || action === "operator_reply") {
    return (
      <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-accent-border bg-accent-soft text-accent">
        <Headphones className="h-3 w-3" strokeWidth={2} aria-hidden="true" />
      </span>
    );
  }
  if (state === "verified") {
    return (
      <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-accent-border bg-accent-soft text-accent">
        <CheckCircle2 className="h-3 w-3" strokeWidth={2} aria-hidden="true" />
      </span>
    );
  }
  if (state === "rejected" || state === "escalated") {
    return (
      <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-coral-border bg-coral-soft text-coral">
        <ShieldAlert className="h-3 w-3" strokeWidth={2} aria-hidden="true" />
      </span>
    );
  }
  if (PENDING_LEDGER_STATES.has(state)) {
    return (
      <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-amber-border bg-amber-soft text-amber">
        <Clock className="h-3 w-3" strokeWidth={2} aria-hidden="true" />
      </span>
    );
  }
  return (
    <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-border-default bg-surface-elevated text-ink-secondary">
      <AlertTriangle className="h-3 w-3" strokeWidth={2} aria-hidden="true" />
    </span>
  );
}

function stateBadgeTone(state: string): string {
  if (state === "verified" || state === "human") {
    return "border-accent-border bg-accent-soft text-accent";
  }
  if (state === "rejected" || state === "escalated") {
    return "border-coral-border bg-coral-soft text-coral";
  }
  if (PENDING_LEDGER_STATES.has(state)) {
    return "border-amber-border bg-amber-soft text-amber";
  }
  return "border-border-default bg-surface-elevated text-ink-secondary";
}

export function AuditTimeline({ items, showIds }: { items: TimelineItem[]; showIds: boolean }) {
  if (items.length === 0) {
    return (
      <div className="px-4 py-5 text-center">
        <History
          className="mx-auto mb-2 h-5 w-5 text-ink-muted"
          strokeWidth={1.75}
          aria-hidden="true"
        />
        <p className="text-xs font-medium text-ink-primary">
          No audit events yet
        </p>
        <p className="mt-1 text-xs leading-relaxed text-ink-muted">
          Takeovers and delivery updates will appear here.
        </p>
      </div>
    );
  }

  return (
    <ol className="audit-trail relative space-y-4" aria-label="Decision timeline">
      {items.map((item, idx) => {
        const isLast = idx === items.length - 1;
        const origin = origins[item.action];
        return (
          <li
            key={`${item.at}-${item.action}-${item.state}-${item.key ?? idx}`}
            className="relative flex gap-3"
          >
            <div className="relative flex flex-col items-center">
              <TimelineNodeIcon state={item.state} action={item.action} />
              {!isLast ? (
                <span
                  className="mt-1.5 w-px flex-1 bg-border-subtle"
                  aria-hidden="true"
                />
              ) : null}
            </div>

            <div className="min-w-0 flex-1 pb-1">
              <div className="flex flex-wrap items-center justify-between gap-1.5">
                <span className="text-xs font-semibold text-ink-primary">
                  {origin ? outcomes[item.state] ?? humanizeToken(item.state) : formatAction(item.action)}
                </span>
                <span
                  className={`inline-flex items-center rounded-full border px-2 py-0.5 text-[0.6875rem] font-medium ${stateBadgeTone(item.state)}`}
                >
                  {origin ?? humanizeToken(item.state)}
                </span>
              </div>

              <div className="mt-1 text-xs text-ink-secondary">
                {origin ? describeDecision(item) : humanizeToken(item.reason)}
              </div>

              <div className="mt-1.5 flex flex-wrap items-center gap-2">
                <time
                  dateTime={item.at}
                  className="tabular-nums text-[0.6875rem] text-ink-muted"
                >
                  {formatFullTimestamp(item.at)}
                </time>
              </div>

              {showIds && item.key ? (
                <div className="mt-2 flex items-center gap-1.5">
                  <code
                    title={item.key}
                    className="truncate rounded-[0.3125rem] border border-border-subtle bg-canvas/80 px-1.5 py-0.5 font-mono text-[0.6875rem] text-ink-secondary"
                  >
                    {shortId(item.key, 12)}
                  </code>
                  <CopyButton
                    value={item.key}
                    label="operation ID"
                    compact
                    className="h-6 px-1.5"
                  />
                </div>
              ) : null}
            </div>
          </li>
        );
      })}
    </ol>
  );
}

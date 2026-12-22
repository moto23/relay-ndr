import { useEffect, useRef, useState } from "react";
import { motion, useReducedMotion } from "motion/react";
import {
  AlertCircle,
  Ban,
  CheckCircle2,
  Clock,
  Headphones,
  MessageSquare,
  ShieldAlert,
  UserCheck,
  Workflow,
} from "lucide-react";
import type { TimelineItem } from "../types/api";
import { PENDING_LEDGER_STATES } from "../lib/status";

type NodeTone = "coral" | "info" | "amber" | "accent" | "muted";

interface StageSpec {
  id: string;
  label: string;
  shortLabel: string;
  tone: NodeTone;
  state: "done" | "active" | "pending" | "failed" | "stopped" | "upcoming";
  icon: "fail" | "ai" | "confirm" | "writeback" | "verified" | "human" | "stopped";
}

const NODE_COLORS: Record<
  NodeTone,
  { ring: string; bg: string; icon: string; text: string; dot: string }
> = {
  coral: {
    ring: "border-coral-border",
    bg: "bg-coral-soft",
    icon: "text-coral",
    text: "text-coral",
    dot: "bg-coral",
  },
  info: {
    ring: "border-info-border",
    bg: "bg-info-soft",
    icon: "text-info",
    text: "text-info",
    dot: "bg-info",
  },
  amber: {
    ring: "border-amber-border",
    bg: "bg-amber-soft",
    icon: "text-amber",
    text: "text-amber",
    dot: "bg-amber",
  },
  accent: {
    ring: "border-accent-border",
    bg: "bg-accent-soft",
    icon: "text-accent",
    text: "text-accent",
    dot: "bg-accent",
  },
  muted: {
    ring: "border-border-default",
    bg: "bg-surface",
    icon: "text-ink-muted",
    text: "text-ink-muted",
    dot: "bg-border-default",
  },
};

function StageGlyph({ kind, className }: { kind: StageSpec["icon"]; className: string }) {
  switch (kind) {
    case "fail":
      return <AlertCircle className={className} strokeWidth={1.9} aria-hidden="true" />;
    case "ai":
      return <MessageSquare className={className} strokeWidth={1.9} aria-hidden="true" />;
    case "confirm":
      return <UserCheck className={className} strokeWidth={1.9} aria-hidden="true" />;
    case "writeback":
      return <Workflow className={className} strokeWidth={1.9} aria-hidden="true" />;
    case "verified":
      return <CheckCircle2 className={className} strokeWidth={1.9} aria-hidden="true" />;
    case "human":
      return <Headphones className={className} strokeWidth={1.9} aria-hidden="true" />;
    case "stopped":
      return <Ban className={className} strokeWidth={1.9} aria-hidden="true" />;
  }
}

const ILLUSTRATIVE_STAGES: StageSpec[] = [
  {
    id: "failed",
    label: "Failed delivery",
    shortLabel: "Failed",
    tone: "coral",
    state: "done",
    icon: "fail",
  },
  {
    id: "ai",
    label: "AI conversation",
    shortLabel: "AI chat",
    tone: "info",
    state: "done",
    icon: "ai",
  },
  {
    id: "confirm",
    label: "Customer confirmation",
    shortLabel: "Confirmed",
    tone: "amber",
    state: "done",
    icon: "confirm",
  },
  {
    id: "writeback",
    label: "TMS write-back",
    shortLabel: "Update",
    tone: "amber",
    state: "done",
    icon: "writeback",
  },
  {
    id: "verified",
    label: "Verified recovery",
    shortLabel: "Verified",
    tone: "accent",
    state: "done",
    icon: "verified",
  },
];

/**
 * Derives the 5-stage Relay Line strictly from backend CaseDetail fields.
 * Never fabricates intermediate progress or delivery completion.
 */
function deriveStatusStages(
  status: string,
  timeline: TimelineItem[],
  demo: boolean,
): StageSpec[] {
  const hasLedgerEvent = timeline.some(
    (item) =>
      PENDING_LEDGER_STATES.has(item.state) ||
      item.state === "verified" ||
      item.state === "rejected" ||
      item.state === "escalated",
  );
  const verifiedLabel = demo ? "Simulated verified" : "Verified recovery";

  const base: StageSpec[] = [
    {
      id: "failed",
      label: "Failed delivery",
      shortLabel: "NDR",
      tone: "coral",
      state: "done",
      icon: "fail",
    },
    {
      id: "ai",
      label: "AI conversation",
      shortLabel: "Chat",
      tone: "muted",
      state: "upcoming",
      icon: "ai",
    },
    {
      id: "confirm",
      label: "Customer confirmation",
      shortLabel: "Confirm",
      tone: "muted",
      state: "upcoming",
      icon: "confirm",
    },
    {
      id: "writeback",
      label: "TMS write-back",
      shortLabel: "Update",
      tone: "muted",
      state: "upcoming",
      icon: "writeback",
    },
    {
      id: "verified",
      label: verifiedLabel,
      shortLabel: demo ? "Simulated" : "Verified",
      tone: "muted",
      state: "upcoming",
      icon: "verified",
    },
  ];

  const [s0, s1, s2, s3, s4] = base as [StageSpec, StageSpec, StageSpec, StageSpec, StageSpec];

  if (["open", "slot", "line", "landmark", "pin"].includes(status)) {
    s1.tone = "info";
    s1.state = "active";
  } else if (status === "confirm") {
    s1.tone = "info";
    s1.state = "done";
    s2.tone = "amber";
    s2.state = "active";
  } else if (status === "handoff" || status === "provider_unavailable") {
    s1.tone = "amber";
    s1.state = "active";
    s1.label = status === "provider_unavailable" ? "Provider unavailable" : "Desk handoff";
    s1.shortLabel = "Handoff";
    s1.icon = "human";
  } else if (status === "human") {
    s1.tone = "accent";
    s1.state = "done";
    s2.tone = "accent";
    s2.state = "active";
    s2.label = "Human takeover";
    s2.shortLabel = "Human";
    s2.icon = "human";
  } else if (status === "stopped") {
    s1.tone = "coral";
    s1.state = "stopped";
    s1.label = "Opted out (STOP)";
    s1.shortLabel = "Stopped";
    s1.icon = "stopped";
  } else if (status === "submitted") {
    s1.tone = "info";
    s1.state = "done";
    s2.tone = "accent";
    s2.state = "done";
    s3.tone = "amber";
    s3.state = "pending";
    s3.label = "Write-back queued";
    s3.shortLabel = "Queued";
  } else if (status === "verified") {
    s1.tone = "info";
    s1.state = "done";
    s2.tone = "accent";
    s2.state = "done";
    s3.tone = hasLedgerEvent ? "accent" : "info";
    s3.state = "done";
    s4.tone = "accent";
    s4.state = "done";
  } else if (status === "rejected" || status === "escalated") {
    s1.tone = "info";
    s1.state = "done";
    s2.tone = "accent";
    s2.state = "done";
    s3.tone = "coral";
    s3.state = "failed";
    s3.label = status === "rejected" ? "Write-back rejected" : "Escalated";
    s3.shortLabel = status === "rejected" ? "Rejected" : "Escalated";
  } else {
    s0.tone = "muted";
  }

  return base;
}

interface IllustrativeProps {
  mode: "illustrative";
  className?: string;
}

interface StatusProps {
  mode: "status";
  status: string;
  timeline: TimelineItem[];
  demo: boolean;
  className?: string;
}

export type RelayLineProps = IllustrativeProps | StatusProps;

export function RelayLine(props: RelayLineProps) {
  const reducedMotion = useReducedMotion();
  const containerRef = useRef<HTMLDivElement>(null);
  const [inView, setInView] = useState(true);
  const [pageVisible, setPageVisible] = useState(true);

  useEffect(() => {
    if (props.mode !== "illustrative") return;
    const node = containerRef.current;
    if (node && typeof IntersectionObserver !== "undefined") {
      const observer = new IntersectionObserver(
        (entries) => {
          setInView(entries.some((entry) => entry.isIntersecting));
        },
        { threshold: 0.1 },
      );
      observer.observe(node);
      const onVisibility = () => setPageVisible(!document.hidden);
      document.addEventListener("visibilitychange", onVisibility);
      return () => {
        observer.disconnect();
        document.removeEventListener("visibilitychange", onVisibility);
      };
    }
    return undefined;
  }, [props.mode]);

  if (props.mode === "illustrative") {
    const paused = Boolean(reducedMotion || !inView || !pageVisible);
    return (
      <div
        ref={containerRef}
        className={`rounded-[var(--radius-panel)] border border-border-default/80 bg-surface/75 p-4 sm:p-5 ${props.className ?? ""}`}
        aria-label="Illustrative five-stage delivery recovery lifecycle"
      >
        <div className="mb-4 flex items-center justify-between gap-3">
          <span className="text-xs font-medium text-ink-secondary">
            Recovery lifecycle
          </span>
          <span className="rounded-full border border-border-default bg-canvas/70 px-2 py-0.5 text-[0.6875rem] font-medium text-ink-muted">
            Illustrative flow
          </span>
        </div>

        {/* Horizontal network track on sm+; vertical compact stack below sm */}
        <div className="relative hidden sm:block">
          {/* Base rail line */}
          <div
            className="relay-signal-track absolute inset-x-4 top-[17px] h-[2px] rounded-full bg-border-default"
            aria-hidden="true"
          >
            <div
              className="relay-signal-pulse"
              data-paused={paused ? "true" : "false"}
            />
          </div>

          <ol className="relative grid grid-cols-5 gap-2">
            {ILLUSTRATIVE_STAGES.map((stage, idx) => {
              const palette = NODE_COLORS[stage.tone];
              return (
                <motion.li
                  key={stage.id}
                  initial={reducedMotion ? false : { opacity: 0.85, y: 4 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{
                    duration: 0.28,
                    delay: reducedMotion ? 0 : idx * 0.04,
                    ease: [0.2, 0, 0, 1],
                  }}
                  className="flex flex-col items-start gap-2.5"
                >
                  <span
                    className={`flex h-9 w-9 items-center justify-center rounded-full border ${palette.ring} ${palette.bg} ${palette.icon} shadow-[var(--shadow-surface)]`}
                  >
                    <StageGlyph kind={stage.icon} className="h-4 w-4" />
                  </span>
                  <div className="space-y-0.5 pe-1">
                    <span className="block text-balance text-xs font-medium leading-snug text-ink-primary">
                      {stage.label}
                    </span>
                  </div>
                </motion.li>
              );
            })}
          </ol>
        </div>

        <ol className="space-y-2.5 sm:hidden">
          {ILLUSTRATIVE_STAGES.map((stage, idx) => {
            const palette = NODE_COLORS[stage.tone];
            const isLast = idx === ILLUSTRATIVE_STAGES.length - 1;
            return (
              <li key={stage.id} className="flex items-start gap-3">
                <div className="flex flex-col items-center">
                  <span
                    className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-full border ${palette.ring} ${palette.bg} ${palette.icon}`}
                  >
                    <StageGlyph kind={stage.icon} className="h-3.5 w-3.5" />
                  </span>
                  {!isLast ? (
                    <span className="mt-1 h-3 w-px bg-border-default" aria-hidden="true" />
                  ) : null}
                </div>
                <span className="pt-1 text-xs font-medium text-ink-primary">
                  {stage.label}
                </span>
              </li>
            );
          })}
        </ol>
      </div>
    );
  }

  // Backend-derived operational status mode (Investigation Workspace)
  const stages = deriveStatusStages(props.status, props.timeline, props.demo);
  return (
    <div
      className={`recovery-path py-1 ${props.className ?? ""}`}
    >
      <ol aria-label="Case recovery stage progress" className="grid grid-cols-5 gap-1.5">
        {stages.map((stage, idx) => {
          const palette = NODE_COLORS[stage.tone];
          const isTerminalFail = stage.state === "failed" || stage.state === "stopped";
          const isPending = stage.state === "pending";
          const isActive = stage.state === "active";
          return (
            <li
              key={stage.id}
              data-state={stage.state}
              aria-current={isActive ? "step" : undefined}
              aria-label={`${stage.label}, ${stage.state}`}
              title={stage.label}
              className="relative flex min-w-0 flex-col gap-1.5"
            >
              <div className="flex items-center gap-1">
                <span
                  className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-full border ${palette.ring} ${palette.bg} ${palette.icon}`}
                >
                  {isPending ? (
                    <Clock className="h-3.5 w-3.5" strokeWidth={2} aria-hidden="true" />
                  ) : isTerminalFail ? (
                    <ShieldAlert className="h-3.5 w-3.5" strokeWidth={2} aria-hidden="true" />
                  ) : (
                    <StageGlyph kind={stage.icon} className="h-3.5 w-3.5" />
                  )}
                </span>
                {idx < stages.length - 1 ? (
                  <span
                    className={`h-0.5 flex-1 rounded-full ${
                      stage.state === "done"
                        ? stage.tone === "coral"
                          ? "bg-coral-border"
                          : stage.tone === "info"
                            ? "bg-info-border"
                            : "bg-accent-border"
                        : "bg-border-subtle"
                    }`}
                    aria-hidden="true"
                  />
                ) : null}
              </div>
              <span
                className={`break-words text-[0.6875rem] leading-tight ${
                  isActive || isPending || isTerminalFail || stage.state === "done"
                    ? `font-medium ${palette.text}`
                    : "text-ink-muted"
                }`}
              >
                {stage.shortLabel}
              </span>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

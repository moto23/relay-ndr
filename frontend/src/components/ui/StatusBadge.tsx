import {
  AlertTriangle,
  Ban,
  CheckCircle2,
  Clock,
  Headphones,
  MessageSquare,
  ShieldAlert,
} from "lucide-react";
import { getStatusMeta, type Tone } from "../../lib/status";

const TONE_CLASSES: Record<Tone, string> = {
  accent: "bg-accent-soft text-accent border-accent-border",
  amber: "bg-amber-soft text-amber border-amber-border",
  coral: "bg-coral-soft text-coral border-coral-border",
  info: "bg-info-soft text-info border-info-border",
  neutral: "bg-surface-elevated text-ink-secondary border-border-default",
};

function StatusIcon({ status }: { status: string }) {
  const cls = "h-3 w-3 shrink-0";
  switch (status) {
    case "verified":
      return <CheckCircle2 className={cls} strokeWidth={2.1} aria-hidden="true" />;
    case "human":
      return <Headphones className={cls} strokeWidth={2.1} aria-hidden="true" />;
    case "stopped":
      return <Ban className={cls} strokeWidth={2.1} aria-hidden="true" />;
    case "rejected":
    case "escalated":
      return <ShieldAlert className={cls} strokeWidth={2.1} aria-hidden="true" />;
    case "handoff":
    case "provider_unavailable":
      return <AlertTriangle className={cls} strokeWidth={2.1} aria-hidden="true" />;
    case "submitted":
    case "queued":
    case "sending":
    case "retry_write":
    case "check":
    case "verifying":
    case "confirm":
      return <Clock className={cls} strokeWidth={2.1} aria-hidden="true" />;
    default:
      return <MessageSquare className={cls} strokeWidth={1.9} aria-hidden="true" />;
  }
}

export function StatusBadge({
  status,
  className = "",
}: {
  status: string;
  className?: string;
}) {
  const meta = getStatusMeta(status);
  return (
    <span
      title={meta.description}
      className={`inline-flex items-center gap-1.5 whitespace-nowrap rounded-full border px-2 py-0.5 text-[0.6875rem] font-medium leading-tight ${TONE_CLASSES[meta.tone]} ${className}`}
    >
      <StatusIcon status={status} />
      <span>{meta.label}</span>
    </span>
  );
}

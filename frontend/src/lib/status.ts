import type { Language } from "../types/api";

export type Tone = "accent" | "amber" | "coral" | "info" | "neutral";

export interface StatusMeta {
  label: string;
  tone: Tone;
  description: string;
  category: "active" | "attention" | "pending" | "verified" | "terminal";
}

export const KNOWN_STATUSES = [
  "open",
  "slot",
  "line",
  "landmark",
  "pin",
  "confirm",
  "human",
  "handoff",
  "provider_unavailable",
  "submitted",
  "verified",
  "rejected",
  "escalated",
  "stopped",
] as const;

export const KNOWN_REASONS = [
  "ADDRESS_ISSUE",
  "FUTURE_DELIVERY_REQUESTED",
  "CUSTOMER_NOT_REACHABLE",
  "COD_NOT_READY",
  "CUSTOMER_REFUSED",
] as const;

export const LANGUAGES: { value: Language; label: string; native: string }[] = [
  { value: "en", label: "English", native: "EN" },
  { value: "hi", label: "Hindi", native: "हिन्दी" },
  { value: "hinglish", label: "Hinglish", native: "Hinglish" },
  { value: "ta", label: "Tamil", native: "தமிழ்" },
];

const STATUS_MAP: Record<string, StatusMeta> = {
  open: {
    label: "Open",
    tone: "info",
    description: "Awaiting customer response.",
    category: "active",
  },
  slot: {
    label: "Collecting slot",
    tone: "info",
    description: "Collecting preferred delivery date and window.",
    category: "active",
  },
  line: {
    label: "Collecting address",
    tone: "info",
    description: "Collecting corrected street address.",
    category: "active",
  },
  landmark: {
    label: "Collecting landmark",
    tone: "info",
    description: "Collecting nearby landmark.",
    category: "active",
  },
  pin: {
    label: "Collecting pincode",
    tone: "info",
    description: "Collecting delivery pincode.",
    category: "active",
  },
  confirm: {
    label: "Awaiting confirmation",
    tone: "amber",
    description: "Proposal shared; waiting for explicit confirmation.",
    category: "active",
  },
  human: {
    label: "Human takeover",
    tone: "accent",
    description: "Automated replies and reminders paused for operator handling.",
    category: "attention",
  },
  handoff: {
    label: "Handoff",
    tone: "amber",
    description: "Escalated to the operations desk for review.",
    category: "attention",
  },
  provider_unavailable: {
    label: "Provider unavailable",
    tone: "amber",
    description: "Model provider unavailable; routed to operations desk.",
    category: "attention",
  },
  submitted: {
    label: "Write-back queued",
    tone: "amber",
    description: "Ledger operation queued. Awaiting carrier verification.",
    category: "pending",
  },
  queued: {
    label: "Queued",
    tone: "amber",
    description: "Waiting for TMS dispatcher pickup.",
    category: "pending",
  },
  sending: {
    label: "Sending",
    tone: "amber",
    description: "Dispatching update to the TMS.",
    category: "pending",
  },
  retry_write: {
    label: "Retrying write",
    tone: "amber",
    description: "Retrying a confirmed non-applied write.",
    category: "pending",
  },
  check: {
    label: "Checking",
    tone: "amber",
    description: "Inspecting remote outcome after ambiguous response.",
    category: "pending",
  },
  verifying: {
    label: "Verifying",
    tone: "amber",
    description: "Reading back carrier state to confirm completion.",
    category: "pending",
  },
  verified: {
    label: "Verified",
    tone: "accent",
    description: "Confirmed via verified ledger operation.",
    category: "verified",
  },
  rejected: {
    label: "Rejected",
    tone: "coral",
    description: "Carrier rejected the operation. Operator review required.",
    category: "terminal",
  },
  escalated: {
    label: "Escalated",
    tone: "coral",
    description: "Ledger could not verify outcome. Operator review required.",
    category: "terminal",
  },
  stopped: {
    label: "Opted out (STOP)",
    tone: "coral",
    description: "Contact suppressed. Automated and manual outreach disabled.",
    category: "terminal",
  },
};

export function getStatusMeta(status: string): StatusMeta {
  return (
    STATUS_MAP[status] ?? {
      label: humanizeToken(status),
      tone: "neutral",
      description: "Recorded workflow state.",
      category: "active",
    }
  );
}

const REASON_LABELS: Record<string, string> = {
  ADDRESS_ISSUE: "Address issue",
  FUTURE_DELIVERY_REQUESTED: "Future delivery requested",
  CUSTOMER_NOT_REACHABLE: "Customer not reachable",
  COD_NOT_READY: "COD not ready",
  CUSTOMER_REFUSED: "Customer refused",
};

export function formatReason(reason: string): string {
  return REASON_LABELS[reason] ?? humanizeToken(reason);
}

const ACTION_LABELS: Record<string, string> = {
  reattempt: "Re-attempt delivery",
  prepaid: "Switch to prepaid",
  return_to_origin: "Return to origin (RTO)",
  correct_address: "Address correction",
  takeover: "Human takeover",
  opt_out: "Customer opt-out",
};

export function formatAction(action: string): string {
  return ACTION_LABELS[action] ?? humanizeToken(action);
}

export function formatLanguage(language: string): string {
  const match = LANGUAGES.find((l) => l.value === language);
  return match ? `${match.label} (${match.native})` : humanizeToken(language);
}

export function formatLanguageShort(language: string): string {
  const match = LANGUAGES.find((l) => l.value === language);
  return match ? match.native : language.toUpperCase();
}

const ACRONYMS = new Set(["tms", "ndr", "rto", "cod", "awb", "otp", "api", "uuid"]);

export function humanizeToken(value: string): string {
  if (!value) return "Unknown";
  const words = value.replaceAll("_", " ").toLowerCase().split(/\s+/);
  return words
    .map((word, index) => {
      if (ACRONYMS.has(word)) return word.toUpperCase();
      if (index === 0) return word.replace(/^\w/, (ch) => ch.toUpperCase());
      return word;
    })
    .join(" ");
}

export const PENDING_LEDGER_STATES = new Set([
  "queued",
  "sending",
  "retry_write",
  "check",
  "verifying",
]);

export function canTakeOver(status: string): boolean {
  return [
    "open",
    "slot",
    "line",
    "landmark",
    "pin",
    "confirm",
    "handoff",
    "escalated",
    "rejected",
    "provider_unavailable",
  ].includes(status);
}

export function isAttentionStatus(status: string): boolean {
  return ["handoff", "provider_unavailable", "rejected", "escalated"].includes(
    status,
  );
}

export function shipmentName(awb: string, reviewer: boolean): string {
  const sample = reviewer && /^SYNTHETIC-(\d+)$/.exec(awb);
  return sample ? `Shipment ${sample[1]?.padStart(2, "0")}` : awb;
}

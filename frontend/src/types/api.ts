/**
 * TypeScript contract generated strictly from docs/frontend-openapi.json.
 * Keep in sync when docs/frontend-openapi.json changes.
 */

export type Language = "en" | "hi" | "hinglish" | "ta";

export type Role = "operator" | "viewer";

export type LedgerState =
  | "queued"
  | "sending"
  | "retry_write"
  | "check"
  | "verifying"
  | "verified"
  | "rejected"
  | "escalated";

export type Slot = "morning" | "afternoon" | "evening";

export type ManualActionKind = "reattempt" | "prepaid" | "return_to_origin";

export interface Identity {
  role: Role;
  demo: boolean;
}

export interface Metrics {
  demo: boolean;
  cases: number;
  contacted: number;
  resolved: number;
  rescued: number;
  rescued_pct: number | null;
  mean_resolution_seconds: number | null;
  median_resolution_seconds: number | null;
  timed_cases: number;
}

export interface CaseSummary {
  id: string;
  ndr_id: string;
  awb: string;
  brand: string;
  language: Language;
  reason: string;
  status: string;
  opened_at: string | null;
}

export interface CasePage {
  demo: boolean;
  items: CaseSummary[];
  total: number;
  offset: number;
  limit: number;
}

export interface Turn {
  role: "customer" | "assistant" | "operator";
  text: string;
}

export interface TimelineItem {
  at: string;
  action: string;
  state: string;
  reason: string;
  key: string | null;
}

export interface CaseDetail extends CaseSummary {
  demo: boolean;
  history: Turn[];
  timeline: TimelineItem[];
  taken_over_at: string | null;
  allowed_manual_actions: string[];
  reply_options: string[];
}

export interface ReattemptCommand {
  kind: "reattempt";
  day: string;
  slot: Slot;
}

export interface DispositionCommand {
  kind: "prepaid" | "return_to_origin";
}

export type ManualCommand = ReattemptCommand | DispositionCommand;

export interface ManualRequest {
  customer_confirmed: true;
  command: ManualCommand;
}

export interface ManualResult {
  operation_id: string;
  state: LedgerState;
}

export interface Access {
  access_token: string;
}

export interface Chat {
  demo: boolean;
  id: string;
  status: string;
  history: Turn[];
}

export interface MessageIn {
  text: string;
}

export interface MessageResult {
  status: string;
  messages: string[];
}

export interface CaseFilters {
  status?: string;
  reason?: string;
  brand?: string;
  language?: Language;
  offset?: number;
  limit?: number;
}

export interface ErrorResponse {
  detail: string;
}

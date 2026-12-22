import type {
  Access,
  CaseDetail,
  CaseFilters,
  CasePage,
  Chat,
  Identity,
  ManualRequest,
  ManualResult,
  MessageResult,
  Metrics,
} from "../types/api";

const BASE = "/api/frontend";

export class ApiError extends Error {
  readonly status: number;
  readonly detail: string;
  readonly recovery: string;

  constructor(status: number, detail: string) {
    super(detail);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
    this.recovery = recoveryHint(status);
  }
}

function recoveryHint(status: number): string {
  switch (status) {
    case 0:
      return "Check your network connection and confirm the API server is reachable, then try again.";
    case 401:
      return "Enter a valid operations bearer token to continue.";
    case 403:
      return "Sign in with an operator token to perform this action.";
    case 404:
      return "Verify the case ID and confirm your token has not expired or been rotated.";
    case 409:
      return "Refresh the case to load the latest state before trying again.";
    case 422:
      return "Review the submitted values and adjust any invalid fields.";
    case 429:
      return "For a new workspace, try again in a minute. If your action limit is reached, start a new session.";
    case 503:
      return "The frontend API is disabled or unavailable. Check server configuration and retry.";
    default:
      return "Retry the request. If the issue persists, check API health.";
  }
}

async function parseErrorDetail(response: Response): Promise<string> {
  try {
    const data: unknown = await response.json();
    if (
      data &&
      typeof data === "object" &&
      "detail" in data &&
      typeof (data as { detail: unknown }).detail === "string"
    ) {
      return (data as { detail: string }).detail;
    }
  } catch {
    // Non-JSON error body; fall through to generic status text.
  }
  if (response.status === 401) return "Authentication required.";
  if (response.status === 403) return "Insufficient role for this action.";
  if (response.status === 404) return "Requested record or session is unavailable.";
  if (response.status === 409) return "Action conflicts with the current case state.";
  if (response.status === 422) return "Submitted input did not pass validation.";
  if (response.status === 503) return "Operations API is currently unavailable.";
  return `Request failed with status ${response.status}.`;
}

interface RequestOptions {
  method?: "GET" | "POST" | "DELETE";
  token?: string;
  body?: unknown;
  reviewer?: "start" | "resume";
  idempotencyKey?: string;
  signal?: AbortSignal;
}

async function request<T>(path: string, options: RequestOptions): Promise<T> {
  const headers: Record<string, string> = {
    Accept: "application/json",
  };
  if (options.token && /^workspace\.[0-9a-f]{32}$/.test(options.token)) {
    headers["X-Relay-Session"] = options.token.slice(10);
  } else if (options.token) {
    headers.Authorization = `Bearer ${options.token}`;
  }
  if (options.reviewer) {
    headers["X-Relay-Review"] = "1";
    headers["X-Relay-Browser"] = options.reviewer;
  }
  if (options.body !== undefined) {
    headers["Content-Type"] = "application/json";
  }
  if (options.idempotencyKey) {
    headers["Idempotency-Key"] = options.idempotencyKey;
  }

  let response: Response;
  try {
    response = await fetch(`${BASE}${path}`, {
      method: options.method ?? "GET",
      headers,
      body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
      cache: "no-store",
      credentials: "same-origin",
      signal: options.signal,
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      throw err;
    }
    throw new ApiError(0, "Unable to reach the RelayNDR API.");
  }

  if (!response.ok) {
    const detail = await parseErrorDetail(response);
    throw new ApiError(response.status, detail);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export function fetchIdentity(token: string, signal?: AbortSignal) {
  return request<Identity>("/identity", { token, signal });
}

export function fetchReviewerAvailability(signal?: AbortSignal) {
  return request<{ enabled: boolean }>("/reviewer", { signal });
}

export function endReviewer(token: string) {
  return request<void>("/reviewer", { method: "DELETE", token });
}

export function postReviewerSession(mode: "start" | "resume" = "start") {
  return request<Access & { expires_at: string }>("/reviewer", {
    method: "POST",
    reviewer: mode,
  });
}

export function fetchMetrics(token: string, signal?: AbortSignal) {
  return request<Metrics>("/metrics", { token, signal });
}

export function fetchCases(
  token: string,
  filters: CaseFilters = {},
  signal?: AbortSignal,
) {
  const params = new URLSearchParams();
  if (filters.status) params.set("status", filters.status);
  if (filters.reason) params.set("reason", filters.reason);
  if (filters.brand) params.set("brand", filters.brand);
  if (filters.language) params.set("language", filters.language);
  params.set("offset", String(filters.offset ?? 0));
  params.set("limit", String(filters.limit ?? 25));
  const query = params.toString();
  return request<CasePage>(`/cases?${query}`, { token, signal });
}

export function fetchCaseDetail(
  token: string,
  caseId: string,
  signal?: AbortSignal,
) {
  return request<CaseDetail>(`/cases/${encodeURIComponent(caseId)}`, {
    token,
    signal,
  });
}

export function postTakeover(token: string, caseId: string) {
  return request<void>(`/cases/${encodeURIComponent(caseId)}/takeover`, {
    method: "POST",
    token,
  });
}

export function postOperatorReply(
  token: string,
  caseId: string,
  idempotencyKey: string,
  text: string,
) {
  return request<void>(`/cases/${encodeURIComponent(caseId)}/replies`, {
    method: "POST",
    token,
    body: { text },
    idempotencyKey,
  });
}

export function postResolveCase(
  token: string,
  caseId: string,
  idempotencyKey: string,
  body: ManualRequest,
) {
  return request<ManualResult>(`/cases/${encodeURIComponent(caseId)}/resolve`, {
    method: "POST",
    token,
    body,
    idempotencyKey,
  });
}

export function postCustomerAccess(token: string, caseId: string) {
  return request<Access>(`/cases/${encodeURIComponent(caseId)}/customer-access`, {
    method: "POST",
    token,
  });
}

export function fetchChat(
  customerToken: string,
  caseId: string,
  signal?: AbortSignal,
) {
  return request<Chat>(`/chat/${encodeURIComponent(caseId)}`, {
    token: customerToken,
    signal,
  });
}

export function postChatMessage(
  customerToken: string,
  caseId: string,
  idempotencyKey: string,
  text: string,
) {
  return request<MessageResult>(
    `/chat/${encodeURIComponent(caseId)}/messages`,
    {
      method: "POST",
      token: customerToken,
      body: { text },
      idempotencyKey,
    },
  );
}

import { AlertCircle, RefreshCw } from "lucide-react";
import { ApiError } from "../../lib/api";
import { Button } from "./Button";

interface ErrorBannerProps {
  error: unknown;
  title?: string;
  onRetry?: () => void;
  retryLabel?: string;
  onSignOut?: () => void;
  className?: string;
}

export function ErrorBanner({
  error,
  title,
  onRetry,
  retryLabel = "Try again",
  onSignOut,
  className = "",
}: ErrorBannerProps) {
  const isApi = error instanceof ApiError;
  const heading =
    title ?? (isApi && error.status > 0 ? `Request failed (${error.status})` : "Unable to load data");
  const detail =
    error instanceof Error ? error.message : "An unexpected error occurred.";
  const recovery = isApi
    ? error.recovery
    : "Check your connection and retry the action.";
  const showReauth = isApi && error.status === 401 && onSignOut;

  return (
    <div
      role="alert"
      className={`flex flex-col gap-3 rounded-[var(--radius-card)] border border-coral-border bg-coral-soft p-4 sm:flex-row sm:items-start sm:justify-between ${className}`}
    >
      <div className="flex min-w-0 items-start gap-3">
        <AlertCircle
          className="mt-0.5 h-4 w-4 shrink-0 text-coral"
          strokeWidth={2}
          aria-hidden="true"
        />
        <div className="min-w-0 space-y-1">
          <p className="text-sm font-semibold text-ink-primary">{heading}</p>
          <p className="break-words text-sm text-ink-primary/90">{detail}</p>
          <p className="text-xs text-ink-secondary">{recovery}</p>
        </div>
      </div>
      <div className="flex shrink-0 items-center gap-2 sm:ps-3">
        {showReauth ? (
          <Button variant="secondary" size="sm" onClick={onSignOut}>
            Sign in again
          </Button>
        ) : null}
        {onRetry ? (
          <Button
            variant="secondary"
            size="sm"
            onClick={onRetry}
            icon={<RefreshCw className="h-3.5 w-3.5" strokeWidth={2} />}
          >
            {retryLabel}
          </Button>
        ) : null}
      </div>
    </div>
  );
}

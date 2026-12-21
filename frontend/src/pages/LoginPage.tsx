import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowLeft,
  ArrowRight,
  Eye,
  EyeOff,
  KeyRound,
  Lock,
  MessageCircle,
  ShieldCheck,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import {
  ApiError,
  fetchReviewerAvailability,
  postReviewerSession,
} from "../lib/api";
import { BrandMark } from "../components/BrandMark";
import { Button } from "../components/ui/Button";
import { ErrorBanner } from "../components/ui/ErrorBanner";

export function LoginPage() {
  const { signIn } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [tokenInput, setTokenInput] = useState("");
  const [showToken, setShowToken] = useState(false);
  const [loading, setLoading] = useState(false);
  const [openingDemo, setOpeningDemo] = useState(false);
  const [fieldError, setFieldError] = useState<string | null>(null);
  const [authError, setAuthError] = useState<unknown>(null);

  const availability = useQuery({
    queryKey: ["reviewer-availability"],
    queryFn: ({ signal }) => fetchReviewerAvailability(signal),
    retry: false,
  });

  const reviewerEnabled = availability.data?.enabled === true;

  const fromState = (location.state as { from?: string } | null)?.from;
  const destination =
    typeof fromState === "string" && fromState.startsWith("/") && fromState !== "/login"
      ? fromState
      : "/console";

  async function openSampleWorkspace() {
    setOpeningDemo(true);
    setAuthError(null);
    setFieldError(null);
    try {
      const session = await postReviewerSession();
      await signIn(session.access_token, session.expires_at);
      navigate("/console", { replace: true });
    } catch (err) {
      setAuthError(err);
    } finally {
      setOpeningDemo(false);
    }
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFieldError(null);
    setAuthError(null);

    const cleaned = tokenInput.trim();
    if (!cleaned) {
      setFieldError("Paste an operations bearer token before signing in.");
      return;
    }

    setLoading(true);
    try {
      await signIn(cleaned);
      setTokenInput("");
      navigate(destination, { replace: true });
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        setAuthError(
          new ApiError(
            401,
            "The supplied bearer token was rejected by /api/frontend/identity.",
          ),
        );
      } else {
        setAuthError(err);
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="entrance-lighting flex min-h-dvh flex-col">
      <header className="mx-auto flex h-16 w-full max-w-5xl items-center justify-between px-5 sm:px-8">
        <Link
          to="/"
          className="inline-flex items-center gap-2 text-sm font-medium text-ink-secondary no-underline transition-colors hover:text-ink-primary"
        >
          <ArrowLeft className="h-4 w-4" strokeWidth={1.9} aria-hidden="true" />
          <span>Back to RelayNDR</span>
        </Link>
        <Link
          to="/chat"
          className="inline-flex items-center gap-1.5 text-xs font-medium text-ink-secondary no-underline transition-colors hover:text-ink-primary"
        >
          <MessageCircle className="h-3.5 w-3.5 text-accent" strokeWidth={1.9} aria-hidden="true" />
          <span>Customer chat</span>
        </Link>
      </header>

      <main className="mx-auto flex w-full max-w-md flex-1 flex-col justify-center px-5 pb-14">
        <div className="mb-6 flex items-center gap-3">
          <BrandMark size={32} />
          <div>
            <h1 className="text-lg font-semibold tracking-[-0.02em] text-ink-primary">
              Operator sign in
            </h1>
            <p className="text-xs text-ink-secondary">
              Access your assigned RelayNDR operations source
            </p>
          </div>
        </div>

        <section
          aria-labelledby="signin-heading"
          className="rounded-[var(--radius-panel)] border border-border-default bg-surface p-6 shadow-[var(--shadow-surface)]"
        >
          <h2 id="signin-heading" className="sr-only">
            Sign in with operations bearer token
          </h2>

          {authError ? <ErrorBanner error={authError} className="mb-4" /> : null}

          <form onSubmit={handleSubmit} noValidate className="space-y-4">
            <div>
              <label
                htmlFor="ops-token-input"
                className="mb-1.5 flex items-center gap-1.5 text-xs font-medium text-ink-primary"
              >
                <KeyRound className="h-3.5 w-3.5 text-ink-muted" strokeWidth={1.85} aria-hidden="true" />
                <span>Operations bearer token</span>
              </label>
              <div className="relative">
                <input
                  id="ops-token-input"
                  name="operations_token"
                  type={showToken ? "text" : "password"}
                  autoComplete="off"
                  spellCheck={false}
                  value={tokenInput}
                  onChange={(e) => {
                    setTokenInput(e.target.value);
                    if (fieldError) setFieldError(null);
                  }}
                  aria-invalid={fieldError ? true : undefined}
                  aria-describedby={
                    fieldError ? "ops-token-error ops-token-help" : "ops-token-help"
                  }
                  placeholder="Minimum 32-character bearer token"
                  className="h-10 w-full rounded-[var(--radius-control)] border border-border-control bg-canvas px-3.5 pe-10 font-mono text-base text-ink-primary placeholder:font-sans placeholder:text-ink-muted focus:border-accent sm:text-sm"
                />
                <button
                  type="button"
                  onClick={() => setShowToken((prev) => !prev)}
                  aria-label={showToken ? "Hide token" : "Show token"}
                  className="btn-press absolute inset-y-1 end-1 inline-flex w-8 cursor-pointer items-center justify-center rounded-[var(--radius-control)] text-ink-secondary hover:bg-surface-hover hover:text-ink-primary"
                >
                  {showToken ? (
                    <EyeOff className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />
                  ) : (
                    <Eye className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />
                  )}
                </button>
              </div>
              {fieldError ? (
                <p id="ops-token-error" role="alert" className="mt-1.5 text-xs font-medium text-coral">
                  {fieldError}
                </p>
              ) : null}
              <p
                id="ops-token-help"
                className="mt-2 flex items-start gap-1.5 text-[0.6875rem] leading-relaxed text-ink-muted"
              >
                <Lock className="mt-0.5 h-3 w-3 shrink-0" strokeWidth={1.85} aria-hidden="true" />
                <span>
                  Held in memory only and cleared on sign-out or reload. Never
                  placed in URLs or browser storage.
                </span>
              </p>
            </div>

            <Button
              type="submit"
              variant="primary"
              loading={loading}
              disabled={openingDemo}
              className="w-full"
              icon={<ShieldCheck className="h-4 w-4" strokeWidth={1.9} />}
            >
              {loading ? "Verifying token…" : "Sign in to console"}
            </Button>
          </form>

          {reviewerEnabled ? (
            <div className="mt-5 border-t border-border-subtle pt-4">
              <div className="flex flex-col gap-2">
                <p className="text-xs text-ink-secondary">
                  Reviewing without credentials?
                </p>
                <Button
                  variant="secondary"
                  className="w-full"
                  loading={openingDemo}
                  disabled={loading || openingDemo}
                  onClick={() => void openSampleWorkspace()}
                >
                  <span>Explore platform</span>
                  {!openingDemo ? (
                    <ArrowRight className="h-3.5 w-3.5" strokeWidth={2} aria-hidden="true" />
                  ) : null}
                </Button>
                <p className="text-[0.6875rem] text-ink-muted">
                  Sample workspace — no real shipments are affected.
                </p>
              </div>
            </div>
          ) : null}
        </section>
      </main>
    </div>
  );
}

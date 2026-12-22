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
    typeof fromState === "string" && /^\/(console|cases|workspace(?:\/[a-f0-9-]+)?)$/.test(fromState)
      ? fromState
      : "/console";

  async function openWorkspace() {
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
      setFieldError("Enter your access token to sign in.");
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
            "Check your access token and try again.",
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
              {reviewerEnabled ? "Open the recovery console" : "Operator sign in"}
            </h1>
            <p className="text-xs text-ink-secondary">
              {reviewerEnabled ? "Explore 20 shipments without an access token." : "Access your operations workspace"}
            </p>
          </div>
        </div>

        <section
          aria-labelledby="signin-heading"
          className="rounded-[var(--radius-panel)] border border-border-default bg-surface p-6 shadow-[var(--shadow-surface)]"
        >
          <h2 id="signin-heading" className="sr-only">
            Operations access
          </h2>

          {authError ? <ErrorBanner error={authError} className="mb-4" /> : null}

          {reviewerEnabled && (
            <div className="mb-5 space-y-3">
              <Button className="w-full" loading={openingDemo} disabled={loading || openingDemo}
                onClick={() => void openWorkspace()}>
                Explore platform <ArrowRight size={16} />
              </Button>
              <p className="text-xs leading-relaxed text-ink-secondary">
                Your private session lasts 45 minutes. Delivery changes are simulated.
              </p>
            </div>
          )}
          <details key={String(reviewerEnabled)} open={!reviewerEnabled}
            className={reviewerEnabled ? "border-t border-border-subtle pt-4" : ""}>
            <summary className={reviewerEnabled ? "cursor-pointer text-sm font-medium text-accent" : "hidden"}>
              Sign in with an operator token
            </summary>
          <form onSubmit={handleSubmit} noValidate className="mt-4 space-y-4">
            <div>
              <label
                htmlFor="ops-token-input"
                className="mb-1.5 flex items-center gap-1.5 text-xs font-medium text-ink-primary"
              >
                <KeyRound className="h-3.5 w-3.5 text-ink-muted" strokeWidth={1.85} aria-hidden="true" />
                <span>Access token</span>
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
                  placeholder="Enter your access token"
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
                  Your token stays in memory until you reload or sign out.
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

          </details>
        </section>
      </main>
    </div>
  );
}

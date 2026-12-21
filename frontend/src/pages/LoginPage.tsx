import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { motion, useReducedMotion } from "motion/react";
import {
  ArrowRight,
  Eye,
  EyeOff,
  KeyRound,
  Lock,
  MessageCircle,
  ShieldCheck,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { ApiError, fetchReviewerAvailability, postReviewerSession } from "../lib/api";
import { BrandMark } from "../components/BrandMark";
import { Button } from "../components/ui/Button";
import { ErrorBanner } from "../components/ui/ErrorBanner";

export function LoginPage() {
  const { signIn } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const reducedMotion = useReducedMotion();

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

  async function openDemo() {
    setOpeningDemo(true);
    setAuthError(null);
    setFieldError(null);
    try {
      const session = await postReviewerSession();
      await signIn(session.access_token, session.expires_at);
      navigate("/", { replace: true });
    } catch (err) {
      setAuthError(err);
    } finally {
      setOpeningDemo(false);
    }
  }

  const from =
    (location.state as { from?: string } | null)?.from &&
    typeof (location.state as { from?: string } | null)?.from === "string"
      ? (location.state as { from: string }).from
      : "/";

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
      navigate(from, { replace: true });
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        setAuthError(new ApiError(401, "The supplied bearer token was rejected by /api/frontend/identity."));
      } else {
        setAuthError(err);
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex min-h-dvh flex-col justify-center bg-canvas px-4 py-10 sm:px-6">
      <div className="mx-auto w-full max-w-md">
        <motion.div
          initial={reducedMotion ? false : { opacity: 0, y: 10 }}
          animate={reducedMotion ? { opacity: 1 } : { opacity: 1, y: 0 }}
          transition={{ duration: 0.28, ease: [0.2, 0, 0, 1] }}
        >
          <div className="mb-6 flex items-center gap-3">
            <BrandMark size={34} />
            <div>
              <h1 className="text-xl font-semibold tracking-[-0.02em] text-ink-primary">
                RelayNDR
              </h1>
              <p className="text-sm text-ink-secondary">
                Delivery recovery operations console
              </p>
            </div>
          </div>

          <section
            aria-labelledby="signin-heading"
            className="rounded-[var(--radius-panel)] border border-border-default bg-surface p-6 shadow-[var(--shadow-card)]"
          >
            {availability.data?.enabled ? (
              <div className="mb-5 space-y-3 border-b border-border-subtle pb-5">
                <Button
                  variant="primary"
                  className="w-full"
                  loading={openingDemo}
                  disabled={loading || openingDemo}
                  onClick={() => void openDemo()}
                >
                  Open synthetic demo
                </Button>
                <p className="text-xs text-ink-secondary">
                  Explore three private sample cases for 45 minutes. Use fictional details in chat.
                </p>
              </div>
            ) : null}
            <div className="mb-5">
              <h2
                id="signin-heading"
                className="text-base font-semibold text-ink-primary"
              >
                Sign in with operations token
              </h2>
              <p className="mt-1 text-sm leading-relaxed text-ink-secondary">
                Enter the operator or viewer access token from your administrator.
              </p>
            </div>

            {authError ? <ErrorBanner error={authError} className="mb-4" /> : null}

            <form onSubmit={handleSubmit} noValidate className="space-y-4">
              <div>
                <label
                  htmlFor="ops-token-input"
                  className="mb-1.5 flex items-center gap-1.5 text-sm font-medium text-ink-primary"
                >
                  <KeyRound className="h-3.5 w-3.5 text-ink-muted" strokeWidth={1.75} aria-hidden="true" />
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
                    className="h-11 w-full rounded-[var(--radius-control)] border border-border-control bg-canvas px-3.5 pe-11 font-mono text-base text-ink-primary placeholder:font-sans placeholder:text-ink-muted focus:border-accent sm:text-sm"
                  />
                  <button
                    type="button"
                    onClick={() => setShowToken((prev) => !prev)}
                    aria-label={showToken ? "Hide token" : "Show token"}
                    className="btn-press absolute inset-y-1 end-1 inline-flex w-9 cursor-pointer items-center justify-center rounded-[var(--radius-control)] text-ink-secondary hover:bg-surface-hover hover:text-ink-primary"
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
                <p id="ops-token-help" className="mt-2 flex items-start gap-1.5 text-xs leading-relaxed text-ink-muted">
                  <Lock className="mt-0.5 h-3.5 w-3.5 shrink-0" strokeWidth={1.75} aria-hidden="true" />
                  <span>
                    Stored in memory only and cleared on sign-out or page reload. Never placed in URLs or browser storage.
                  </span>
                </p>
              </div>

              <Button
                type="submit"
                variant="primary"
                loading={loading}
                disabled={openingDemo}
                className="w-full"
                icon={<ShieldCheck className="h-4 w-4" strokeWidth={2} />}
              >
                {loading ? "Verifying token…" : "Verify and enter console"}
              </Button>
            </form>

            <div className="mt-5 border-t border-border-subtle pt-4">
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-ink-secondary">
                <span>Have a shipment customer token instead?</span>
                <Link
                  to="/chat"
                  className="inline-flex items-center gap-1 font-medium text-accent hover:text-accent-bright"
                >
                  <MessageCircle className="h-3.5 w-3.5" strokeWidth={2} aria-hidden="true" />
                  <span>Open customer chat</span>
                  <ArrowRight className="h-3.5 w-3.5" strokeWidth={2} aria-hidden="true" />
                </Link>
              </div>
            </div>
          </section>

        </motion.div>
      </div>
    </div>
  );
}

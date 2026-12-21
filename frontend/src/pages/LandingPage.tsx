import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  motion,
  useReducedMotion,
  useScroll,
  useTransform,
} from "motion/react";
import {
  AlertCircle,
  ArrowDown,
  ArrowRight,
  Ban,
  CheckCheck,
  CheckCircle2,
  Clock,
  ExternalLink,
  Headphones,
  Loader2,
  Lock,
  MapPinOff,
  Menu,
  MessageSquare,
  PhoneOff,
  ShieldCheck,
  UserCheck,
  Wallet,
  Workflow,
  X,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import {
  ApiError,
  fetchReviewerAvailability,
  postReviewerSession,
} from "../lib/api";
import { BrandMark } from "../components/BrandMark";
import { HeroSceneSlot } from "../components/landing/HeroSceneSlot";

const REPO_URL = "https://github.com/moto23/relay-ndr";

const RECOVERY_STEPS = [
  {
    step: "01",
    title: "NDR event",
    description:
      "Paginated failed-delivery events enter the pipeline with duplicate suppression and clean shipment identities.",
    tone: "coral" as const,
    icon: AlertCircle,
  },
  {
    step: "02",
    title: "AI conversation",
    description:
      "Outreach opens in English, Hindi, Hinglish, or Tamil using masked language cues and bounded prompts.",
    tone: "info" as const,
    icon: MessageSquare,
  },
  {
    step: "03",
    title: "Customer confirmation",
    description:
      "The customer chooses a delivery slot, corrected address, or prepaid switch and explicitly confirms before anything mutates.",
    tone: "amber" as const,
    icon: UserCheck,
  },
  {
    step: "04",
    title: "TMS update",
    description:
      "Confirmed commands submit through a durable operation ledger with stable idempotency keys and bounded retries.",
    tone: "amber" as const,
    icon: Workflow,
  },
  {
    step: "05",
    title: "Verified action",
    description:
      "Carrier state is read back before completion is reported. Ambiguous outcomes escalate instead of guessing success.",
    tone: "accent" as const,
    icon: CheckCircle2,
  },
];

const PROBLEM_STATS = [
  {
    value: "~18%",
    label: "First-attempt COD failures",
    detail: "Reported baseline across pilot cash-on-delivery shipments.",
  },
  {
    value: "31%",
    label: "Baseline RTO rate",
    detail: "Pilot brands target bringing returns below 24% within four weeks.",
  },
  {
    value: "₹150–200",
    label: "Cost per returned order",
    detail: "Two-way freight loss incurred whenever a parcel heads back to origin.",
  },
  {
    value: "~35%",
    label: "Manual reach rate",
    detail: "Customers reached by a 40-person desk calling from spreadsheets.",
  },
];

const FAILURE_MODES = [
  {
    icon: PhoneOff,
    title: "Unreachable customers",
    body: "Missed doorbells and muted calls leave parcels stalled past the courier’s next-run cutoff before anyone follows up.",
  },
  {
    icon: MapPinOff,
    title: "Incorrect addresses",
    body: "Missing house numbers, vague landmarks, and unserviceable pincodes send riders back to the hub unnecessarily.",
  },
  {
    icon: Wallet,
    title: "Cash not ready & refusals",
    body: "Unprepared COD payments turn recoverable orders into returns when customers are not offered a clear prepaid option.",
  },
];

const CAPABILITIES = [
  {
    title: "Four-language outreach",
    body: "Native Devanagari Hindi, native Tamil, Hinglish, and English with safe bidirectional rendering and zero raw data leakage.",
  },
  {
    title: "Permanent STOP suppression",
    body: "Opt-out phrases halt automated messaging immediately across the contact and record suppression in the ledger.",
  },
  {
    title: "Idempotent operation ledger",
    body: "Every confirmed resolution carries a durable UUID key so retries and restarts never double-schedule a courier.",
  },
  {
    title: "Brand policy guardrails",
    body: "Snapshot policies constrain tone, permitted languages, allowed recovery actions, and prohibited promises deterministically.",
  },
  {
    title: "One-click human takeover",
    body: "Operators freeze automated replies and reminders instantly while continuing to see inbound customer messages.",
  },
  {
    title: "Isolated evaluation surface",
    body: "Dedicated evaluator routing and sample reviewer workspaces keep testing strictly separated from live operations.",
  },
];

const STEP_TONE_CLASSES = {
  coral: "border-[#E88C86]/45 bg-[#E88C86]/14 text-[#8A2E2A]",
  info: "border-[#214745]/30 bg-[#214745]/10 text-[#183836]",
  amber: "border-[#9C6B21]/35 bg-[#E5B76C]/22 text-[#6B4712]",
  accent: "border-[#214745]/45 bg-[#A5D4C2]/55 text-[#102C2D]",
};

export function LandingPage() {
  const { signIn, identity } = useAuth();
  const navigate = useNavigate();
  const reducedMotion = useReducedMotion();

  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  const [launching, setLaunching] = useState(false);
  const [launchError, setLaunchError] = useState<string | null>(null);

  const journeyRef = useRef<HTMLDivElement>(null);
  const topSentinelRef = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({
    target: journeyRef,
    offset: ["start 80%", "end 45%"],
  });
  const railScale = useTransform(scrollYProgress, [0, 1], [0.06, 1]);

  const availability = useQuery({
    queryKey: ["reviewer-availability"],
    queryFn: ({ signal }) => fetchReviewerAvailability(signal),
    retry: false,
  });

  useEffect(() => {
    document.title = "RelayNDR — Delivery Recovery Intelligence";
  }, []);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 12);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    let observer: IntersectionObserver | undefined;
    if (topSentinelRef.current && typeof IntersectionObserver !== "undefined") {
      observer = new IntersectionObserver(
        (entries) => {
          const entry = entries[0];
          if (entry) setScrolled(!entry.isIntersecting);
        },
        { threshold: 1 },
      );
      observer.observe(topSentinelRef.current);
    }
    return () => {
      window.removeEventListener("scroll", onScroll);
      observer?.disconnect();
    };
  }, []);

  async function handleExplore() {
    setLaunchError(null);
    if (identity) {
      navigate("/console");
      return;
    }
    if (availability.data?.enabled === false) {
      navigate("/login");
      return;
    }
    setLaunching(true);
    try {
      const session = await postReviewerSession();
      await signIn(session.access_token, session.expires_at);
      navigate("/console");
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) {
        navigate("/login");
        return;
      }
      if (err instanceof ApiError) {
        setLaunchError(`${err.detail} ${err.recovery}`);
      } else {
        setLaunchError("Unable to open the sample workspace right now. Try again in a moment.");
      }
    } finally {
      setLaunching(false);
    }
  }

  return (
    <div className="relative min-h-dvh bg-forest text-ivory">
      <a
        href="#main-landing"
        className="sr-only focus:not-sr-only focus:fixed focus:start-4 focus:top-4 focus:z-50 focus:rounded-[var(--radius-control)] focus:bg-mint focus:px-4 focus:py-2 focus:text-sm focus:font-semibold focus:text-mint-ink"
      >
        Skip to content
      </a>

      <div ref={topSentinelRef} className="pointer-events-none absolute top-0 h-3 w-full" aria-hidden="true" />

      {/* Public navigation */}
      <header
        className={`sticky top-0 z-40 transition-colors duration-200 ${
          scrolled
            ? "border-b border-forest-line bg-forest-deep"
            : "border-b border-forest-line/40 bg-forest"
        }`}
      >
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between gap-4 px-5 sm:px-8">
          <Link
            to="/"
            className="flex shrink-0 items-center gap-2.5 text-ivory no-underline"
          >
            <BrandMark size={28} />
            <span className="text-[0.9375rem] font-semibold tracking-[-0.02em]">
              RelayNDR
            </span>
          </Link>

          <nav
            aria-label="Site navigation"
            className="hidden items-center gap-7 md:flex"
          >
            <a
              href="#product"
              className="text-[0.8125rem] font-medium text-[#CFE0DA] no-underline transition-colors hover:text-ivory"
            >
              Product
            </a>
            <a
              href="#how-it-works"
              className="text-[0.8125rem] font-medium text-[#CFE0DA] no-underline transition-colors hover:text-ivory"
            >
              How it works
            </a>
            <a
              href="#capabilities"
              className="text-[0.8125rem] font-medium text-[#CFE0DA] no-underline transition-colors hover:text-ivory"
            >
              Capabilities
            </a>
          </nav>

          <div className="hidden items-center gap-3 md:flex">
            <Link
              to={identity ? "/console" : "/login"}
              className="px-3 py-2 text-[0.8125rem] font-medium text-[#DCE9E3] no-underline transition-colors hover:text-ivory"
            >
              {identity ? "Console" : "Sign in"}
            </Link>
            <button
              type="button"
              onClick={() => void handleExplore()}
              disabled={launching}
              className="btn-press inline-flex h-9 cursor-pointer items-center gap-1.5 rounded-full bg-mint px-4 text-[0.8125rem] font-semibold text-mint-ink hover:bg-mint-bright disabled:cursor-not-allowed disabled:opacity-70"
            >
              {launching ? (
                <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
              ) : null}
              <span>{launching ? "Opening…" : "Explore platform"}</span>
            </button>
          </div>

          <button
            type="button"
            onClick={() => setMobileNavOpen((prev) => !prev)}
            aria-expanded={mobileNavOpen}
            aria-controls="public-mobile-nav"
            aria-label={mobileNavOpen ? "Close menu" : "Open menu"}
            className="btn-press inline-flex h-9 w-9 cursor-pointer items-center justify-center rounded-[var(--radius-control)] border border-forest-line text-ivory md:hidden"
          >
            {mobileNavOpen ? <X className="h-4.5 w-4.5" /> : <Menu className="h-4.5 w-4.5" />}
          </button>
        </div>

        {mobileNavOpen ? (
          <div
            id="public-mobile-nav"
            className="border-b border-forest-line bg-[#0B2021] px-5 py-4 md:hidden"
          >
            <nav aria-label="Mobile site navigation" className="flex flex-col gap-1">
              <a
                href="#product"
                onClick={() => setMobileNavOpen(false)}
                className="rounded-[var(--radius-control)] px-3 py-2.5 text-sm font-medium text-[#DCE9E3] no-underline hover:bg-forest-mid/50"
              >
                Product
              </a>
              <a
                href="#how-it-works"
                onClick={() => setMobileNavOpen(false)}
                className="rounded-[var(--radius-control)] px-3 py-2.5 text-sm font-medium text-[#DCE9E3] no-underline hover:bg-forest-mid/50"
              >
                How it works
              </a>
              <a
                href="#capabilities"
                onClick={() => setMobileNavOpen(false)}
                className="rounded-[var(--radius-control)] px-3 py-2.5 text-sm font-medium text-[#DCE9E3] no-underline hover:bg-forest-mid/50"
              >
                Capabilities
              </a>
              <Link
                to={identity ? "/console" : "/login"}
                onClick={() => setMobileNavOpen(false)}
                className="rounded-[var(--radius-control)] px-3 py-2.5 text-sm font-medium text-[#DCE9E3] no-underline hover:bg-forest-mid/50"
              >
                {identity ? "Console" : "Sign in"}
              </Link>
              <button
                type="button"
                onClick={() => {
                  setMobileNavOpen(false);
                  void handleExplore();
                }}
                disabled={launching}
                className="btn-press mt-2 inline-flex h-11 w-full cursor-pointer items-center justify-center gap-2 rounded-full bg-mint px-4 text-sm font-semibold text-mint-ink"
              >
                <span>{launching ? "Opening…" : "Explore platform"}</span>
                {!launching ? <ArrowRight className="h-4 w-4" aria-hidden="true" /> : null}
              </button>
            </nav>
          </div>
        ) : null}
      </header>

      <main id="main-landing">
        {/* SECTION A: Cinematic Forest Teal Hero */}
        <section className="hero-forest-bg relative overflow-x-clip border-b border-forest-line">
          <div className="mx-auto grid max-w-7xl grid-cols-1 items-center gap-10 px-5 pb-16 pt-10 sm:px-8 lg:min-h-[calc(100dvh-4rem)] lg:grid-cols-12 lg:gap-10 lg:pb-20 lg:pt-12">
            <div className="min-w-0 space-y-6 lg:col-span-6">
              <motion.div
                initial={reducedMotion ? false : { opacity: 0.92, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.45, ease: [0.16, 1, 0.3, 1] }}
                className="space-y-5"
              >
                <h1 className="text-balance text-[2.375rem] font-semibold leading-[1.05] tracking-[-0.038em] text-ivory sm:text-[3.25rem] lg:text-[3.875rem]">
                  Every failed delivery deserves a second route.
                </h1>
                <p className="max-w-lg text-pretty text-base leading-[1.6] text-[#C8DBD4] sm:text-[1.0625rem]">
                  RelayNDR turns failed delivery attempts into confirmed{" "}
                  <span className="whitespace-nowrap">re-attempts</span>, corrected
                  addresses, and prepaid recoveries — in your customer’s own
                  language.
                </p>
              </motion.div>

              <div className="flex flex-wrap items-center gap-3.5 pt-1">
                <button
                  type="button"
                  onClick={() => void handleExplore()}
                  disabled={launching}
                  className="btn-press inline-flex h-12 cursor-pointer items-center gap-2 rounded-full bg-mint px-6 text-sm font-semibold text-mint-ink hover:bg-mint-bright disabled:cursor-not-allowed disabled:opacity-70"
                >
                  {launching ? (
                    <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                  ) : null}
                  <span>{launching ? "Opening workspace…" : "Explore platform"}</span>
                  {!launching ? (
                    <ArrowRight className="h-4 w-4" strokeWidth={2.2} aria-hidden="true" />
                  ) : null}
                </button>

                <a
                  href="#how-it-works"
                  className="inline-flex h-12 items-center gap-1.5 px-3 text-sm font-medium text-[#DCE9E3] no-underline transition-colors hover:text-ivory"
                >
                  <span>How it works</span>
                  <ArrowDown className="h-4 w-4" strokeWidth={2} aria-hidden="true" />
                </a>
              </div>

              {launchError ? (
                <div
                  role="alert"
                  className="max-w-md rounded-[var(--radius-control)] border border-coral-border bg-coral-soft px-3.5 py-2.5 text-xs leading-relaxed text-ivory"
                >
                  {launchError}{" "}
                  <Link to="/login" className="font-semibold text-mint underline">
                    Use operator sign in
                  </Link>
                </div>
              ) : (
                <p className="text-xs text-[#9CB8AF]">
                  Sample workspace — no real shipments are affected.
                </p>
              )}
            </div>

            <div className="min-w-0 lg:col-span-6">
              <HeroSceneSlot className="mx-auto max-w-[600px]" />
            </div>
          </div>
        </section>

        {/* SECTION B: Warm Ivory Business Problem */}
        <section className="light-section bg-ivory text-charcoal border-b border-ivory-line">
          <div className="mx-auto max-w-7xl px-5 py-20 sm:px-8 lg:py-28">
            <div className="grid grid-cols-1 gap-12 lg:grid-cols-12 lg:gap-16">
              <div className="space-y-5 lg:col-span-5">
                <h2 className="text-balance text-[2rem] font-semibold leading-[1.12] tracking-[-0.03em] text-charcoal sm:text-[2.5rem]">
                  The quiet cost of an unanswered doorbell.
                </h2>
                <p className="text-pretty text-[0.96875rem] leading-[1.68] text-charcoal-muted">
                  When a courier misses a customer, a 40-person NDR desk works
                  through spreadsheets by phone — often after the parcel has
                  already been marked for return. Reaching customers promptly in
                  their own language recovers orders before freight doubles.
                </p>
                <p className="pt-1 text-xs font-medium text-[#526966]">
                  Baselines from the Dellivery NDR pilot discovery brief.
                </p>
              </div>

              <div className="divide-y divide-ivory-line border-y border-ivory-line lg:col-span-7">
                {PROBLEM_STATS.map((stat) => (
                  <div
                    key={stat.label}
                    className="grid grid-cols-1 items-baseline gap-2 py-5 sm:grid-cols-12 sm:gap-6"
                  >
                    <div className="tabular-nums text-[2rem] font-semibold leading-none tracking-[-0.03em] text-forest sm:col-span-4 sm:text-[2.375rem]">
                      {stat.value}
                    </div>
                    <div className="space-y-1 sm:col-span-8">
                      <div className="text-sm font-semibold text-charcoal">
                        {stat.label}
                      </div>
                      <p className="text-sm leading-relaxed text-charcoal-muted">
                        {stat.detail}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="mt-16 grid grid-cols-1 gap-8 border-t border-ivory-line pt-12 md:grid-cols-3 md:gap-10">
              {FAILURE_MODES.map((item) => {
                const Icon = item.icon;
                return (
                  <div key={item.title} className="space-y-3">
                    <Icon
                      className="h-5 w-5 text-forest-mid"
                      strokeWidth={1.85}
                      aria-hidden="true"
                    />
                    <h3 className="text-base font-semibold tracking-[-0.015em] text-charcoal">
                      {item.title}
                    </h3>
                    <p className="text-sm leading-[1.65] text-charcoal-muted">
                      {item.body}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>
        </section>

        {/* SECTION C: Soft Sage Scroll-Driven Recovery Journey */}
        <section
          id="how-it-works"
          className="light-section border-b border-sage-line bg-sage text-charcoal"
        >
          <div className="mx-auto max-w-7xl px-5 py-20 sm:px-8 lg:py-28">
            <div className="max-w-2xl space-y-4">
              <h2 className="text-balance text-[2rem] font-semibold leading-[1.12] tracking-[-0.03em] text-charcoal sm:text-[2.5rem]">
                From missed attempt to verified recovery in five steps.
              </h2>
              <p className="text-pretty text-[0.96875rem] leading-[1.68] text-charcoal-muted">
                Every action is confirmed by the customer, gated by brand
                policy, and verified through a durable operation ledger before
                anyone treats the shipment as recovered.
              </p>
            </div>

            <div ref={journeyRef} className="relative mt-14">
              {/* Scroll-driven progress rail on desktop */}
              <div
                className="relative mb-8 hidden h-[2px] w-full overflow-hidden rounded-full bg-[#B4CBC1] lg:block"
                aria-hidden="true"
              >
                <motion.div
                  style={{
                    scaleX: reducedMotion ? 1 : railScale,
                    transformOrigin: "0% 50%",
                  }}
                  className="h-full w-full bg-gradient-to-r from-[#C4514B] via-[#214745] to-[#102C2D]"
                />
              </div>

              <ol className="grid grid-cols-1 gap-8 md:grid-cols-2 lg:grid-cols-5 lg:gap-6">
                {RECOVERY_STEPS.map((stage, idx) => {
                  const Icon = stage.icon;
                  return (
                    <motion.li
                      key={stage.step}
                      initial={reducedMotion ? false : { opacity: 0.7, y: 14 }}
                      whileInView={{ opacity: 1, y: 0 }}
                      viewport={{ once: true, amount: 0.35 }}
                      transition={{
                        duration: 0.36,
                        delay: reducedMotion ? 0 : idx * 0.05,
                        ease: [0.16, 1, 0.3, 1],
                      }}
                      className="flex flex-col gap-3.5 border-t border-sage-line pt-5 lg:border-t-0 lg:pt-0"
                    >
                      <div className="flex items-center justify-between gap-3">
                        <span
                          className={`inline-flex h-10 w-10 items-center justify-center rounded-full border ${STEP_TONE_CLASSES[stage.tone]}`}
                        >
                          <Icon className="h-4.5 w-4.5" strokeWidth={1.9} aria-hidden="true" />
                        </span>
                        <span className="tabular-nums font-mono text-xs font-medium text-[#46605E]">
                          {stage.step}
                        </span>
                      </div>
                      <h3 className="text-[1.0625rem] font-semibold tracking-[-0.015em] text-charcoal">
                        {stage.title}
                      </h3>
                      <p className="text-sm leading-[1.62] text-charcoal-muted">
                        {stage.description}
                      </p>
                    </motion.li>
                  );
                })}
              </ol>
            </div>
          </div>
        </section>

        {/* SECTION D: Graphite Product Experience & Capabilities */}
        <section
          id="product"
          className="border-b border-graphite-line bg-graphite text-ink-primary"
        >
          <div className="mx-auto max-w-7xl space-y-24 px-5 py-20 sm:px-8 lg:py-28">
            {/* Showcase 1: Multilingual Customer Chat */}
            <div className="grid grid-cols-1 items-center gap-12 lg:grid-cols-12 lg:gap-16">
              <div className="space-y-5 lg:col-span-5">
                <h2 className="text-balance text-[1.875rem] font-semibold leading-[1.14] tracking-[-0.028em] text-ink-primary sm:text-[2.25rem]">
                  Conversations customers actually answer.
                </h2>
                <p className="text-pretty text-[0.95rem] leading-[1.68] text-ink-secondary">
                  Reach buyers in English, Hindi, Hinglish, or Tamil inside a
                  calm, shipment-scoped chat thread. RelayNDR never invents
                  refund or discount promises, honors STOP opt-outs permanently,
                  and routes complex edge cases to your team.
                </p>
                <ul className="space-y-2.5 pt-1 text-sm text-[#C3D3E2]">
                  <li className="flex items-start gap-2.5">
                    <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-mint" aria-hidden="true" />
                    <span>Explicit confirmation before every slot, address, or prepaid change</span>
                  </li>
                  <li className="flex items-start gap-2.5">
                    <Ban className="mt-0.5 h-4 w-4 shrink-0 text-coral" aria-hidden="true" />
                    <span>Automatic contact suppression immediately after opt-out</span>
                  </li>
                </ul>
              </div>

              <div className="lg:col-span-7">
                <div className="overflow-hidden rounded-[var(--radius-panel)] border border-graphite-line bg-graphite-surface shadow-[var(--shadow-editorial)]">
                  <div className="flex items-center justify-between border-b border-graphite-line bg-[#0E1820] px-4 py-3">
                    <div className="flex items-center gap-2.5">
                      <BrandMark size={22} />
                      <span className="text-xs font-semibold text-ink-primary">
                        Delivery support
                      </span>
                    </div>
                    <span className="text-[0.6875rem] text-ink-muted">
                      Illustrative conversation
                    </span>
                  </div>

                  <div className="chat-backdrop space-y-3.5 p-5 sm:p-6">
                    <div className="flex flex-col items-start gap-1">
                      <span className="px-1 text-[0.6875rem] text-ink-muted">
                        RelayNDR
                      </span>
                      <div className="max-w-[85%] rounded-[1rem] rounded-bs-[0.25rem] border border-chat-incoming-border bg-chat-incoming px-4 py-3 text-sm text-ink-primary">
                        <bdi className="script-copy">
                          नमस्ते! आपके ऑर्डर की डिलीवरी आज पूरी नहीं हो सकी। क्या आप कल सुबह या शाम को दोबारा डिलीवरी चाहते हैं?
                        </bdi>
                      </div>
                    </div>

                    <div className="flex flex-col items-end gap-1">
                      <span className="px-1 text-[0.6875rem] text-ink-muted">
                        Customer
                      </span>
                      <div className="max-w-[82%] rounded-[1rem] rounded-be-[0.25rem] border border-chat-outgoing-border bg-chat-outgoing px-4 py-3 text-sm text-ink-primary">
                        <bdi className="script-copy">
                          कल सुबह ठीक रहेगा, कृपया कन्फर्म कर दें।
                        </bdi>
                        <div className="mt-1 flex justify-end">
                          <CheckCheck className="h-3.5 w-3.5 text-mint" aria-hidden="true" />
                        </div>
                      </div>
                    </div>

                    <div className="flex flex-col items-start gap-1">
                      <span className="px-1 text-[0.6875rem] text-ink-muted">
                        RelayNDR
                      </span>
                      <div className="max-w-[85%] rounded-[1rem] rounded-bs-[0.25rem] border border-chat-incoming-border bg-chat-incoming px-4 py-3 text-sm text-ink-primary">
                        <bdi className="script-copy">
                          धन्यवाद। आपका री-अटेम्प्ट अनुरोध कल सुबह के लिए कतार में है और कैरियर पुष्टि के बाद अपडेट होगा।
                        </bdi>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Showcase 2: Operations Workspace & Verified Write-Backs */}
            <div className="grid grid-cols-1 items-center gap-12 lg:grid-cols-12 lg:gap-16">
              <div className="order-2 lg:order-1 lg:col-span-7">
                <div className="overflow-hidden rounded-[var(--radius-panel)] border border-graphite-line bg-graphite-surface shadow-[var(--shadow-editorial)]">
                  <div className="flex items-center justify-between border-b border-graphite-line bg-[#0E1820] px-4 py-3">
                    <span className="text-xs font-semibold text-ink-primary">
                      Investigation workspace
                    </span>
                    <span className="text-[0.6875rem] text-ink-muted">
                      Illustrative workflow preview
                    </span>
                  </div>

                  <div className="grid grid-cols-1 divide-y divide-graphite-line sm:grid-cols-12 sm:divide-x sm:divide-y-0">
                    <div className="space-y-3 p-4 sm:col-span-7 sm:p-5">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="font-mono text-xs font-semibold text-ink-primary">
                          SAMPLE-AWB
                        </span>
                        <span className="inline-flex items-center gap-1 rounded-full border border-accent-border bg-accent-soft px-2 py-0.5 text-[0.6875rem] font-medium text-accent">
                          <Headphones className="h-3 w-3" aria-hidden="true" />
                          <span>Human takeover</span>
                        </span>
                      </div>

                      {/* Stage progress bar */}
                      <div className="grid grid-cols-5 gap-1.5 rounded-[var(--radius-control)] border border-graphite-line bg-[#0E1820] p-2.5 text-[0.6875rem]">
                        <span className="text-coral">NDR</span>
                        <span className="text-info">Chat</span>
                        <span className="text-accent">Human</span>
                        <span className="text-amber">Queue</span>
                        <span className="text-ink-muted">Verify</span>
                      </div>

                      <div className="rounded-[var(--radius-control)] border border-amber-border bg-amber-soft p-3 text-xs leading-relaxed text-ink-primary">
                        <div className="flex items-center gap-1.5 font-semibold text-amber">
                          <Clock className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                          <span>Write-back queued — awaiting verification</span>
                        </div>
                        <p className="mt-1 text-ink-secondary">
                          Queued updates are never marked complete locally. Status advances only after ledger verification.
                        </p>
                      </div>
                    </div>

                    <div className="space-y-3 bg-[#0E1820]/60 p-4 sm:col-span-5 sm:p-5">
                      <div className="text-[0.6875rem] font-medium uppercase tracking-[0.06em] text-ink-muted">
                        Audit timeline
                      </div>
                      <ol className="space-y-3 text-xs">
                        <li className="flex items-start gap-2.5">
                          <Headphones className="mt-0.5 h-3.5 w-3.5 shrink-0 text-accent" aria-hidden="true" />
                          <div>
                            <div className="font-medium text-ink-primary">Human takeover</div>
                            <div className="text-ink-muted">Automation paused</div>
                          </div>
                        </li>
                        <li className="flex items-start gap-2.5">
                          <Clock className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber" aria-hidden="true" />
                          <div>
                            <div className="font-medium text-ink-primary">Re-attempt queued</div>
                            <div className="text-ink-muted">Customer confirmed</div>
                          </div>
                        </li>
                        <li className="flex items-start gap-2.5">
                          <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-mint" aria-hidden="true" />
                          <div>
                            <div className="font-medium text-ink-primary">Ledger verified</div>
                            <div className="text-ink-muted">Outcome read back</div>
                          </div>
                        </li>
                      </ol>
                    </div>
                  </div>
                </div>
              </div>

              <div className="order-1 space-y-5 lg:order-2 lg:col-span-5">
                <h2 className="text-balance text-[1.875rem] font-semibold leading-[1.14] tracking-[-0.028em] text-ink-primary sm:text-[2.25rem]">
                  Human control when exceptions need judgment.
                </h2>
                <p className="text-pretty text-[0.95rem] leading-[1.68] text-ink-secondary">
                  Inspect the full multilingual conversation, recovery stage,
                  and audit trail side by side. Take over a case in one click to
                  pause automated outreach and submit only brand-permitted
                  actions backed by an explicit confirmation step.
                </p>
                <div className="pt-1">
                  <button
                    type="button"
                    onClick={() => void handleExplore()}
                    disabled={launching}
                    className="btn-press inline-flex cursor-pointer items-center gap-1.5 text-sm font-semibold text-mint hover:text-mint-bright"
                  >
                    <span>Try the workspace</span>
                    <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </button>
                </div>
              </div>
            </div>

            {/* Capabilities index */}
            <div id="capabilities" className="border-t border-graphite-line pt-16">
              <div className="mb-10 max-w-xl space-y-2.5">
                <h2 className="text-2xl font-semibold tracking-[-0.025em] text-ink-primary sm:text-[1.875rem]">
                  Built for operational trust.
                </h2>
                <p className="text-sm leading-relaxed text-ink-secondary">
                  Deterministic workflow controls sit around every conversation
                  so automated recovery stays auditable and safe.
                </p>
              </div>

              <div className="grid grid-cols-1 gap-x-10 gap-y-8 md:grid-cols-2 lg:grid-cols-3">
                {CAPABILITIES.map((cap) => (
                  <div
                    key={cap.title}
                    className="border-t border-graphite-line pt-5"
                  >
                    <h3 className="text-[0.9375rem] font-semibold text-ink-primary">
                      {cap.title}
                    </h3>
                    <p className="mt-2 text-sm leading-[1.62] text-ink-secondary">
                      {cap.body}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* SECTION E: Final CTA & Minimal Honest Footer */}
        <section className="hero-forest-bg text-ivory">
          <div className="mx-auto max-w-7xl px-5 py-20 sm:px-8 lg:py-24">
            <div className="flex flex-col items-start justify-between gap-8 lg:flex-row lg:items-end">
              <div className="max-w-xl space-y-3.5">
                <h2 className="text-balance text-[2rem] font-semibold leading-[1.1] tracking-[-0.03em] text-ivory sm:text-[2.625rem]">
                  See the recovery loop in action.
                </h2>
                <p className="text-pretty text-[0.96875rem] leading-relaxed text-[#C8DBD4]">
                  Step directly into an isolated workspace with three realistic
                  failed-delivery cases — no setup or credentials required.
                </p>
              </div>

              <div className="flex flex-col items-start gap-3 sm:flex-row sm:items-center">
                <button
                  type="button"
                  onClick={() => void handleExplore()}
                  disabled={launching}
                  className="btn-press inline-flex h-12 cursor-pointer items-center gap-2 rounded-full bg-mint px-6 text-sm font-semibold text-mint-ink hover:bg-mint-bright disabled:opacity-70"
                >
                  <span>{launching ? "Opening…" : "Explore platform"}</span>
                  <ArrowRight className="h-4 w-4" strokeWidth={2.2} aria-hidden="true" />
                </button>
                <Link
                  to="/login"
                  className="inline-flex h-12 items-center gap-1.5 rounded-full border border-forest-line px-5 text-sm font-medium text-ivory no-underline transition-colors hover:bg-forest-mid/55"
                >
                  <Lock className="h-3.5 w-3.5 text-mint" aria-hidden="true" />
                  <span>Operator sign in</span>
                </Link>
              </div>
            </div>

            <p className="mt-6 text-xs text-[#9CB8AF]">
              Sample workspace — no real shipments are affected.
            </p>
          </div>
        </section>
      </main>

      <footer className="border-t border-forest-line bg-forest-deep text-[#B8CCC5]">
        <div className="mx-auto flex max-w-7xl flex-col gap-6 px-5 py-10 sm:flex-row sm:items-center sm:justify-between sm:px-8">
          <div className="space-y-1.5">
            <div className="flex items-center gap-2 text-ivory">
              <BrandMark size={22} />
              <span className="text-sm font-semibold">RelayNDR</span>
            </div>
            <p className="text-xs text-[#92AEA5]">
              India AI Open Round 2 · Failed-delivery recovery platform.
            </p>
          </div>

          <nav
            aria-label="Footer navigation"
            className="flex flex-wrap items-center gap-x-6 gap-y-2 text-xs font-medium"
          >
            <a href="#product" className="text-[#C8DBD4] no-underline hover:text-ivory">
              Product
            </a>
            <a href="#how-it-works" className="text-[#C8DBD4] no-underline hover:text-ivory">
              How it works
            </a>
            <a href="#capabilities" className="text-[#C8DBD4] no-underline hover:text-ivory">
              Capabilities
            </a>
            <Link to="/login" className="text-[#C8DBD4] no-underline hover:text-ivory">
              Sign in
            </Link>
            <Link to="/chat" className="text-[#C8DBD4] no-underline hover:text-ivory">
              Customer chat
            </Link>
            <a
              href={REPO_URL}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1 text-mint no-underline hover:text-mint-bright"
            >
              <span>GitHub</span>
              <ExternalLink className="h-3 w-3" aria-hidden="true" />
            </a>
          </nav>
        </div>
      </footer>
    </div>
  );
}

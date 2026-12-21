import { useEffect, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link, useNavigate } from "react-router-dom";
import { motion, useReducedMotion } from "motion/react";
import {
  ArrowDown,
  ArrowUpRight,
  CheckCheck,
  Menu,
  X,
  CalendarCheck2,
  PackageX,
  Route,
  MapPinned,
  CreditCard,
  ShieldCheck,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import {
  ApiError,
  fetchReviewerAvailability,
  postReviewerSession,
} from "../lib/api";
import { BrandMark } from "../components/BrandMark";
import { RouteMap } from "../components/landing/RouteMap";
import "./landing.css";

const steps = [
  [
    "A delivery falls through",
    "RelayNDR reads the failed attempt and its reason from the carrier.",
  ],
  [
    "The customer gets a message",
    "A short conversation in English, Hindi, Hinglish or Tamil asks what would help.",
  ],
  [
    "They confirm the change",
    "The customer reviews the new address, delivery window or payment choice.",
  ],
  [
    "The carrier gets the request",
    "Only changes allowed by the brand go through. Uncertain cases go to the team.",
  ],
  [
    "The team sees the result",
    "RelayNDR checks the carrier’s record before marking the change verified.",
  ],
];
const links = [
  ["How it works", "#how-it-works"],
  ["Product", "#product"],
  ["Capabilities", "#capabilities"],
];
const messages = [
  [
    "English",
    "We missed you today. When can we try again?",
    "Tomorrow morning works for me.",
    "Try again tomorrow morning?",
    "Yes, please.",
  ],
  [
    "हिन्दी",
    "आज डिलीवरी नहीं हो पाई। दोबारा कब आएँ?",
    "कल सुबह आ जाइए।",
    "कल सुबह डिलीवरी की पुष्टि करें?",
    "हाँ, सही है।",
  ],
  [
    "Hinglish",
    "Aaj delivery nahi ho payi. Dobara kab aayein?",
    "Kal subah aa jaana.",
    "Kal subah confirm karein?",
    "Haan, sahi hai.",
  ],
  [
    "தமிழ்",
    "இன்று டெலிவரி செய்ய முடியவில்லை. மீண்டும் எப்போது வரலாம்?",
    "நாளை காலை வாருங்கள்.",
    "நாளை காலை வரலாமா?",
    "ஆம், சரி.",
  ],
];

export function LandingPage() {
  const { signIn, identity } = useAuth();
  const navigate = useNavigate();
  const reduced = useReducedMotion();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [compact, setCompact] = useState(false);
  const [opening, setOpening] = useState(false);
  const [error, setError] = useState("");
  const [language, setLanguage] = useState(0);
  const toggle = useRef<HTMLButtonElement>(null);
  const availability = useQuery({
    queryKey: ["reviewer-availability"],
    queryFn: ({ signal }) => fetchReviewerAvailability(signal),
    retry: false,
  });
  useEffect(() => {
    document.title = "RelayNDR — Delivery recovery";
    const scroll = () => setCompact(window.scrollY > 60);
    scroll();
    window.addEventListener("scroll", scroll, { passive: true });
    return () => window.removeEventListener("scroll", scroll);
  }, []);
  const firstLink = useRef<HTMLAnchorElement>(null);
  useEffect(() => {
    if (mobileOpen) firstLink.current?.focus();
  }, [mobileOpen]);
  async function explore() {
    if (identity) return navigate("/console");
    if (availability.data?.enabled === false) return navigate("/login");
    setOpening(true);
    setError("");
    try {
      const session = await postReviewerSession();
      await signIn(session.access_token, session.expires_at);
      window.scrollTo({ top: 0, behavior: "instant" });
      navigate("/console");
    } catch (e) {
      if (e instanceof ApiError && e.status === 404) return navigate("/login");
      setError(
        e instanceof ApiError && e.status === 429
          ? "All sample workspaces are busy. Please try again in a minute."
          : "Couldn’t open the workspace. Please try again.",
      );
    } finally {
      setOpening(false);
    }
  }
  const action = (
    <button
      className="launch"
      onClick={() => void explore()}
      disabled={opening}
    >
      {opening
        ? "Opening…"
        : identity
          ? "Return to console"
          : availability.data?.enabled === false
            ? "Operator sign in"
            : "Explore platform"}{" "}
      <ArrowUpRight size={18} />
    </button>
  );
  const reveal = {
    initial: reduced ? (false as const) : { opacity: 0, y: 20 },
    whileInView: { opacity: 1, y: 0 },
    viewport: { once: true, amount: 0.12 },
    transition: { duration: 0.52 },
  };
  return (
    <div className="site">
      <header
        className={`site-nav ${compact ? "is-compact" : ""} ${mobileOpen ? "is-open" : ""}`}
        onKeyDown={(e) => {
          if (e.key === "Escape") {
            setMobileOpen(false);
            toggle.current?.focus();
          }
        }}
        onBlur={(e) => {
          if (!e.currentTarget.contains(e.relatedTarget)) setMobileOpen(false);
        }}
      >
        <a
          href="#top"
          className="wordmark"
          onClick={() => setMobileOpen(false)}
        >
          <BrandMark size={33} />
          RelayNDR
        </a>
        <nav aria-label="Main navigation" id="site-links">
          {links.map(([label, path], index) => (
            <a
              ref={index === 0 ? firstLink : undefined}
              key={path}
              href={path}
              onClick={() => setMobileOpen(false)}
            >
              {label}
            </a>
          ))}
          <Link className="mobile-only" to="/login">
            Operator sign in
          </Link>
        </nav>
        <div className="site-actions">
          <Link to="/login" className="desktop-only">
            Sign in
          </Link>
          {action}
          <button
            className="mobile-only"
            ref={toggle}
            aria-controls="site-links"
            aria-label="Toggle navigation"
            aria-expanded={mobileOpen}
            onClick={() => setMobileOpen(!mobileOpen)}
          >
            {mobileOpen ? <X /> : <Menu />}
          </button>
        </div>
        {error && <p role="alert">{error}</p>}
      </header>
      <main id="top">
        <section className="hero">
          <div className="outer hero-inner">
            <div className="hero-text">
              <p className="kicker">
                <Route size={18} />
                Last-mile delivery recovery
              </p>
              <h1>
                Missed delivery.
                <br />
                <em>Second chance.</em>
              </h1>
              <p className="lead">
                RelayNDR turns failed deliveries into confirmed re-attempts.
                Reach customers in their language, fix the issue and verify the
                change with the carrier.
              </p>
              <div className="hero-actions">
                {action}
                <a href="#how-it-works">
                  How it works <ArrowDown size={17} />
                </a>
              </div>
            </div>
            <div className="map-stage" role="img" aria-label="Illustrated recovery: delivery fails, the customer confirms a new time, the route updates and the carrier record is verified.">
              <RouteMap />
              <div className="map-event missed">
                <PackageX />
                <span>Delivery missed</span>
              </div>
              <div className="map-event contact"><CheckCheck />Customer contacted</div>
              <div className="map-event accepted"><CalendarCheck2 />New time confirmed</div>
              <div className="map-event routing"><Route />Route updated</div>
              <div className="map-event confirmed">
                <CalendarCheck2 />
                <span>
                  Carrier update verified<small>Re-attempt scheduled</small>
                </span>
              </div>
            </div>
          </div>
        </section>
        <section className="baseline">
          <div className="outer figures">
            <h2>
              The cost of a<br /> missed delivery<small>Pilot baseline</small>
            </h2>
            <div>
              <strong>~18%</strong>
              <p>COD first attempts fail</p>
            </div>
            <div>
              <strong>31%</strong>
              <p>Return-to-origin rate</p>
            </div>
            <div>
              <strong>₹150–200</strong>
              <p>Freight per returned order</p>
            </div>
          </div>
        </section>
        <section className="outer story" id="how-it-works">
          <motion.div {...reveal}>
            <p className="kicker">How it works</p>
            <h2>
              From a missed stop
              <br />
              to a <em>new plan.</em>
            </h2>
            <p className="lead">
              The pilot team reached about 35% of customers by phone. RelayNDR
              starts a conversation while there’s still time to change the
              delivery.
            </p>
          </motion.div>
          <ol className="journey">
            {steps.map(([title, copy], i) => (
              <motion.li
                key={title}
                {...reveal}
                transition={{ duration: 0.45, delay: i * 0.045 }}
              >
                <span className="journey-stop">{i + 1}</span>
                <div>
                  <h3>{title}</h3>
                  <p>{copy}</p>
                </div>
              </motion.li>
            ))}
          </ol>
        </section>
        <section className="product" id="product">
          <div className="outer story">
            <motion.div {...reveal}>
              <p className="kicker">Customer conversations</p>
              <h2>
                One question,
                <br />
                <em>four languages.</em>
              </h2>
              <p className="lead">
                A customer can pick a better time, correct their address or
                request online payment. They confirm the details before anything
                changes.
              </p>
              <div
                className="languages"
                aria-label="Example conversation language"
              >
                {messages.map(([name], i) => (
                  <button
                    key={name}
                    aria-pressed={i === language}
                    onClick={() => setLanguage(i)}
                  >
                    {name}
                  </button>
                ))}
              </div>
            </motion.div>
            <div className="thread">
              <div>
                <BrandMark size={28} />
                Delivery support<small>Example chat</small>
              </div>
              <div
                aria-live="polite"
                key={language}
                lang={["en", "hi", "hi-Latn", "ta"][language]}
              >
                {messages[language]?.slice(1).map((message, i) => (
                  <motion.p
                    key={message}
                    {...reveal}
                    transition={{ duration: 0.35, delay: i * 0.11 }}
                  >
                    {message}
                    {i % 2 === 1 && <CheckCheck size={15} />}
                  </motion.p>
                ))}
              </div>
            </div>
          </div>
          <div id="capabilities" className="outer capabilities">
            <h2>What the team can resolve</h2>
            {(
              [
                [
                  MapPinned,
                  "Address corrections",
                  "Check the pincode, street and landmark before updating the shipment.",
                ],
                [
                  CreditCard,
                  "Payment changes",
                  "Offer prepaid delivery when the brand and shipment allow it.",
                ],
                [
                  ShieldCheck,
                  "Exceptions",
                  "Take over a conversation, review the history and confirm the next step.",
                ],
              ] as const
            ).map(([Icon, title, description]) => (
              <div key={String(title)}>
                <Icon size={24} />
                <h3>{String(title)}</h3>
                <p>{String(description)}</p>
              </div>
            ))}
          </div>
        </section>
        <section className="outer finish">
          <h2>
            Work a case <em>yourself.</em>
          </h2>
          {action}
        </section>
      </main>
      <footer className="outer">
        <a href="#top" className="wordmark">
          <BrandMark />
          RelayNDR
        </a>
        <Link to="/login">Operator sign in</Link>
        <Link to="/chat">Customer chat</Link>
        <a href="https://github.com/moto23/relay-ndr">
          GitHub <ArrowUpRight size={15} />
        </a>
      </footer>
    </div>
  );
}

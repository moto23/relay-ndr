import { useEffect, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowDown,
  ArrowUpRight,
  CheckCheck,
  Menu,
  X,
  CalendarCheck2,
  PackageX,
  MessageCircle,
  Plus,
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
import { Scene } from "../components/landing/Scene";
import { Parcel } from "../components/landing/Parcel";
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
const eveningReplies = [
  ["Tomorrow evening works for me.", "Try again tomorrow evening?"],
  ["कल शाम आ जाइए।", "कल शाम डिलीवरी की पुष्टि करें?"],
  ["Kal shaam aa jaana.", "Kal shaam confirm karein?"],
  ["நாளை மாலை வாருங்கள்.", "நாளை மாலை வரலாமா?"],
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
  const [mobileOpen, setMobileOpen] = useState(false);
  const [compact, setCompact] = useState(false);
  const [opening, setOpening] = useState(false);
  const [error, setError] = useState("");
  const [language, setLanguage] = useState(0);
  const [evening, setEvening] = useState(false);
  const example = messages[language]!.slice(1);
  if (evening) example.splice(1, 2, ...eveningReplies[language]!);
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
          ? "All review sessions are busy. Try again in a minute."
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
          {!identity && <Link className="mobile-only" to="/login">
            Operator sign in
          </Link>}
        </nav>
        <div className="site-actions">
          {!identity && <Link to="/login" className="desktop-only">
            Sign in
          </Link>}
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
          <div className="hero-inner">
            <div className="hero-text">
              <h1>
                Missed delivery.
                <br />
                <em>Second chance.</em>
              </h1>
              <p className="lead">
                RelayNDR finds a better delivery time, address or payment option
                in the customer’s language, then verifies the change.
              </p>
              <div className="hero-actions">
                {action}
                <a href="#how-it-works">
                  Follow a delivery <ArrowDown size={17} />
                </a>
              </div>
            </div>
            <Scene name="delivery route" className="map-stage">
              <div role="img" aria-label="In this example a delivery fails, the customer confirms tomorrow morning and RelayNDR verifies the new time.">
                <RouteMap />
                <div className="map-event missed">
                  <PackageX />
                  <span>Customer unavailable</span>
                </div>
                <div className="map-event contact"><CheckCheck />Message sent</div>
                <div className="map-event accepted"><MessageCircle />“I’ll be home tomorrow morning.”</div>
                <div className="map-event routing"><CheckCheck />Time confirmed</div>
                <div className="map-event confirmed">
                  <CalendarCheck2 />
                  <span>
                    New time verified<small>Tomorrow morning</small>
                  </span>
                </div>
              </div>
            </Scene>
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
          <div className="story-intro">
            <h2>
              One parcel.
              <br />
              <em>Five decisions.</em>
            </h2>
            <p className="lead">
              The pilot team reached about 35% of customers by phone. RelayNDR
              starts a conversation while there’s still time to change the
              delivery.
            </p>
            <Parcel />
          </div>
          <ol className="journey">
            {steps.map(([title, copy], i) => (
              <li key={title}>
                <span className="journey-stop">{i + 1}</span>
                <div>
                  <h3>{title}</h3>
                  <p>{copy}</p>
                </div>
              </li>
            ))}
          </ol>
        </section>
        <section className="product" id="product">
          <div className="outer story">
            <div>
              <h2>
                One question,
                <br />
                <em>four languages.</em>
              </h2>
              <p className="lead">
                Choose a language and a new time. Watch the customer
                confirm the details before the delivery team acts.
              </p>
              <div
                className="languages" role="group"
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
              <div role="group" aria-label="Example delivery window" className="time-choice">
                {["Morning", "Evening"].map((slot, i) => (
                  <button key={slot} aria-pressed={evening === Boolean(i)}
                    onClick={() => setEvening(Boolean(i))}>
                    <span aria-hidden="true">{i ? "☾" : "☀"}</span> {slot}
                  </button>
                ))}
              </div>
            </div>
            <Scene name="example chat" key={language + "-" + evening} className="thread">
              <div>
                <BrandMark size={28} />
                Delivery support<small>Example chat</small>
              </div>
              <div
                aria-live="polite"
                lang={["en", "hi", "hi-Latn", "ta"][language]}
              >
                {example.map((message, i) => (
                  <p key={message}>
                    {message}
                    {i % 2 === 1 && <CheckCheck size={15} />}
                  </p>
                ))}
              </div>
            </Scene>
          </div>
          <div id="capabilities" className="outer capabilities">
            <h2>What the team can resolve</h2>
            {(
              [
                [
                  MapPinned,
                  "Address corrections",
                  "Check the pincode, street and landmark before updating the shipment.",
                  "If the new pincode can’t be verified, the address stays unchanged.",
                ],
                [
                  CreditCard,
                  "Payment changes",
                  "Offer prepaid delivery when the brand and shipment allow it.",
                  "A request to pay online starts a proposal. The customer still has to confirm the switch.",
                ],
                [
                  ShieldCheck,
                  "Exceptions",
                  "Take over a conversation, review the history and confirm the next step.",
                  "Automated replies pause during takeover. An opt-out also blocks further outreach.",
                ],
              ] as const
            ).map(([Icon, title, description, example]) => (
              <details key={title}>
                <summary><Icon size={24} /><span>{title}</span><Plus size={20} /></summary>
                <p>{description} {example}</p>
              </details>
            ))}
          </div>
        </section>
        <section className="outer finish">
          <h2>
            Take the <em>next shift.</em>
          </h2>
          {action}
        </section>
      </main>
      <footer className="outer">
        <a href="#top" className="wordmark">
          <BrandMark />
          RelayNDR
        </a>
        <Link to={identity ? "/console" : "/login"}>{identity ? "Return to console" : "Operator sign in"}</Link>
        <Link to="/chat">Customer chat</Link>
        <a href="https://github.com/moto23/relay-ndr">
          GitHub <ArrowUpRight size={15} />
        </a>
      </footer>
    </div>
  );
}

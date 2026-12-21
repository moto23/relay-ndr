import { useEffect, useRef, useState } from "react";
import {
  Link,
  NavLink,
  Outlet,
  useLocation,
  useNavigate,
} from "react-router-dom";
import { motion, useReducedMotion } from "motion/react";
import {
  LayoutDashboard,
  ListFilter,
  LogOut,
  Menu,
  MessageCircle,
  PanelLeft,
  ShieldCheck,
  X,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { BrandMark } from "./BrandMark";
import { ModeBadge } from "./ui/ModeBadge";
import { Button } from "./ui/Button";

const NAV_ITEMS = [
  { to: "/console", label: "Command Center", icon: LayoutDashboard, end: true },
  { to: "/cases", label: "Cases", icon: ListFilter, end: false },
  { to: "/workspace", label: "Workspace", icon: PanelLeft, end: false },
  { to: "/chat", label: "Customer Chat", icon: MessageCircle, end: false },
] as const;

export function AppShell() {
  const { identity, reviewer, signOut } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const reducedMotion = useReducedMotion();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const mainRef = useRef<HTMLElement>(null);
  const isWorkspace = location.pathname.startsWith("/workspace");

  useEffect(() => {
    setMobileMenuOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    const routeTitle = location.pathname.startsWith("/cases")
      ? "Shipment Cases — RelayNDR"
      : location.pathname.startsWith("/workspace")
        ? "Investigation Workspace — RelayNDR"
        : location.pathname.startsWith("/chat")
          ? "Customer Chat — RelayNDR"
          : "Command Center — RelayNDR";
    document.title = routeTitle;
    if (mainRef.current && document.activeElement === document.body) {
      mainRef.current.focus({ preventScroll: true });
    }
  }, [location.pathname]);

  function handleSignOut() {
    navigate("/", { replace: true });
    window.setTimeout(() => {
      signOut();
    }, 0);
  }

  return (
    <div className="flex min-h-dvh flex-col bg-canvas text-ink-primary">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:start-4 focus:top-4 focus:z-50 focus:rounded-[var(--radius-control)] focus:bg-accent focus:px-4 focus:py-2 focus:text-sm focus:font-semibold focus:text-ink-inverse"
      >
        Skip to content
      </a>

      <header className="glass-chrome sticky top-0 z-40 h-14 border-b border-border-subtle">
        <div className="flex h-full items-center justify-between gap-3 px-4 lg:px-5">
          <div className="flex min-w-0 items-center gap-4 lg:gap-6">
            <Link
              to="/console"
              className="flex shrink-0 items-center gap-2.5 rounded-[var(--radius-control)] text-ink-primary no-underline transition-opacity hover:opacity-90"
            >
              <BrandMark size={26} />
              <span className="text-sm font-semibold tracking-[-0.015em] whitespace-nowrap">
                RelayNDR
              </span>
            </Link>

            <nav
              aria-label="Primary"
              className="hidden items-center gap-0.5 lg:flex"
            >
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    end={item.end}
                    className={({ isActive }) =>
                      `relative inline-flex h-8 items-center gap-2 rounded-[var(--radius-control)] px-3 text-[0.8125rem] font-medium whitespace-nowrap transition-colors duration-150 ${
                        isActive
                          ? "text-ink-primary"
                          : "text-ink-secondary hover:bg-surface-hover/55 hover:text-ink-primary"
                      }`
                    }
                  >
                    {({ isActive }) => (
                      <>
                        {isActive ? (
                          <motion.span
                            layoutId="primary-nav-pill"
                            transition={
                              reducedMotion
                                ? { duration: 0.1 }
                                : { type: "spring", duration: 0.35, bounce: 0 }
                            }
                            className="absolute inset-0 rounded-[var(--radius-control)] border border-border-default bg-surface-elevated"
                            aria-hidden="true"
                          />
                        ) : null}
                        <Icon
                          className={`relative z-10 h-3.5 w-3.5 shrink-0 ${isActive ? "text-accent" : "text-ink-muted"}`}
                          strokeWidth={1.9}
                          aria-hidden="true"
                        />
                        <span className="relative z-10">{item.label}</span>
                      </>
                    )}
                  </NavLink>
                );
              })}
            </nav>
          </div>

          <div className="flex shrink-0 items-center gap-2 sm:gap-2.5">
            {identity ? (
              <>
                <span className="hidden sm:inline-flex">
                  <ModeBadge demo={identity.demo} />
                </span>
                <span className="inline-flex sm:hidden">
                  <ModeBadge demo={identity.demo} compact />
                </span>
                <span
                  className="hidden items-center gap-1.5 rounded-full border border-border-subtle bg-surface px-2.5 py-0.5 text-[0.6875rem] font-medium text-ink-secondary sm:inline-flex"
                  title={
                    reviewer
                      ? "Isolated 45-minute reviewer session with simulated ledger outcomes."
                      : identity.role === "operator"
                        ? "Operator role: can take over cases, rotate customer tokens, and submit manual resolutions."
                        : "Viewer role: read-only access to metrics, cases, and timelines."
                  }
                >
                  <ShieldCheck
                    className={`h-3 w-3 shrink-0 ${
                      identity.role === "operator" ? "text-accent" : "text-ink-muted"
                    }`}
                    strokeWidth={2}
                    aria-hidden="true"
                  />
                  <span>
                    {reviewer
                      ? "Reviewer"
                      : identity.role === "operator"
                        ? "Operator"
                        : "Viewer"}
                  </span>
                </span>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={handleSignOut}
                  icon={<LogOut className="h-3.5 w-3.5" strokeWidth={1.85} />}
                  aria-label="Sign out"
                  className="hidden sm:inline-flex"
                >
                  Sign out
                </Button>
              </>
            ) : null}

            <Button
              variant="ghost"
              size="icon"
              onClick={() => setMobileMenuOpen((prev) => !prev)}
              aria-expanded={mobileMenuOpen}
              aria-controls="mobile-nav"
              aria-label={mobileMenuOpen ? "Close navigation menu" : "Open navigation menu"}
              className="lg:hidden"
            >
              {mobileMenuOpen ? (
                <X className="h-5 w-5" strokeWidth={1.75} />
              ) : (
                <Menu className="h-5 w-5" strokeWidth={1.75} />
              )}
            </Button>
          </div>
        </div>

        {mobileMenuOpen ? (
          <div
            id="mobile-nav"
            className="border-b border-border-default bg-rail px-4 py-3 shadow-[var(--shadow-overlay)] lg:hidden"
          >
            <nav aria-label="Mobile navigation" className="flex flex-col gap-1">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    end={item.end}
                    className={({ isActive }) =>
                      `flex items-center gap-2.5 rounded-[var(--radius-control)] px-3 py-2.5 text-sm font-medium ${
                        isActive
                          ? "border border-border-default bg-surface-elevated text-ink-primary"
                          : "text-ink-secondary hover:bg-surface-hover hover:text-ink-primary"
                      }`
                    }
                  >
                    <Icon
                      className="h-4 w-4 shrink-0"
                      strokeWidth={1.85}
                      aria-hidden="true"
                    />
                    <span>{item.label}</span>
                  </NavLink>
                );
              })}
            </nav>
            {identity ? (
              <div className="mt-3 flex items-center justify-between border-t border-border-subtle pt-3">
                <span className="inline-flex items-center gap-1.5 text-xs font-medium text-ink-secondary">
                  <ShieldCheck className="h-3.5 w-3.5 text-accent" strokeWidth={2} aria-hidden="true" />
                  <span>
                    {reviewer ? "Isolated reviewer" : `${identity.role} role`}
                  </span>
                </span>
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={handleSignOut}
                  icon={<LogOut className="h-3.5 w-3.5" strokeWidth={1.85} />}
                >
                  Sign out
                </Button>
              </div>
            ) : null}
          </div>
        ) : null}
      </header>

      <main
        id="main-content"
        ref={mainRef}
        tabIndex={-1}
        className={
          isWorkspace
            ? "flex min-h-0 flex-1 flex-col outline-none"
            : "mx-auto w-full max-w-[90rem] flex-1 px-4 py-6 outline-none sm:px-6 lg:px-8"
        }
      >
        <Outlet />
      </main>
    </div>
  );
}

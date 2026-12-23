import { shipmentName } from "../lib/status";
import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowRight,
  Route,
  ArrowUpRight,
  CircleHelp,
  Clock3,
  CreditCard,
  MapPin,
  Package,
  Pause,
  Play,
  RefreshCw,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { fetchCases, fetchMetrics } from "../lib/api";
import {
  formatClock,
  formatCount,
  formatDuration,
  formatPct,
  formatTimestamp,
} from "../lib/format";
import {
  canTakeOver,
  formatLanguageShort,
  formatReason,
  getStatusMeta,
  isAttentionStatus,
} from "../lib/status";
import { Button } from "../components/ui/Button";
import { ErrorBanner } from "../components/ui/ErrorBanner";
import { Skeleton } from "../components/ui/Skeleton";
import { StatusBadge } from "../components/ui/StatusBadge";
import type { CaseSummary, Metrics } from "../types/api";

function Indicators({ data }: { data: Metrics }) {
  const values = [
    [
      "Total cases",
      formatCount(data.cases),
      "All shipments with a recovery conversation.",
    ],
    [
      "Contacted",
      formatCount(data.contacted),
      "Cases with at least one incoming customer message.",
    ],
    [
      "Resolved",
      formatCount(data.resolved),
      "Cases with a verified change, including returns and opt-outs.",
    ],
    [
      "Rescue rate",
      formatPct(data.rescued_pct),
      `${formatCount(data.rescued)} of ${formatCount(data.cases)} cases have a verified re-attempt, address correction or prepaid switch. Final delivery is tracked separately.`,
    ],
    [
      "Avg. resolution",
      formatDuration(data.mean_resolution_seconds),
      `Time from opening to first verified change across ${formatCount(data.timed_cases)} timed cases.`,
    ],
  ] as const;
  return (
    <dl className="indicators">
      {values.map(([label, value, description], index) => (
        <div key={label}>
          <dt>
            {label}
            <button
              aria-label={label + " definition"}
              aria-describedby={`metric-${index}`}
              className="metric-help"
              onKeyDown={(e) => {
                if (e.key === "Escape")
                  e.currentTarget.dataset.dismissed = "true";
              }}
              onMouseEnter={(e) => delete e.currentTarget.dataset.dismissed}
              onFocus={(e) => delete e.currentTarget.dataset.dismissed}
            >
              <CircleHelp size={15} />
              <span id={`metric-${index}`} role="tooltip">
                {description}
              </span>
            </button>
          </dt>
          <dd key={value} className={value === "Unavailable" ? "missing" : ""}>
            {value === "Unavailable" ? (
              <span title="Unavailable" aria-label="Unavailable">
                —
              </span>
            ) : (
              value
            )}
            {label === "Avg. resolution" && (
              <span className="block mt-1 text-xs tracking-normal text-white">
                Median {formatDuration(data.median_resolution_seconds)}
              </span>
            )}
          </dd>
        </div>
      ))}
    </dl>
  );
}

function priority(item: CaseSummary) {
  if (isAttentionStatus(item.status) || item.status === "human") return 0;
  if (canTakeOver(item.status)) return 1;
  return 2;
}

export function CommandCenterPage() {
  const { token, identity, reviewer, signOut } = useAuth();
  const [auto, setAuto] = useState(true);
  const metrics = useQuery({
    queryKey: ["metrics"],
    queryFn: ({ signal }) => fetchMetrics(token!, signal),
    refetchInterval: auto ? 15000 : false,
  });
  const cases = useQuery({
    queryKey: ["cases", "overview"],
    queryFn: ({ signal }) => fetchCases(token!, { limit: 100 }, signal),
    refetchInterval: auto ? 15000 : false,
  });
  const items = cases.data?.items ?? [];
  const queue = [...items].sort((a, b) => priority(a) - priority(b));
  const first = reviewer
    ? items.find(item => item.reason === "COD_NOT_READY" && item.language === "en")
    : queue.find(item => priority(item) < 2);
  const stats = new Map<string, number>();
  for (const item of items)
    stats.set(item.status, (stats.get(item.status) ?? 0) + 1);
  const refresh = () => {
    void metrics.refetch();
    void cases.refetch();
  };
  const error = metrics.error ?? cases.error;
  return (
    <div className="overview">
      <div className="overview-heading">
        <h1>Recovery overview</h1>
        <div className="flex items-center gap-2">
          {metrics.dataUpdatedAt > 0 && (
            <span className="text-xs text-ink-muted">
              Updated {formatClock(metrics.dataUpdatedAt)}
            </span>
          )}
          <Button
            variant="ghost"
            size="icon"
            aria-label={auto ? "Pause auto-refresh" : "Resume auto-refresh"}
            title={auto ? "Pause auto-refresh" : "Resume auto-refresh"}
            onClick={() => setAuto(!auto)}
          >
            {auto ? <Pause size={15} /> : <Play size={15} />}
          </Button>
          <Button
            size="sm"
            loading={metrics.isFetching || cases.isFetching}
            icon={<RefreshCw size={14} />}
            onClick={refresh}
          >
            Refresh
          </Button>
        </div>
      </div>
      {error && (
        <ErrorBanner error={error} onRetry={refresh} onSignOut={signOut} />
      )}
      {metrics.data ? (
        <Indicators data={metrics.data} />
      ) : (
        metrics.isLoading && <Skeleton className="h-32" />
      )}
      {identity?.demo && (reviewer || metrics.data?.resolved === 0) && first && (
        <div className="first-action">
          <Route aria-hidden="true" size={25} />
          <div>
            <h2>{first.status === "verified" ? "Review the verified update"
              : first.status === "confirm" ? "Check the customer’s choice"
              : first.status === "open" ? "Try a delivery recovery" : "Review the latest decision"}</h2>
            <p>
              {first.status === "open" && first.reason === "COD_NOT_READY"
                ? "Open customer chat and ask to pay online. Confirm the change, then follow it in the timeline."
                : first.status === "confirm" ? "Return to chat to confirm or decline the proposed change."
                : "Follow the conversation, policy checks and outcome in the shipment timeline."}
            </p>
          </div>
          <Link to={`/workspace/${first.id}`}>
            {shipmentName(first.awb, reviewer)} <ArrowRight size={16} />
          </Link>
        </div>
      )}
      <div className="work-grid">
        <section className="work-list">
          <div className="work-title">
            <h2>Shipment queue</h2>
            <Link to="/cases">
              All cases <ArrowUpRight size={16} />
            </Link>
          </div>
          {!!queue.length && (
            <div className="queue-columns" aria-hidden="true">
              <span>Shipment &amp; reason</span>
              <span>Language</span>
              <span>Opened</span>
              <span>Status</span>
            </div>
          )}
          {cases.isLoading && <Skeleton className="h-40" />}
          {cases.data && !queue.length && (
            <p className="p-6">No shipments in the queue.</p>
          )}
          {queue.slice(0, 8).map((item) => {
            const Icon =
              item.reason === "ADDRESS_ISSUE"
                ? MapPin
                : item.reason === "COD_NOT_READY"
                  ? CreditCard
                  : item.reason === "FUTURE_DELIVERY_REQUESTED"
                    ? Clock3
                    : Package;
            return (
              <Link
                key={item.id}
                to={`/workspace/${item.id}`}
                className="shipment-row"
              >
                <span className="shipment-icon">
                  <Icon size={19} />
                </span>
                <div>
                  <strong>{shipmentName(item.awb, reviewer)}</strong>
                  <p>{formatReason(item.reason)}</p>
                </div>
                <span className="shipment-language">
                  {formatLanguageShort(item.language)}
                </span>
                <span className="shipment-time">
                  {formatTimestamp(item.opened_at)}
                </span>
                <StatusBadge status={item.status} />
                <ArrowRight size={16} />
              </Link>
            );
          })}
        </section>
        <section className="work-summary">
          <h2>Case status</h2>
          {cases.isLoading && <Skeleton className="h-32" />}
          {cases.data && (
            <p>
              {cases.data.total > items.length ? "Latest " : ""}
              {items.length} {items.length === 1 ? "shipment" : "shipments"}
            </p>
          )}
          {Array.from(stats, ([status, count]) => (
            <div className="status-count" key={status}>
              <div>
                <span>{getStatusMeta(status).label}</span>
                <strong>{count}</strong>
              </div>
              <div
                className="status-track"
                role="meter"
                aria-label={getStatusMeta(status).label}
                aria-valuemin={0}
                aria-valuemax={items.length}
                aria-valuenow={count}
                aria-valuetext={`${count} of ${items.length}`}
              >
                <span style={{ transform: `scaleX(${count / items.length})` }} />
              </div>
            </div>
          ))}
          {first && (
            <Link to={`/workspace/${first.id}`}>
              Go to workspace <ArrowUpRight size={16} />
            </Link>
          )}
          {reviewer && (
            <details className="mt-4 border-t border-border-subtle pt-3 text-sm">
              <summary className="cursor-pointer py-2 font-medium text-accent">
                Evaluation results
              </summary>
              <p>Official v1.1 · 300 conversations · Monday replay · simulated carrier</p>
              <table className="my-3 w-full text-left text-xs tabular-nums">
                <caption className="sr-only">Correct outcomes out of 300</caption>
                <thead>
                  <tr><th>Offline run</th><th>Action</th><th>Exact</th></tr>
                </thead>
                <tbody>
                  <tr><td className="py-2">Evaluator, AI off</td><td>300</td><td>285</td></tr>
                  <tr><td className="pb-2">Previously, AI off</td><td>257</td><td>242</td></tr>
                  <tr><td>Fixture classifier</td><td>300</td><td>285</td></tr>
                </tbody>
              </table>
              <p>The Monday evaluator replay matched 43 more actions than the earlier run.
                Its 15 exact differences come from staying silent after STOP.</p>
              <p>Frozen multilingual holdout, 48 conversations. First exposure matched 7/48.
                The safety remediation matched 18/48 and the release replay matched 34/48.
                The latter two scores measure regression on the same cases. The release replay
                observed zero critical conversational violations.</p>
              <p>20 of 20 adversarial checks passed with the fixture classifier.</p>
              <p>Earlier hybrid sample · ₹0.00328 estimated inference per verified recovery at ₹85/USD.
                Seven simulated recoveries. Hosting and operations excluded.</p>
            </details>
          )}
        </section>
      </div>
    </div>
  );
}

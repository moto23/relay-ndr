import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  ArrowRight,
  Clock,
  Inbox,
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
  formatLanguageShort,
  formatReason,
  getStatusMeta,
} from "../lib/status";
import { Button } from "../components/ui/Button";
import { EmptyState } from "../components/ui/EmptyState";
import { ErrorBanner } from "../components/ui/ErrorBanner";
import { Skeleton } from "../components/ui/Skeleton";
import { StatusBadge } from "../components/ui/StatusBadge";

const POLL_MS = 15_000;

interface MetricCellProps {
  label: string;
  value: string;
  note: string;
  accent?: "teal" | "blue" | "amber" | "neutral";
  unavailable?: boolean;
}

function MetricCell({
  label,
  value,
  note,
  accent = "neutral",
  unavailable = false,
}: MetricCellProps) {
  const valueClass = unavailable
    ? "text-ink-muted"
    : accent === "teal"
      ? "text-accent"
      : accent === "blue"
        ? "text-info"
        : accent === "amber"
          ? "text-amber"
          : "text-ink-primary";

  return (
    <div className="flex min-w-0 flex-col justify-between gap-2 px-5 py-4">
      <span className="text-xs font-medium text-ink-secondary">{label}</span>
      <div
        className={`tabular-nums text-[1.75rem] font-semibold leading-none tracking-[-0.025em] ${valueClass}`}
      >
        {value}
      </div>
      <p className="text-[0.6875rem] leading-snug text-ink-muted">{note}</p>
    </div>
  );
}

function toneBarColor(tone: string): string {
  switch (tone) {
    case "accent":
      return "bg-accent";
    case "info":
      return "bg-info";
    case "amber":
      return "bg-amber";
    case "coral":
      return "bg-coral";
    default:
      return "bg-border-control";
  }
}

export function CommandCenterPage() {
  const { token, identity, reviewer, setDemoFlag, signOut } = useAuth();
  const [autoRefresh, setAutoRefresh] = useState(true);

  const metricsQuery = useQuery({
    queryKey: ["metrics"],
    queryFn: ({ signal }) => fetchMetrics(token!, signal),
    enabled: Boolean(token),
    refetchInterval: autoRefresh ? POLL_MS : false,
  });

  const casesQuery = useQuery({
    queryKey: ["cases", "overview"],
    queryFn: ({ signal }) =>
      fetchCases(token!, { offset: 0, limit: 100 }, signal),
    enabled: Boolean(token),
    refetchInterval: autoRefresh ? POLL_MS : false,
  });

  const demo =
    metricsQuery.data?.demo ?? casesQuery.data?.demo ?? identity?.demo ?? false;

  useEffect(() => {
    if (metricsQuery.data) {
      setDemoFlag(metricsQuery.data.demo);
    } else if (casesQuery.data) {
      setDemoFlag(casesQuery.data.demo);
    }
  }, [metricsQuery.data, casesQuery.data, setDemoFlag]);

  const funnelData = useMemo(() => {
    const m = metricsQuery.data;
    if (!m) return [];
    return [
      { stage: "Total cases", count: m.cases, color: "#8EB9F3" },
      { stage: "Contacted", count: m.contacted, color: "#689CE6" },
      { stage: "Resolved", count: m.resolved, color: "#E5B76C" },
      { stage: "Rescued (proxy)", count: m.rescued, color: "#71CDBC" },
    ];
  }, [metricsQuery.data]);

  const statusBreakdown = useMemo(() => {
    const items = casesQuery.data?.items ?? [];
    const counts = new Map<string, number>();
    for (const item of items) {
      counts.set(item.status, (counts.get(item.status) ?? 0) + 1);
    }
    return Array.from(counts.entries())
      .map(([status, count]) => ({ status, count, meta: getStatusMeta(status) }))
      .sort((a, b) => b.count - a.count);
  }, [casesQuery.data]);

  const languageBreakdown = useMemo(() => {
    const items = casesQuery.data?.items ?? [];
    const counts = new Map<string, number>();
    for (const item of items) {
      counts.set(item.language, (counts.get(item.language) ?? 0) + 1);
    }
    return Array.from(counts.entries()).sort((a, b) => b[1] - a[1]);
  }, [casesQuery.data]);

  const lastUpdated = Math.max(
    metricsQuery.dataUpdatedAt || 0,
    casesQuery.dataUpdatedAt || 0,
  );
  const isRefreshing = metricsQuery.isFetching || casesQuery.isFetching;
  const recentCases = (casesQuery.data?.items ?? []).slice(0, 6);
  const totalCases = casesQuery.data?.total ?? 0;
  const loadedCases = casesQuery.data?.items.length ?? 0;
  const isSampled = totalCases > loadedCases;

  function handleRefresh() {
    void metricsQuery.refetch();
    void casesQuery.refetch();
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div className="min-w-0 space-y-1">
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="text-[1.375rem] font-semibold tracking-[-0.025em] text-ink-primary sm:text-2xl">
              Recovery command center
            </h1>
          </div>
          <p className="text-sm text-ink-secondary">
            Conversation-backed NDR recovery metrics and active exception queue.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {lastUpdated > 0 ? (
            <span className="tabular-nums text-xs text-ink-muted">
              Synced {formatClock(lastUpdated)}
            </span>
          ) : null}
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setAutoRefresh((prev) => !prev)}
            aria-pressed={autoRefresh}
            icon={
              autoRefresh ? (
                <Pause className="h-3.5 w-3.5" strokeWidth={2} />
              ) : (
                <Play className="h-3.5 w-3.5" strokeWidth={2} />
              )
            }
          >
            {autoRefresh ? "Pause polling" : "Resume polling"}
          </Button>
          <Button
            variant="secondary"
            size="sm"
            onClick={handleRefresh}
            loading={isRefreshing}
            icon={<RefreshCw className="h-3.5 w-3.5" strokeWidth={2} />}
          >
            Refresh
          </Button>
        </div>
      </div>

      {demo ? (
        <div className="flex items-start gap-2.5 rounded-[var(--radius-card)] border border-amber-border bg-amber-soft px-4 py-2.5 text-xs leading-relaxed text-ink-primary">
          <Clock
            className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber"
            strokeWidth={2}
            aria-hidden="true"
          />
          <p>
            <strong className="font-semibold text-amber">
              {reviewer ? "Isolated synthetic reviewer session." : "Synthetic demo environment."}
            </strong>{" "}
            {reviewer
              ? "Verified ledger states in this sandbox are simulated locally. Use fictional input only."
              : "Metrics reflect the isolated demo schema with a local classifier. There is no live TMS dispatcher."}
          </p>
        </div>
      ) : null}

      {metricsQuery.isError ? (
        <ErrorBanner
          error={metricsQuery.error}
          title="Unable to load recovery metrics"
          onRetry={() => void metricsQuery.refetch()}
          onSignOut={signOut}
        />
      ) : null}

      {/* Unified hairline metrics bar */}
      <section
        aria-label="Recovery metrics"
        className="overflow-hidden rounded-[var(--radius-panel)] border border-border-default bg-surface"
      >
        {metricsQuery.isLoading ? (
          <div className="grid grid-cols-1 divide-y divide-border-subtle sm:grid-cols-2 sm:divide-y-0 lg:grid-cols-5 lg:divide-x">
            {Array.from({ length: 5 }).map((_, i) => (
              <div key={i} className="space-y-3 px-5 py-4">
                <Skeleton className="h-3 w-24" />
                <Skeleton className="h-7 w-16" />
                <Skeleton className="h-3 w-36" />
              </div>
            ))}
          </div>
        ) : metricsQuery.data ? (
          <div className="grid grid-cols-1 divide-y divide-border-subtle sm:grid-cols-2 lg:grid-cols-5 lg:divide-x lg:divide-y-0">
            <MetricCell
              label="Total cases"
              value={formatCount(metricsQuery.data.cases)}
              note="Conversation-backed NDRs"
            />
            <MetricCell
              label="Contacted"
              value={formatCount(metricsQuery.data.contacted)}
              note="Inbound customer turn proxy"
              accent={metricsQuery.data.contacted > 0 ? "blue" : "neutral"}
            />
            <MetricCell
              label="Resolved"
              value={formatCount(metricsQuery.data.resolved)}
              note={
                demo
                  ? "Verified simulated ledger op"
                  : "Verified ledger operation"
              }
              accent={metricsQuery.data.resolved > 0 ? "amber" : "neutral"}
            />
            <MetricCell
              label="Rescued (proxy)"
              value={
                metricsQuery.data.rescued_pct === null
                  ? "Unavailable"
                  : formatPct(metricsQuery.data.rescued_pct)
              }
              note={
                metricsQuery.data.cases === 0
                  ? "No cases yet · delivery proxy"
                  : `${formatCount(metricsQuery.data.rescued)} of ${formatCount(metricsQuery.data.cases)} verified · delivery proxy`
              }
              accent={
                metricsQuery.data.rescued_pct !== null &&
                metricsQuery.data.rescued > 0
                  ? "teal"
                  : "neutral"
              }
              unavailable={metricsQuery.data.rescued_pct === null}
            />
            <MetricCell
              label="Mean resolution time"
              value={formatDuration(metricsQuery.data.mean_resolution_seconds)}
              note={
                metricsQuery.data.timed_cases > 0
                  ? `Opening to verified ledger · n=${formatCount(metricsQuery.data.timed_cases)}`
                  : "No verified timed cases yet"
              }
              unavailable={metricsQuery.data.mean_resolution_seconds === null}
            />
          </div>
        ) : null}
      </section>

      {/* Analytics row */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
        <section
          aria-labelledby="funnel-heading"
          className="rounded-[var(--radius-panel)] border border-border-default bg-surface p-5 lg:col-span-7"
        >
          <div className="mb-4">
            <h2
              id="funnel-heading"
              className="text-sm font-semibold text-ink-primary"
            >
              Recovery funnel
            </h2>
            <p className="mt-1 text-xs text-ink-secondary">
              Direct counts from <code className="font-mono text-ink-primary">GET /metrics</code>.
              Rescued counts verified re-attempt, address correction, or prepaid
              actions as a proxy for final delivery.
            </p>
          </div>

          {metricsQuery.isLoading ? (
            <Skeleton className="h-56 w-full" />
          ) : !metricsQuery.data || metricsQuery.data.cases === 0 ? (
            <EmptyState
              icon={<Inbox className="h-5 w-5" strokeWidth={1.75} />}
              title="No recovery cases recorded"
              description="Once conversation-backed NDR cases exist for this source, funnel counts will appear here."
              className="py-12"
            />
          ) : (
            <div
              className="h-56 w-full"
              role="img"
              aria-label="Horizontal bar chart of total cases, contacted, resolved, and rescued proxy counts"
            >
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={funnelData}
                  layout="vertical"
                  margin={{ top: 6, right: 24, bottom: 4, left: 10 }}
                >
                  <XAxis
                    type="number"
                    allowDecimals={false}
                    domain={[0, (dataMax: number) => Math.max(dataMax, 1)]}
                    tick={{ fill: "#8EA3B9", fontSize: 12 }}
                    axisLine={{ stroke: "#243242" }}
                    tickLine={false}
                  />
                  <YAxis
                    type="category"
                    dataKey="stage"
                    width={132}
                    tick={{ fill: "#E8EEF5", fontSize: 12 }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip
                    cursor={{ fill: "rgba(35, 51, 68, 0.48)" }}
                    contentStyle={{
                      backgroundColor: "#1D2A38",
                      border: "1px solid #324155",
                      borderRadius: "8px",
                      color: "#E8EEF5",
                      fontSize: "12px",
                    }}
                    labelStyle={{ color: "#A6B7C9", marginBottom: "2px" }}
                  />
                  <Bar
                    dataKey="count"
                    radius={[0, 5, 5, 0]}
                    barSize={22}
                    isAnimationActive={false}
                  >
                    {funnelData.map((entry) => (
                      <Cell key={entry.stage} fill={entry.color} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </section>

        <section
          aria-labelledby="distribution-heading"
          className="flex flex-col rounded-[var(--radius-panel)] border border-border-default bg-surface p-5 lg:col-span-5"
        >
          <div className="mb-4">
            <h2
              id="distribution-heading"
              className="text-sm font-semibold text-ink-primary"
            >
              Queue composition
            </h2>
            <p className="mt-1 text-xs text-ink-secondary">
              {casesQuery.data
                ? isSampled
                  ? `Computed from the first ${formatCount(loadedCases)} of ${formatCount(totalCases)} loaded cases.`
                  : `Computed across all ${formatCount(loadedCases)} loaded cases.`
                : "Status and language distribution from active queue."}
            </p>
          </div>

          {casesQuery.isLoading ? (
            <div className="space-y-3">
              {Array.from({ length: 4 }).map((_, i) => (
                <Skeleton key={i} className="h-7 w-full" />
              ))}
            </div>
          ) : casesQuery.isError ? (
            <ErrorBanner
              error={casesQuery.error}
              onRetry={() => void casesQuery.refetch()}
              onSignOut={signOut}
            />
          ) : statusBreakdown.length === 0 ? (
            <p className="text-sm text-ink-muted">
              No active cases to break down.
            </p>
          ) : (
            <div className="flex flex-1 flex-col justify-between gap-5">
              <div className="space-y-3">
                {statusBreakdown.map(({ status, count, meta }) => {
                  const pct =
                    loadedCases > 0 ? Math.round((count / loadedCases) * 100) : 0;
                  return (
                    <div
                      key={status}
                      className="flex items-center justify-between gap-3"
                    >
                      <StatusBadge status={status} />
                      <div className="flex min-w-0 flex-1 items-center gap-2.5">
                        <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-surface-elevated">
                          <div
                            className={`h-full rounded-full ${toneBarColor(meta.tone)}`}
                            style={{ width: `${pct}%` }}
                          />
                        </div>
                        <span className="tabular-nums w-7 text-end text-xs font-semibold text-ink-primary">
                          {formatCount(count)}
                        </span>
                      </div>
                    </div>
                  );
                })}
              </div>

              <div className="border-t border-border-subtle pt-4">
                <h3 className="mb-2.5 text-[0.6875rem] font-medium uppercase tracking-[0.06em] text-ink-muted">
                  Languages
                </h3>
                <div className="flex flex-wrap gap-2">
                  {languageBreakdown.map(([lang, count]) => (
                    <span
                      key={lang}
                      className="inline-flex items-center gap-1.5 rounded-full border border-border-default bg-surface-elevated px-2.5 py-0.5 text-xs text-ink-secondary"
                    >
                      <span>{formatLanguageShort(lang)}</span>
                      <span className="tabular-nums font-semibold text-ink-primary">
                        {formatCount(count)}
                      </span>
                    </span>
                  ))}
                </div>
              </div>
            </div>
          )}
        </section>
      </div>

      {/* Recent shipments table */}
      <section
        aria-labelledby="recent-cases-heading"
        className="overflow-hidden rounded-[var(--radius-panel)] border border-border-default bg-surface"
      >
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle px-5 py-3.5">
          <div>
            <h2
              id="recent-cases-heading"
              className="text-sm font-semibold text-ink-primary"
            >
              Recent shipments
            </h2>
            <p className="mt-0.5 text-xs text-ink-secondary">
              Open a shipment directly in the three-panel investigation workspace.
            </p>
          </div>
          <Link
            to="/cases"
            className="inline-flex items-center gap-1.5 text-xs font-medium text-accent hover:text-accent-bright"
          >
            <span>View all cases</span>
            <ArrowRight className="h-3.5 w-3.5" strokeWidth={2} aria-hidden="true" />
          </Link>
        </div>

        {casesQuery.isLoading ? (
          <div className="space-y-3 p-5">
            {Array.from({ length: 3 }).map((_, i) => (
              <Skeleton key={i} className="h-11 w-full" />
            ))}
          </div>
        ) : casesQuery.isError ? (
          <div className="p-5">
            <ErrorBanner
              error={casesQuery.error}
              onRetry={() => void casesQuery.refetch()}
              onSignOut={signOut}
            />
          </div>
        ) : recentCases.length === 0 ? (
          <div className="p-5">
            <EmptyState
              icon={<Inbox className="h-5 w-5" strokeWidth={1.75} />}
              title="No shipment cases yet"
              description="New NDR recovery cases from the configured source will appear here automatically."
            />
          </div>
        ) : (
          <>
            <div className="hidden overflow-x-auto md:block">
              <table className="w-full text-start text-sm">
                <thead className="border-b border-border-subtle bg-rail/60 text-[0.6875rem] font-medium uppercase tracking-[0.04em] text-ink-muted">
                  <tr>
                    <th scope="col" className="px-5 py-2.5 text-start">AWB / NDR ID</th>
                    <th scope="col" className="px-4 py-2.5 text-start">Brand</th>
                    <th scope="col" className="px-4 py-2.5 text-start">Reason</th>
                    <th scope="col" className="px-4 py-2.5 text-start">Lang</th>
                    <th scope="col" className="px-4 py-2.5 text-start">Status</th>
                    <th scope="col" className="px-4 py-2.5 text-start">Opened</th>
                    <th scope="col" className="px-5 py-2.5 text-end">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border-subtle">
                  {recentCases.map((item) => (
                    <tr
                      key={item.id}
                      className="transition-colors duration-150 hover:bg-surface-elevated/60"
                    >
                      <td className="px-5 py-3">
                        <div className="font-mono text-xs font-medium text-ink-primary">
                          {item.awb}
                        </div>
                        <div className="font-mono text-[0.6875rem] text-ink-muted">
                          {item.ndr_id}
                        </div>
                      </td>
                      <td className="px-4 py-3 text-xs text-ink-secondary">
                        {item.brand}
                      </td>
                      <td className="px-4 py-3 text-[0.8125rem] text-ink-primary">
                        {formatReason(item.reason)}
                      </td>
                      <td className="px-4 py-3 text-xs text-ink-secondary">
                        {formatLanguageShort(item.language)}
                      </td>
                      <td className="px-4 py-3">
                        <StatusBadge status={item.status} />
                      </td>
                      <td className="tabular-nums whitespace-nowrap px-4 py-3 text-xs text-ink-secondary">
                        {formatTimestamp(item.opened_at)}
                      </td>
                      <td className="px-5 py-3 text-end">
                        <Link
                          to={`/workspace/${item.id}`}
                          className="btn-press inline-flex h-8 items-center gap-1.5 rounded-[var(--radius-control)] border border-border-default bg-surface-elevated px-3 text-xs font-medium text-ink-primary no-underline hover:border-accent-border hover:bg-accent-soft hover:text-accent"
                        >
                          <span>Investigate</span>
                          <ArrowRight className="h-3.5 w-3.5" strokeWidth={2} aria-hidden="true" />
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <ul className="divide-y divide-border-subtle md:hidden">
              {recentCases.map((item) => (
                <li key={item.id} className="space-y-2.5 p-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-mono text-xs font-semibold text-ink-primary">
                      {item.awb}
                    </span>
                    <StatusBadge status={item.status} />
                  </div>
                  <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-ink-secondary">
                    <span>{formatReason(item.reason)}</span>
                    <span>{item.brand}</span>
                    <span>{formatLanguageShort(item.language)}</span>
                  </div>
                  <div className="flex items-center justify-between pt-1">
                    <span className="tabular-nums text-xs text-ink-muted">
                      {formatTimestamp(item.opened_at)}
                    </span>
                    <Link
                      to={`/workspace/${item.id}`}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-accent hover:text-accent-bright"
                    >
                      <span>Investigate</span>
                      <ArrowRight className="h-3.5 w-3.5" strokeWidth={2} aria-hidden="true" />
                    </Link>
                  </div>
                </li>
              ))}
            </ul>
          </>
        )}
      </section>

      <div className="sr-only" role="status">
        {metricsQuery.data
          ? `Loaded ${metricsQuery.data.cases} total cases.`
          : ""}
      </div>
    </div>
  );
}

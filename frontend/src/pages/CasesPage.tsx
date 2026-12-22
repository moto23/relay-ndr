import { shipmentName } from "../lib/status";
import { useEffect, useState, type FormEvent } from "react";
import { useReviewFilters, useSaveFilters } from "../lib/useReviewFilters";
import { Link } from "react-router-dom";
import { keepPreviousData, useQuery } from "@tanstack/react-query";
import {
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  FilterX,
  Inbox,
  RefreshCw,
  Search,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { fetchCases } from "../lib/api";
import { formatCount, formatTimestamp } from "../lib/format";
import {
  KNOWN_REASONS,
  KNOWN_STATUSES,
  LANGUAGES,
  formatLanguageShort,
  formatReason,
  getStatusMeta,
} from "../lib/status";
import type { Language } from "../types/api";
import { Button } from "../components/ui/Button";
import { EmptyState } from "../components/ui/EmptyState";
import { ErrorBanner } from "../components/ui/ErrorBanner";
import { Skeleton } from "../components/ui/Skeleton";
import { StatusBadge } from "../components/ui/StatusBadge";

const PAGE_SIZES = [10, 25, 50, 100] as const;

export function CasesPage() {
  const { token, reviewer, setDemoFlag, signOut } = useAuth();

  const saved = useReviewFilters(reviewer);
  const [status, setStatus] = useState<string>(saved.status);
  const [reason, setReason] = useState<string>(saved.reason);
  const [language, setLanguage] = useState<Language | "">(saved.language);
  const [brandDraft, setBrandDraft] = useState(saved.brand);
  const [brandApplied, setBrandApplied] = useState(saved.brand);
  const [limit, setLimit] = useState<number>(
    PAGE_SIZES.find(size => size === saved.limit) ?? (reviewer ? 10 : 25),
  );
  const [offset, setOffset] = useState(saved.offset === limit && limit === 10 ? limit : 0);
  useSaveFilters(reviewer, saved.setParams, {
    status, reason, language, brand: brandApplied, offset, limit: limit === 10 ? 0 : limit,
  });

  const query = useQuery({
    queryKey: [
      "cases",
      "list",
      { status, reason, language, brand: brandApplied, offset, limit },
    ],
    queryFn: ({ signal }) =>
      fetchCases(
        token!,
        {
          status: status || undefined,
          reason: reason || undefined,
          language: language || undefined,
          brand: brandApplied || undefined,
          offset,
          limit,
        },
        signal,
      ),
    enabled: Boolean(token),
    placeholderData: keepPreviousData,
  });

  useEffect(() => {
    if (query.data) setDemoFlag(query.data.demo);
  }, [query.data, setDemoFlag]);

  const total = query.data?.total ?? 0;
  const items = query.data?.items ?? [];
  const hasFilters = Boolean(status || reason || language || brandApplied);
  const startRow = total === 0 ? 0 : offset + 1;
  const endRow = Math.min(offset + items.length, total);
  const canPrev = offset > 0;
  const canNext = offset + limit < total;

  function applyBrand(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBrandApplied(brandDraft.trim());
    setOffset(0);
  }

  function clearFilters() {
    setStatus("");
    setReason("");
    setLanguage("");
    setBrandDraft("");
    setBrandApplied("");
    setOffset(0);
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="text-[1.375rem] font-semibold tracking-[-0.025em] text-ink-primary sm:text-2xl">
              Shipment cases
            </h1>
          </div>
        </div>

        <Button
          variant="secondary"
          size="sm"
          onClick={() => void query.refetch()}
          loading={query.isFetching}
          icon={<RefreshCw className="h-3.5 w-3.5" strokeWidth={2} />}
        >
          Refresh
        </Button>
      </div>

      <section
        aria-label="Case filters"
        className="rounded-[var(--radius-panel)] border border-border-default bg-surface p-4"
      >
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-12">
          <div className="lg:col-span-3">
            <label
              htmlFor="filter-status"
              className="mb-1 block text-xs font-medium text-ink-secondary"
            >
              Status
            </label>
            <select
              id="filter-status"
              value={status}
              onChange={(e) => {
                setStatus(e.target.value);
                setOffset(0);
              }}
              className="h-9 w-full rounded-[var(--radius-control)] border border-border-control bg-canvas px-3 text-base text-ink-primary focus:border-accent sm:text-sm"
            >
              <option value="">All statuses</option>
              {KNOWN_STATUSES.map((value) => (
                <option key={value} value={value}>
                  {getStatusMeta(value).label}
                </option>
              ))}
            </select>
          </div>

          <div className="lg:col-span-3">
            <label
              htmlFor="filter-reason"
              className="mb-1 block text-xs font-medium text-ink-secondary"
            >
              Delivery issue
            </label>
            <select
              id="filter-reason"
              value={reason}
              onChange={(e) => {
                setReason(e.target.value);
                setOffset(0);
              }}
              className="h-9 w-full rounded-[var(--radius-control)] border border-border-control bg-canvas px-3 text-base text-ink-primary focus:border-accent sm:text-sm"
            >
              <option value="">All reasons</option>
              {KNOWN_REASONS.map((value) => (
                <option key={value} value={value}>
                  {formatReason(value)}
                </option>
              ))}
            </select>
          </div>

          <div className="lg:col-span-2">
            <label
              htmlFor="filter-language"
              className="mb-1 block text-xs font-medium text-ink-secondary"
            >
              Language
            </label>
            <select
              id="filter-language"
              value={language}
              onChange={(e) => {
                setLanguage(e.target.value as Language | "");
                setOffset(0);
              }}
              className="h-9 w-full rounded-[var(--radius-control)] border border-border-control bg-canvas px-3 text-base text-ink-primary focus:border-accent sm:text-sm"
            >
              <option value="">All languages</option>
              {LANGUAGES.map((lang) => (
                <option key={lang.value} value={lang.value}>
                  {lang.label}
                </option>
              ))}
            </select>
          </div>

          <form onSubmit={applyBrand} className="lg:col-span-4">
            <label
              htmlFor="filter-brand"
              className="mb-1 block text-xs font-medium text-ink-secondary"
            >
              Brand
            </label>
            <div className="flex gap-2">
              <div className="relative min-w-0 flex-1">
                <Search
                  className="pointer-events-none absolute start-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-ink-muted"
                  strokeWidth={1.9}
                  aria-hidden="true"
                />
                <input
                  id="filter-brand"
                  maxLength={64}
                  type="text"
                  value={brandDraft}
                  onChange={(e) => setBrandDraft(e.target.value)}
                  placeholder="Brand name"
                  className="h-9 w-full rounded-[var(--radius-control)] border border-border-control bg-canvas ps-8 pe-3 text-base text-ink-primary placeholder:text-ink-muted focus:border-accent sm:text-sm"
                />
              </div>
              <Button type="submit" variant="secondary" size="sm" className="h-9">
                Apply
              </Button>
            </div>
          </form>
        </div>

        {hasFilters ? (
          <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-border-subtle pt-3">
            <div className="flex flex-wrap items-center gap-2 text-xs text-ink-secondary">
              <span>Active:</span>
              {status ? (
                <span className="rounded-full border border-border-default bg-surface-elevated px-2.5 py-0.5 text-ink-primary">
                  Status: {getStatusMeta(status).label}
                </span>
              ) : null}
              {reason ? (
                <span className="rounded-full border border-border-default bg-surface-elevated px-2.5 py-0.5 text-ink-primary">
                  Reason: {formatReason(reason)}
                </span>
              ) : null}
              {language ? (
                <span className="rounded-full border border-border-default bg-surface-elevated px-2.5 py-0.5 text-ink-primary">
                  Language: {formatLanguageShort(language)}
                </span>
              ) : null}
              {brandApplied ? (
                <span className="rounded-full border border-border-default bg-surface-elevated px-2.5 py-0.5 text-ink-primary">
                  Brand: {brandApplied}
                </span>
              ) : null}
            </div>
            <Button
              variant="ghost"
              size="sm"
              onClick={clearFilters}
              icon={<FilterX className="h-3.5 w-3.5" strokeWidth={2} />}
            >
              Clear filters
            </Button>
          </div>
        ) : null}
      </section>

      {query.isError ? (
        <ErrorBanner
          error={query.error}
          title="Unable to load shipment cases"
          onRetry={() => void query.refetch()}
          onSignOut={signOut}
        />
      ) : null}

      <section
        aria-label="Shipment case results"
        className="overflow-hidden rounded-[var(--radius-panel)] border border-border-default bg-surface"
      >
        {query.isLoading ? (
          <div className="space-y-3 p-5">
            {Array.from({ length: 6 }).map((_, i) => (
              <Skeleton key={i} className="h-11 w-full" />
            ))}
          </div>
        ) : items.length === 0 ? (
          <div className="p-6">
            <EmptyState
              icon={<Inbox className="h-5 w-5" strokeWidth={1.75} />}
              title={
                hasFilters
                  ? "No cases match those filters"
                  : "No shipment cases yet"
              }
              description={
                hasFilters
                  ? "Exact-match filters are active. Clear or broaden them to see available shipments."
                  : "Conversation-backed NDR cases from the configured source will appear here."
              }
              action={
                hasFilters ? (
                  <Button variant="secondary" size="sm" onClick={clearFilters}>
                    Clear filters
                  </Button>
                ) : undefined
              }
            />
          </div>
        ) : (
          <>
            <div className="hidden overflow-x-auto md:block">
              <table className="w-full text-start text-sm">
                <thead className="border-b border-border-subtle bg-rail/60 text-[0.6875rem] font-medium uppercase tracking-[0.04em] text-ink-muted">
                  <tr>
                    <th scope="col" className="px-5 py-2.5 text-start">{reviewer ? "Shipment" : "AWB / NDR ID"}</th>
                    <th scope="col" className="px-4 py-2.5 text-start">Brand</th>
                    <th scope="col" className="px-4 py-2.5 text-start">Delivery issue</th>
                    <th scope="col" className="px-4 py-2.5 text-start">Language</th>
                    <th scope="col" className="px-4 py-2.5 text-start">Status</th>
                    <th scope="col" className="px-4 py-2.5 text-start">Opened</th>
                    <th scope="col" className="px-5 py-2.5 text-end">Workspace</th>
                  </tr>
                </thead>
                <tbody
                  className={`divide-y divide-border-subtle transition-opacity duration-150 ${
                    query.isPlaceholderData ? "opacity-60" : "opacity-100"
                  }`}
                >
                  {items.map((item) => (
                    <tr
                      key={item.id}
                      className="transition-colors duration-150 hover:bg-surface-elevated/60"
                    >
                      <td className="px-5 py-3">
                        <div className="font-mono text-xs font-medium text-ink-primary">
                          {shipmentName(item.awb, reviewer)}
                        </div>
                        {!reviewer && <div className="font-mono text-[0.6875rem] text-ink-muted">
                          {item.ndr_id}
                        </div>}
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
              {items.map((item) => (
                <li key={item.id} className="space-y-2.5 p-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="min-w-0">
                      <div className="font-mono text-xs font-semibold text-ink-primary">
                        {shipmentName(item.awb, reviewer)}
                      </div>
                      {!reviewer && <div className="font-mono text-[0.6875rem] text-ink-muted">
                        {item.ndr_id}
                      </div>}
                    </div>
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

            <div className="flex flex-col gap-3 border-t border-border-subtle bg-rail/55 px-4 py-3 sm:flex-row sm:items-center sm:justify-between sm:px-5">
              <div className="flex flex-wrap items-center gap-3 text-xs text-ink-secondary">
                <span className="tabular-nums" role="status">
                  Showing {formatCount(startRow)}–{formatCount(endRow)} of{" "}
                  {formatCount(total)}
                </span>
                <label className="inline-flex items-center gap-1.5">
                  <span>Rows</span>
                  <select
                    value={limit}
                    onChange={(e) => {
                      setLimit(Number(e.target.value));
                      setOffset(0);
                    }}
                    className="h-8 rounded-[var(--radius-control)] border border-border-control bg-canvas px-2 text-xs text-ink-primary focus:border-accent"
                  >
                    {PAGE_SIZES.map((size) => (
                      <option key={size} value={size}>
                        {size}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              <div className="flex items-center gap-2">
                <Button
                  variant="secondary"
                  size="sm"
                  disabled={!canPrev}
                  onClick={() => setOffset((prev) => Math.max(0, prev - limit))}
                  icon={<ChevronLeft className="h-3.5 w-3.5" strokeWidth={2} />}
                >
                  Previous
                </Button>
                <Button
                  variant="secondary"
                  size="sm"
                  disabled={!canNext}
                  onClick={() => setOffset((prev) => prev + limit)}
                >
                  <span>Next</span>
                  <ChevronRight className="h-3.5 w-3.5" strokeWidth={2} aria-hidden="true" />
                </Button>
              </div>
            </div>
          </>
        )}
      </section>
    </div>
  );
}

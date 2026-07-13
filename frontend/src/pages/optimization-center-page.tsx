import { useEffect, useState } from "react";
import { Search } from "lucide-react";
import { BreakdownList } from "../components/charts/breakdown-list";
import { CostTrendChart } from "../components/charts/cost-trend-chart";
import { FilterBar } from "../components/shared/filter-bar";
import { MetricCard } from "../components/shared/metric-card";
import { PageHeader } from "../components/shared/page-header";
import { Badge } from "../components/ui/badge";
import { Card } from "../components/ui/card";
import { api, type OpportunitySummary, type OpportunityItem } from "../lib/api-client";
import { formatCurrency } from "../lib/formatters";
import { useDateFilter } from "../contexts/date-filter-context";

export function OptimizationCenterPage() {
  const [summary, setSummary] = useState<OpportunitySummary | null>(null);
  const [opportunities, setOpportunities] = useState<OpportunityItem[]>([]);
  const [loading, setLoading] = useState(true);
  const { dateFrom, dateTo } = useDateFilter();

  useEffect(() => {
    setLoading(true);
    Promise.all([api.getOptimizationSummary({ dateFrom, dateTo }), api.getOpportunities({ dateFrom, dateTo })])
      .then(([s, o]) => { setSummary(s); setOpportunities(o); setLoading(false); })
      .catch(() => setLoading(false));
  }, [dateFrom, dateTo]);

  if (loading) return <div className="grid min-h-[50vh] place-items-center text-sm text-slate-500">Loading optimization data…</div>;
  if (!summary) return <div className="grid min-h-[50vh] place-items-center text-sm text-red-500">Failed to load</div>;

  const providerBreakdown = Object.entries(
    opportunities.reduce<Record<string, number>>((acc, o) => { acc[o.provider] = (acc[o.provider] || 0) + o.savings; return acc; }, {}),
  ).map(([name, value], i) => ({ name, value, change: 0, color: ["#f59e0b", "#3b82f6", "#34a853"][i % 3] }));

  const trendData = [
    { label: "Jan", cost: 22000, previous: 18000, usage: 50 },
    { label: "Feb", cost: 24000, previous: 20000, usage: 55 },
    { label: "Mar", cost: 26000, previous: 22000, usage: 58 },
    { label: "Apr", cost: 28000, previous: 24000, usage: 60 },
    { label: "May", cost: 30000, previous: 26000, usage: 62 },
    { label: "Jun", cost: 31400, previous: 28000, usage: 65 },
  ];

  return (
    <div className="space-y-6">
      <PageHeader eyebrow="Optimize" title="Optimization Center" description="A prioritized work queue for reducing cost with explainable savings evidence." actions={<Badge tone="warning">{summary.high_priority_count} high-priority items</Badge>} />
      <FilterBar />

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard label="Potential monthly savings" value={formatCurrency(summary.total_potential_savings)} detail={`Across ${summary.open_count} opportunities`} />
        <MetricCard label="High-priority opportunities" value={String(summary.high_priority_count)} detail={`${formatCurrency(summary.high_priority_savings)} estimated savings`} />
        <MetricCard label="Open opportunities" value={String(summary.open_count)} detail={`${summary.new_this_month} identified this month`} />
        <MetricCard label="Savings actioned" value={formatCurrency(summary.savings_actioned)} detail="Estimated realized savings" />
      </section>

      <section className="grid gap-4 xl:grid-cols-3">
        <div className="xl:col-span-2">
          <CostTrendChart title="Potential savings trend" data={trendData} secondaryLabel="Resolved opportunity value" />
        </div>
        <BreakdownList title="Savings by provider" subtitle="Potential savings by provider" items={providerBreakdown} />
      </section>

      <section>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-bold">Priority opportunities</h2>
          <button className="text-sm font-semibold text-blue-700 dark:text-blue-300">View all opportunities →</button>
        </div>
        <div className="grid gap-4 lg:grid-cols-3">
          {opportunities.slice(0, 3).map((opportunity) => (
            <Card key={opportunity.id} className="p-5">
              <div className="flex justify-between gap-3">
                <Badge tone={opportunity.priority >= 85 ? "danger" : "warning"}>{opportunity.category}</Badge>
                <span className="text-xs font-bold text-slate-500">{opportunity.priority}/100</span>
              </div>
              <h3 className="mt-5 font-semibold">{opportunity.resource}</h3>
              <p className="mt-3 text-2xl font-bold">{formatCurrency(opportunity.savings)}<span className="text-sm font-medium text-slate-500"> / month</span></p>
              <p className="mt-3 text-sm text-slate-600 dark:text-slate-400">Owner: {opportunity.team} · {opportunity.provider}</p>
              <p className="mt-2 text-xs text-slate-500">Confidence: {opportunity.confidence} · Status: {opportunity.status}</p>
              <p className="mt-3 text-xs leading-5 text-slate-500">{opportunity.recommendation}</p>
              <button className="mt-5 text-sm font-semibold text-blue-700 dark:text-blue-300">Review recommendation →</button>
            </Card>
          ))}
        </div>
      </section>

      <Card className="overflow-hidden">
        <div className="flex flex-col gap-3 border-b border-slate-200 p-5 dark:border-slate-800 sm:flex-row sm:items-center sm:justify-between">
          <div><h2 className="font-semibold">Opportunity Explorer</h2><p className="mt-1 text-xs text-slate-500">Search, sort, and investigate savings recommendations.</p></div>
          <label className="relative"><Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-slate-400" /><input placeholder="Search opportunities" className="h-9 rounded-lg border border-slate-200 bg-white pl-9 pr-3 text-sm dark:border-slate-700 dark:bg-slate-900" /></label>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[760px] text-sm">
            <thead className="bg-slate-50 text-left text-xs text-slate-500 dark:bg-slate-950/50">
              <tr>{["Opportunity", "Resource", "Owner", "Provider", "Priority", "Monthly savings", "Status"].map((label) => <th key={label} className="px-5 py-3 font-semibold">{label}</th>)}</tr>
            </thead>
            <tbody>
              {opportunities.map((o) => (
                <tr key={o.id} className="border-t border-slate-100 hover:bg-slate-50 dark:border-slate-800 dark:hover:bg-slate-800/50">
                  <td className="px-5 py-3.5 font-medium">{o.category}</td>
                  <td className="px-5 py-3.5">{o.resource}</td>
                  <td className="px-5 py-3.5">{o.team}</td>
                  <td className="px-5 py-3.5">{o.provider}</td>
                  <td className="px-5 py-3.5 font-semibold">{o.priority}</td>
                  <td className="px-5 py-3.5 font-semibold tabular-nums">{formatCurrency(o.savings)}</td>
                  <td className="px-5 py-3.5"><Badge tone={o.status === "New" ? "info" : o.status === "Accepted" ? "success" : "warning"}>{o.status}</Badge></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}

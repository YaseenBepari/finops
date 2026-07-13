import { useEffect, useState } from "react";
import { AlertTriangle, Shield, Zap } from "lucide-react";
import { FilterBar } from "../components/shared/filter-bar";
import { MetricCard } from "../components/shared/metric-card";
import { PageHeader } from "../components/shared/page-header";
import { Badge } from "../components/ui/badge";
import { Card } from "../components/ui/card";
import { api, type AnomalySummary } from "../lib/api-client";
import { formatCurrency } from "../lib/formatters";
import { useDateFilter } from "../contexts/date-filter-context";

const severityColors: Record<string, string> = { HIGH: "danger", MEDIUM: "warning", LOW: "info" };
const typeIcons: Record<string, typeof Zap> = { SPIKE: Zap, DROP: AlertTriangle, TREND_CHANGE: Shield, OUTLIER: AlertTriangle };

export function AnomalyPage() {
  const [data, setData] = useState<AnomalySummary | null>(null);
  const [loading, setLoading] = useState(true);
  const { dateFrom, dateTo } = useDateFilter();

  useEffect(() => {
    setLoading(true);
    api.getAnomalies({ dateFrom, dateTo }).then((d) => { setData(d); setLoading(false); }).catch(() => setLoading(false));
  }, [dateFrom, dateTo]);

  if (loading) return <div className="grid min-h-[50vh] place-items-center text-sm text-slate-500">Loading anomalies…</div>;
  if (!data) return <div className="grid min-h-[50vh] place-items-center text-sm text-red-500">Failed to load</div>;

  return (
    <div className="space-y-6">
      <PageHeader eyebrow="Intelligence" title="Anomaly Detection" description="Z-score analysis identifies unusual cost patterns — spikes, drops, and trend changes." actions={<Badge tone="danger">{data.high_severity} high-severity alerts</Badge>} />
      <FilterBar />

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard label="Total anomalies" value={String(data.total_anomalies)} detail="Detected this period" accent="danger" />
        <MetricCard label="High severity" value={String(data.high_severity)} detail="Require immediate attention" accent="danger" />
        <MetricCard label="Unacknowledged" value={String(data.unacknowledged)} detail="Awaiting investigation" accent="warning" />
        <MetricCard label="Total impact" value={formatCurrency(data.total_impact_usd)} detail="Estimated cost variance" />
      </section>

      <section className="space-y-4">
        <h2 className="text-lg font-bold">Detected Anomalies</h2>
        {data.anomalies.map((anomaly) => {
          const Icon = typeIcons[anomaly.anomaly_type] || AlertTriangle;
          return (
            <Card key={anomaly.id} className="p-5">
              <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-3">
                    <div className={`flex size-10 items-center justify-center rounded-lg ${anomaly.severity === "HIGH" ? "bg-red-100 text-red-600 dark:bg-red-950 dark:text-red-400" : anomaly.severity === "MEDIUM" ? "bg-amber-100 text-amber-600 dark:bg-amber-950 dark:text-amber-400" : "bg-blue-100 text-blue-600 dark:bg-blue-950 dark:text-blue-400"}`}>
                      <Icon className="size-5" />
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <Badge tone={severityColors[anomaly.severity] as any}>{anomaly.severity}</Badge>
                        <Badge tone="info">{anomaly.anomaly_type.replace("_", " ")}</Badge>
                        {!anomaly.acknowledged && <Badge tone="warning">Unresolved</Badge>}
                      </div>
                      <p className="mt-2 font-semibold">{anomaly.description}</p>
                    </div>
                  </div>
                  <div className="mt-4 flex flex-wrap gap-4 text-sm text-slate-500">
                    <span>Date: <strong className="text-slate-800 dark:text-slate-200">{anomaly.date}</strong></span>
                    <span>Team: <strong className="text-slate-800 dark:text-slate-200">{anomaly.team}</strong></span>
                    <span>Provider: <strong className="text-slate-800 dark:text-slate-200">{anomaly.provider}</strong></span>
                  </div>
                </div>
                <div className="flex flex-col items-end gap-1 text-right">
                  <div className="text-sm text-slate-500">Baseline → Actual</div>
                  <div className="text-lg font-bold tabular-nums">
                    {formatCurrency(anomaly.baseline_cost)} → {formatCurrency(anomaly.actual_cost)}
                  </div>
                  <div className={`text-sm font-semibold ${anomaly.variance_pct > 0 ? "text-red-600" : "text-green-600"}`}>
                    {anomaly.variance_pct > 0 ? "+" : ""}{anomaly.variance_pct.toFixed(1)}%
                  </div>
                </div>
              </div>
            </Card>
          );
        })}
      </section>
    </div>
  );
}

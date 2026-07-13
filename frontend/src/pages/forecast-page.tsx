import { useEffect, useState } from "react";
import { TrendingUp } from "lucide-react";
import { FilterBar } from "../components/shared/filter-bar";
import { MetricCard } from "../components/shared/metric-card";
import { PageHeader } from "../components/shared/page-header";
import { Badge } from "../components/ui/badge";
import { Card } from "../components/ui/card";
import { api, type ForecastSummary } from "../lib/api-client";
import { formatCurrency } from "../lib/formatters";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useDateFilter } from "../contexts/date-filter-context";

export function ForecastPage() {
  const [data, setData] = useState<ForecastSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const { dateFrom, dateTo } = useDateFilter();

  useEffect(() => {
    setLoading(true);
    api.getForecasts({ dateFrom, dateTo }).then((d) => { setData(d); setLoading(false); }).catch(() => setLoading(false));
  }, [dateFrom, dateTo]);

  if (loading) return <div className="grid min-h-[50vh] place-items-center text-sm text-slate-500">Loading forecast…</div>;
  if (!data) return <div className="grid min-h-[50vh] place-items-center text-sm text-red-500">Failed to load</div>;

  const chartData = data.trend.map((p) => ({
    month: p.month,
    cost: p.actual_amount ?? p.forecast_amount,
    forecast: p.is_forecast ? p.forecast_amount : undefined,
    lower: p.is_forecast ? p.lower_bound : undefined,
    upper: p.is_forecast ? p.upper_bound : undefined,
  }));

  return (
    <div className="space-y-6">
      <PageHeader eyebrow="Intelligence" title="Cost Forecasting" description="Linear regression projections based on historical spend patterns with confidence intervals." actions={<Badge tone="info"><TrendingUp className="mr-1 inline-block size-3" />Powered by ML</Badge>} />
      <FilterBar />

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard label="Next month forecast" value={formatCurrency(data.next_month_forecast)} detail="July 2026 projection" />
        <MetricCard label="3-month total forecast" value={formatCurrency(data.three_month_forecast)} detail="Jul–Sep 2026 combined" />
        <MetricCard label="Forecast method" value={data.forecast_method.replace("_", " ")} detail={`${data.history_months_used} months of history used`} />
        <MetricCard label="Confidence level" value={data.confidence_level} detail="Based on historical variance" />
      </section>

      <Card className="p-5 sm:p-6">
        <h2 className="mb-1 font-semibold">Spend Trend + Forecast</h2>
        <p className="mb-6 text-xs text-slate-500">Historical actuals (solid) and projected spend (dashed) with confidence bands</p>
        <ResponsiveContainer width="100%" height={360}>
          <AreaChart data={chartData} margin={{ top: 5, right: 20, bottom: 5, left: 10 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--color-slate-200, #e2e8f0)" />
            <XAxis dataKey="month" tick={{ fontSize: 12 }} />
            <YAxis tickFormatter={(v: number) => `$${(v / 1000).toFixed(0)}K`} tick={{ fontSize: 12 }} />
            <Tooltip formatter={(v: number) => formatCurrency(v)} />
            <Area type="monotone" dataKey="upper" stroke="none" fill="#3b82f620" />
            <Area type="monotone" dataKey="lower" stroke="none" fill="#ffffff" />
            <Area type="monotone" dataKey="cost" stroke="#3b82f6" fill="#3b82f620" strokeWidth={2} dot={{ r: 4 }} name="Actual" />
            <Area type="monotone" dataKey="forecast" stroke="#f59e0b" fill="#f59e0b20" strokeWidth={2} strokeDasharray="6 4" dot={{ r: 4 }} name="Forecast" />
          </AreaChart>
        </ResponsiveContainer>
      </Card>

      {data.team_forecasts.length > 0 && (
        <section>
          <h2 className="mb-4 text-lg font-bold">Team-Level Forecasts</h2>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {data.team_forecasts.map((tf) => (
              <Card key={tf.team_name} className="p-5">
                <h3 className="font-semibold">{tf.team_name}</h3>
                <div className="mt-4 space-y-2">
                  {tf.forecasts.map((f) => (
                    <div key={f.month} className="flex items-center justify-between text-sm">
                      <span className="text-slate-500">{f.month}</span>
                      <div className="text-right">
                        <span className="font-semibold tabular-nums">{formatCurrency(f.amount)}</span>
                        <span className="ml-2 text-xs text-slate-400">({formatCurrency(f.lower)} – {formatCurrency(f.upper)})</span>
                      </div>
                    </div>
                  ))}
                </div>
              </Card>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

import { useId } from "react";
import { Area, AreaChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { TrendPoint } from "../../types/finops";
import { formatCurrency } from "../../lib/formatters";
import { Card } from "../ui/card";

/** Reusable time-series chart for daily, weekly, and monthly FinOps trends. */
export function CostTrendChart({ title, data, secondaryLabel = "Previous period" }: { title: string; data: TrendPoint[]; secondaryLabel?: string }) {
  const gradientId = useId();
  return (
    <Card className="p-5 sm:p-6">
      <div className="mb-5 flex items-start justify-between gap-4"><div><h2 className="font-semibold">{title}</h2><p className="mt-1 text-xs text-slate-500 dark:text-slate-400">Actual cost compared with the previous period</p></div><div className="rounded-md bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-600 dark:bg-slate-800 dark:text-slate-300">Monthly</div></div>
      <div className="h-72" role="img" aria-label={`${title}. Current spend is shown against the prior period.`}>
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 8, right: 6, left: -8, bottom: 0 }}>
            <defs><linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#3b82f6" stopOpacity={0.28} /><stop offset="95%" stopColor="#3b82f6" stopOpacity={0} /></linearGradient></defs>
            <CartesianGrid vertical={false} stroke="#cbd5e1" strokeOpacity={0.45} />
            <XAxis dataKey="label" axisLine={false} tickLine={false} tick={{ fill: "#64748b", fontSize: 12 }} />
            <YAxis axisLine={false} tickLine={false} tick={{ fill: "#64748b", fontSize: 12 }} tickFormatter={(value) => formatCurrency(value)} />
            <Tooltip contentStyle={{ borderRadius: 10, borderColor: "#cbd5e1" }} />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            <Area type="monotone" dataKey="previous" name={secondaryLabel} stroke="#94a3b8" strokeDasharray="5 5" fill="none" strokeWidth={2} />
            <Area type="monotone" dataKey="cost" name="Actual cost" stroke="#3b82f6" fill={`url(#${gradientId})`} strokeWidth={2.5} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}

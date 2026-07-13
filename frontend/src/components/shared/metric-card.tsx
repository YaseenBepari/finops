import { ArrowDownRight, ArrowUpRight } from "lucide-react";
import { Card } from "../ui/card";
import { cn } from "../../lib/utils";

interface MetricCardProps {
  label: string;
  value: string;
  detail: string;
  trend?: number;
  accent?: "default" | "warning";
}

/** Reusable financial KPI card with an accessible textual comparison. */
export function MetricCard({ label, value, detail, trend, accent = "default" }: MetricCardProps) {
  const isPositive = (trend ?? 0) <= 0;
  return (
    <Card className="p-5">
      <p className="text-sm font-medium text-slate-500 dark:text-slate-400">{label}</p>
      <p className="mt-3 text-2xl font-bold tracking-tight text-slate-950 dark:text-white">{value}</p>
      <div className="mt-3 flex items-center gap-1.5 text-xs font-medium">
        {trend !== undefined && (isPositive ? <ArrowDownRight className="size-4 text-emerald-600" /> : <ArrowUpRight className={cn("size-4", accent === "warning" ? "text-rose-600" : "text-amber-600")} />)}
        <span className={cn(trend === undefined ? "text-slate-500" : isPositive ? "text-emerald-700 dark:text-emerald-300" : accent === "warning" ? "text-rose-700 dark:text-rose-300" : "text-amber-700 dark:text-amber-300")}>{detail}</span>
      </div>
    </Card>
  );
}

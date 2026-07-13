import { Card } from "../ui/card";
import { formatCurrency, formatPercent } from "../../lib/formatters";
import type { BreakdownItem } from "../../types/finops";

/** Compact ranked comparison panel for providers, teams, services, or resources. */
export function BreakdownList({ title, subtitle, items }: { title: string; subtitle: string; items: BreakdownItem[] }) {
  const maximum = Math.max(...items.map((item) => item.value));
  return <Card className="p-5 sm:p-6"><div><h2 className="font-semibold">{title}</h2><p className="mt-1 text-xs text-slate-500 dark:text-slate-400">{subtitle}</p></div><div className="mt-5 space-y-4">{items.map((item) => <button key={item.name} className="group w-full text-left" type="button"><div className="flex items-center justify-between gap-4 text-sm"><span className="font-medium group-hover:text-blue-600 dark:group-hover:text-blue-400">{item.name}</span><span className="font-semibold tabular-nums">{formatCurrency(item.value)}</span></div><div className="mt-2 flex items-center gap-2"><div className="h-1.5 flex-1 overflow-hidden rounded-full bg-slate-100 dark:bg-slate-800"><div className="h-full rounded-full" style={{ width: `${(item.value / maximum) * 100}%`, backgroundColor: item.color }} /></div><span className={item.change > 0 ? "text-xs text-amber-700 dark:text-amber-300" : "text-xs text-emerald-700 dark:text-emerald-300"}>{formatPercent(item.change)}</span></div></button>)}</div></Card>;
}

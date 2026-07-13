import type { BreakdownItem } from "../../types/finops";
import { formatCurrency, formatPercent } from "../../lib/formatters";
import { Card } from "../ui/card";

export function RankedTable({ title, items }: { title: string; items: BreakdownItem[] }) {
  return <Card className="overflow-hidden"><div className="border-b border-slate-200 px-5 py-4 dark:border-slate-800"><h2 className="font-semibold">{title}</h2></div><div className="overflow-x-auto"><table className="w-full min-w-[480px] text-sm"><thead className="bg-slate-50 text-left text-xs text-slate-500 dark:bg-slate-950/50"><tr><th className="px-5 py-3 font-semibold">Name</th><th className="px-5 py-3 text-right font-semibold">Current cost</th><th className="px-5 py-3 text-right font-semibold">Change</th></tr></thead><tbody>{items.map((item) => <tr key={item.name} className="border-t border-slate-100 transition-colors hover:bg-slate-50 dark:border-slate-800 dark:hover:bg-slate-800/50"><td className="px-5 py-3.5 font-medium">{item.name}</td><td className="px-5 py-3.5 text-right font-semibold tabular-nums">{formatCurrency(item.value)}</td><td className={item.change > 0 ? "px-5 py-3.5 text-right text-amber-700 dark:text-amber-300" : "px-5 py-3.5 text-right text-emerald-700 dark:text-emerald-300"}>{formatPercent(item.change)}</td></tr>)}</tbody></table></div></Card>;
}

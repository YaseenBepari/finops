import { Filter, SlidersHorizontal } from "lucide-react";

/** Static Phase 2 filter affordance; URL/state behavior can replace this mock control later. */
export function FilterBar({ scope }: { scope?: string }) {
  return <div className="mt-6 flex flex-wrap items-center gap-2 border-y border-slate-200 py-3 dark:border-slate-800"><span className="mr-1 text-xs font-semibold text-slate-500">{scope ?? "All spend"}</span>{["All providers", "Production", "Actual cost"].map((filter) => <button key={filter} className="rounded-md border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:border-blue-300 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300">{filter}</button>)}<button className="ml-auto inline-flex items-center gap-1.5 rounded-md px-2 py-1.5 text-xs font-semibold text-blue-700 hover:bg-blue-50 dark:text-blue-300 dark:hover:bg-blue-950/60"><SlidersHorizontal className="size-3.5" />More filters</button><Filter className="size-4 text-slate-400" /></div>;
}

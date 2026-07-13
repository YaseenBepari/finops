import { type HTMLAttributes } from "react";
import { cn } from "../../lib/utils";

/** shadcn-style surface primitive used for dashboard panels. */
export function Card({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return <section className={cn("rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-700 dark:bg-slate-900", className)} {...props} />;
}

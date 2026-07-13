import { AlertTriangle, BarChart3, Boxes, Bot, ChevronLeft, CircleGauge, Database, Headphones, Lightbulb, Menu, Settings, ShieldCheck, TrendingUp, Upload, Users } from "lucide-react";
import { NavLink } from "react-router-dom";
import { cn } from "../../lib/utils";
import { Badge } from "../ui/badge";

const navigation = [
  { label: "Overview", to: "/overview", icon: CircleGauge },
  { label: "Teams", to: "/teams", icon: Users },
  { label: "Applications", to: "/applications/snowflake", icon: Boxes },
  { label: "Resources", to: "/resources/prod-etl-warehouse", icon: Database },
  { label: "Optimization", to: "/optimization", icon: Lightbulb },
  { label: "Forecasts", to: "/forecasts", icon: TrendingUp },
  { label: "Anomalies", to: "/anomalies", icon: AlertTriangle },
  { label: "AI Insights", to: "/recommendations", icon: Bot },
  { label: "Upload Data", to: "/upload", icon: Upload },
  { label: "API Key Health", to: "/api-key-health", icon: ShieldCheck, badge: "NEW" },
  { label: "Support", to: "/support", icon: Headphones, badge: "AI Voice" },
];

/** Responsive primary navigation with an accessible mobile reveal control. */
export function Sidebar({ open, onClose }: { open: boolean; onClose: () => void }) {
  return <><button type="button" aria-label="Close navigation" className={cn("fixed inset-0 z-30 bg-slate-950/45 lg:hidden", open ? "block" : "hidden")} onClick={onClose} /><aside className={cn("fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-slate-200 bg-white p-4 transition-transform duration-200 dark:border-slate-800 dark:bg-slate-950 lg:translate-x-0", open ? "translate-x-0" : "-translate-x-full")}>
    <div className="flex h-10 items-center justify-between px-2"><div className="flex items-center gap-2"><span className="grid size-8 place-items-center rounded-lg bg-blue-600 text-sm font-black text-white">F</span><span className="font-bold tracking-tight">FinOps Intelligence</span></div><button onClick={onClose} className="rounded-md p-2 text-slate-500 hover:bg-slate-100 lg:hidden dark:hover:bg-slate-800" aria-label="Close navigation"><ChevronLeft className="size-4" /></button></div>
    <nav className="mt-10 space-y-1" aria-label="Primary navigation">{navigation.map(({ label, to, icon: Icon, badge }) => <NavLink key={to} to={to} onClick={onClose} className={({ isActive }) => cn("flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors", isActive ? "bg-blue-50 text-blue-700 dark:bg-blue-950/70 dark:text-blue-300" : "text-slate-600 hover:bg-slate-100 hover:text-slate-950 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-white")}><Icon className="size-4" /><span className="flex-1">{label}</span>{badge && <Badge className={badge === "NEW" ? "bg-purple-100 text-purple-700 dark:bg-purple-900/40 dark:text-purple-300 text-[10px] px-1.5 py-0" : "bg-purple-100 text-purple-700 dark:bg-purple-900/40 dark:text-purple-300 text-[10px] px-1.5 py-0"}>{badge}</Badge>}</NavLink>)}</nav>
    <div className="mt-auto space-y-1"><NavLink to="/data-management" className="flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium text-slate-600 hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-slate-800"><BarChart3 className="size-4" />Data Management</NavLink><NavLink to="/settings" className="flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium text-slate-600 hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-slate-800"><Settings className="size-4" />Settings</NavLink></div>
  </aside></>;
}

export function MobileNavigationButton({ onClick }: { onClick: () => void }) { return <button type="button" className="rounded-md p-2 text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800 lg:hidden" onClick={onClick} aria-label="Open navigation"><Menu className="size-5" /></button>; }

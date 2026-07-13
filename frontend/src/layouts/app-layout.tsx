import { useState } from "react";
import { Outlet } from "react-router-dom";
import { Navbar } from "../components/navigation/navbar";
import { Sidebar } from "../components/navigation/sidebar";

/**
 * Provides the responsive workspace canvas shared by all dashboard pages.
 * Navigation regions are deliberately reserved for the next increments.
 */
export function AppLayout() {
  const [isNavigationOpen, setNavigationOpen] = useState(false);
  return (
    <div className="min-h-screen bg-slate-50 text-slate-950 transition-colors duration-200 dark:bg-[#0b1020] dark:text-slate-50">
      <a
        href="#main-content"
        className="sr-only absolute left-4 top-4 z-50 rounded-md bg-blue-600 px-4 py-2 text-sm font-semibold text-white focus:not-sr-only"
      >
        Skip to content
      </a>
      <Sidebar open={isNavigationOpen} onClose={() => setNavigationOpen(false)} />
      <div className="lg:pl-64"><Navbar onMenuClick={() => setNavigationOpen(true)} /><main id="main-content" className="mx-auto w-full max-w-[1600px] px-4 py-6 sm:px-6 lg:px-8 lg:py-8"><Outlet /></main></div>
    </div>
  );
}

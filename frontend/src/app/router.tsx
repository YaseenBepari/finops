import { lazy, Suspense, type ReactNode } from "react";
import { Navigate, createBrowserRouter } from "react-router-dom";

import { AppLayout } from "../layouts/app-layout";
import { WorkspacePlaceholderPage } from "../pages/workspace-placeholder-page";

const ExecutiveOverviewPage = lazy(() => import("../pages/executive-overview-page").then((module) => ({ default: module.ExecutiveOverviewPage })));
const TeamExplorerPage = lazy(() => import("../pages/team-explorer-page").then((module) => ({ default: module.TeamExplorerPage })));
const ApplicationDashboardPage = lazy(() => import("../pages/application-dashboard-page").then((module) => ({ default: module.ApplicationDashboardPage })));
const ResourceExplorerPage = lazy(() => import("../pages/resource-explorer-page").then((module) => ({ default: module.ResourceExplorerPage })));
const OptimizationCenterPage = lazy(() => import("../pages/optimization-center-page").then((module) => ({ default: module.OptimizationCenterPage })));
const ForecastPage = lazy(() => import("../pages/forecast-page").then((module) => ({ default: module.ForecastPage })));
const AnomalyPage = lazy(() => import("../pages/anomaly-page").then((module) => ({ default: module.AnomalyPage })));
const RecommendationsPage = lazy(() => import("../pages/recommendations-page").then((module) => ({ default: module.RecommendationsPage })));
const ApiKeyHealthPage = lazy(() => import("../pages/api-key-health-page").then((module) => ({ default: module.ApiKeyHealthPage })));
const UploadDataPage = lazy(() => import("../pages/upload-data-page").then((module) => ({ default: module.UploadDataPage })));
const SupportPage = lazy(() => import("../pages/support-page").then((module) => ({ default: module.SupportPage })));

function LazyPage({ page }: { page: ReactNode }) {
  return <Suspense fallback={<div className="grid min-h-[50vh] place-items-center text-sm text-slate-500">Loading workspace…</div>}>{page}</Suspense>;
}

/** Defines route structure independently from feature implementation. */
export const router = createBrowserRouter([
  {
    element: <AppLayout />,
    children: [
      { path: "/", element: <Navigate to="/overview" replace /> },
      { path: "/overview", element: <LazyPage page={<ExecutiveOverviewPage />} /> },
      { path: "/teams/:teamId", element: <LazyPage page={<TeamExplorerPage />} /> },
      { path: "/teams", element: <LazyPage page={<TeamExplorerPage />} /> },
      { path: "/applications/:applicationId", element: <LazyPage page={<ApplicationDashboardPage />} /> },
      { path: "/resources/:resourceId", element: <LazyPage page={<ResourceExplorerPage />} /> },
      { path: "/optimization", element: <LazyPage page={<OptimizationCenterPage />} /> },
      { path: "/forecasts", element: <LazyPage page={<ForecastPage />} /> },
      { path: "/anomalies", element: <LazyPage page={<AnomalyPage />} /> },
      { path: "/recommendations", element: <LazyPage page={<RecommendationsPage />} /> },
      { path: "/api-key-health", element: <LazyPage page={<ApiKeyHealthPage />} /> },
      { path: "/upload", element: <LazyPage page={<UploadDataPage />} /> },
      { path: "/support", element: <LazyPage page={<SupportPage />} /> },
      { path: "*", element: <WorkspacePlaceholderPage /> },
    ],
  },
]);

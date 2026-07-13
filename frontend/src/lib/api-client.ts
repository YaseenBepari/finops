/**
 * Typed API client for the FinOps backend.
 * Handles fetch, error parsing, and base URL configuration.
 */

const API_BASE = "/api/v1";

interface ApiResponse<T> {
  data: T;
  meta?: { request_id: string; timestamp: string };
  pagination?: { total_count: number; page: number; page_size: number };
}

class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, params?: Record<string, string>): Promise<T> {
  const url = new URL(`${API_BASE}${path}`, window.location.origin);
  if (params) {
    Object.entries(params).forEach(([k, v]) => {
      if (v) url.searchParams.set(k, v);
    });
  }

  const res = await fetch(url.toString());

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new ApiError(
      res.status,
      body?.error?.code ?? "UNKNOWN",
      body?.error?.message ?? res.statusText,
    );
  }

  const json: ApiResponse<T> = await res.json();
  return json.data;
}

// ─── API Functions ──────────────────────────────────────────────────────────

export interface TrendPoint {
  label: string;
  cost: number;
  previous?: number;
  usage?: number;
}

export interface BreakdownItem {
  name: string;
  value: number;
  change: number;
  color: string;
  pct?: number;
}

export interface OverviewData {
  current_month_cost: number;
  previous_month_cost: number;
  variance_pct: number;
  forecast_cost: number;
  budget_total: number;
  budget_used_pct: number;
  budget_remaining: number;
  potential_savings: number;
  opportunity_count: number;
  monthly_trend: TrendPoint[];
  provider_breakdown: BreakdownItem[];
  team_breakdown: BreakdownItem[];
  daily_burn_rate: number;
  data_quality_score: number;
}

export interface TeamSummary {
  team_id: string;
  team_name: string;
  business_unit: string;
  monthly_cost_usd: number;
  cost_trend_pct: number;
  resource_count: number;
  application_count: number;
}

export interface TeamDashboard {
  team: { id: string; name: string; owner_email: string; cost_center: string; business_unit: string };
  monthly_cost: number;
  previous_month_cost: number;
  variance_pct: number;
  budget_amount: number;
  budget_used_pct: number;
  forecast_cost: number;
  cost_trend: { month: string; cost: number }[];
  applications: { id: string; name: string; cost_usd: number }[];
  provider_breakdown: { provider: string; cost: number; color: string; name: string; value: number }[];
  service_breakdown: { service: string; cost: number }[];
  top_resources: { resource_id: string; name: string; cost_usd: number }[];
}

export interface OpportunitySummary {
  total_potential_savings: number;
  high_priority_count: number;
  high_priority_savings: number;
  open_count: number;
  new_this_month: number;
  savings_actioned: number;
}

export interface OpportunityItem {
  id: string;
  category: string;
  resource: string;
  team: string;
  provider: string;
  savings: number;
  current_cost: number;
  priority: number;
  confidence: string;
  status: string;
  recommendation: string;
}

export interface ForecastPoint {
  month: string;
  forecast_amount: number;
  lower_bound: number;
  upper_bound: number;
  actual_amount?: number;
  is_forecast: boolean;
}

export interface ForecastSummary {
  next_month_forecast: number;
  three_month_forecast: number;
  forecast_method: string;
  confidence_level: string;
  history_months_used: number;
  trend: ForecastPoint[];
  team_forecasts: { team_name: string; forecasts: { month: string; amount: number; lower: number; upper: number }[] }[];
}

export interface AnomalyItem {
  id: string;
  date: string;
  team: string;
  provider: string;
  anomaly_type: string;
  baseline_cost: number;
  actual_cost: number;
  variance_pct: number;
  severity: string;
  description: string;
  acknowledged: boolean;
  root_cause?: string;
}

export interface AnomalySummary {
  total_anomalies: number;
  high_severity: number;
  unacknowledged: number;
  total_impact_usd: number;
  anomalies: AnomalyItem[];
}

export interface RecommendationItem {
  id: string;
  category: string;
  title: string;
  description: string;
  impact: string;
  estimated_savings: number;
  team: string;
  provider: string;
  action_type: string;
  confidence_score: number;
  status: string;
}

export interface RecommendationSummary {
  total_recommendations: number;
  total_estimated_savings: number;
  high_impact_count: number;
  recommendations: RecommendationItem[];
}

// ─── Endpoint Functions ─────────────────────────────────────────────────────

export interface DateFilters {
  dateFrom?: string;
  dateTo?: string;
}

const buildParams = (filters?: DateFilters): Record<string, string> => {
  const params: Record<string, string> = {};
  if (filters?.dateFrom) params.date_from = filters.dateFrom;
  if (filters?.dateTo) params.date_to = filters.dateTo;
  return params;
};

export const api = {
  getOverview: (filters?: DateFilters) => request<OverviewData>("/overview", buildParams(filters)),
  getTeams: (filters?: DateFilters) => request<TeamSummary[]>("/teams/", buildParams(filters)),
  getTeamDashboard: (teamId: string, filters?: DateFilters) => request<TeamDashboard>(`/teams/${teamId}/dashboard`, buildParams(filters)),
  getOptimizationSummary: (filters?: DateFilters) => request<OpportunitySummary>("/optimization/summary", buildParams(filters)),
  getOpportunities: (filters?: DateFilters) => request<OpportunityItem[]>("/optimization/opportunities", buildParams(filters)),
  getForecasts: (filters?: DateFilters) => request<ForecastSummary>("/forecasts/cost", buildParams(filters)),
  getAnomalies: (filters?: DateFilters) => request<AnomalySummary>("/anomalies", buildParams(filters)),
  getRecommendations: (filters?: DateFilters) => request<RecommendationSummary>("/recommendations", buildParams(filters)),
};

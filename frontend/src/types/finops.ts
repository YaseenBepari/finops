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
}

export interface Opportunity {
  id: string;
  category: "Idle Resource" | "Rightsizing" | "Unused Storage" | "Unused License";
  resource: string;
  team: string;
  provider: string;
  savings: number;
  priority: number;
  confidence: "High" | "Medium" | "Low";
  status: "New" | "Investigating" | "Accepted";
}

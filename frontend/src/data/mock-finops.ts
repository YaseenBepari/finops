import type { BreakdownItem, Opportunity, TrendPoint } from "../types/finops";

export const monthlyTrend: TrendPoint[] = [
  { label: "Jan", cost: 182000, previous: 166000, usage: 61 },
  { label: "Feb", cost: 194000, previous: 171000, usage: 64 },
  { label: "Mar", cost: 207000, previous: 186000, usage: 67 },
  { label: "Apr", cost: 214000, previous: 196000, usage: 65 },
  { label: "May", cost: 219000, previous: 205000, usage: 69 },
  { label: "Jun", cost: 245900, previous: 218900, usage: 73 },
];

export const weeklyTrend: TrendPoint[] = [
  { label: "Week 1", cost: 51200, previous: 47600, usage: 62 },
  { label: "Week 2", cost: 56800, previous: 50300, usage: 68 },
  { label: "Week 3", cost: 60100, previous: 55200, usage: 71 },
  { label: "Week 4", cost: 77800, previous: 65800, usage: 75 },
];

export const providerBreakdown: BreakdownItem[] = [
  { name: "AWS", value: 162300, change: 9.8, color: "#f59e0b" },
  { name: "Azure", value: 61100, change: 18.4, color: "#3b82f6" },
  { name: "GCP", value: 22500, change: -4.2, color: "#34a853" },
];

export const teamBreakdown: BreakdownItem[] = [
  { name: "Data Team", value: 74200, change: 15.2, color: "#7c3aed" },
  { name: "Commercial", value: 52800, change: 9.1, color: "#14b8a6" },
  { name: "Security", value: 41600, change: 21.7, color: "#ec4899" },
  { name: "IT", value: 28400, change: -3.6, color: "#3b82f6" },
  { name: "Marketing", value: 19900, change: 8.4, color: "#f59e0b" },
];

export const applicationBreakdown: BreakdownItem[] = [
  { name: "Snowflake", value: 31400, change: 20.2, color: "#29b5e8" },
  { name: "PostgreSQL", value: 18800, change: 8.4, color: "#3b82f6" },
  { name: "Starburst", value: 12100, change: -4.1, color: "#7c3aed" },
  { name: "ServiceNow", value: 7900, change: 3.2, color: "#14b8a6" },
];

export const resourceBreakdown: BreakdownItem[] = [
  { name: "prod-etl-warehouse", value: 8200, change: 31.1, color: "#3b82f6" },
  { name: "postgres-orders-primary", value: 5900, change: 12.0, color: "#7c3aed" },
  { name: "starburst-prod-cluster", value: 3800, change: 18.0, color: "#14b8a6" },
  { name: "data-lake-archive", value: 4100, change: -2.5, color: "#f59e0b" },
];

export const opportunities: Opportunity[] = [
  { id: "opp-01", category: "Rightsizing", resource: "prod-data-warehouse-large", team: "Data Team", provider: "AWS", savings: 4200, priority: 94, confidence: "High", status: "New" },
  { id: "opp-02", category: "Idle Resource", resource: "dev-api-vm-02", team: "IT", provider: "Azure", savings: 2700, priority: 91, confidence: "High", status: "Investigating" },
  { id: "opp-03", category: "Unused Storage", resource: "archive-backup-2023", team: "Security", provider: "AWS", savings: 1900, priority: 84, confidence: "Medium", status: "New" },
  { id: "opp-04", category: "Unused License", resource: "inactive-user-seat", team: "Marketing", provider: "ServiceNow", savings: 1100, priority: 72, confidence: "Medium", status: "Accepted" },
];

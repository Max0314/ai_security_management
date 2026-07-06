export type RiskLevel = "critical" | "high" | "medium" | "low";

export interface PluginCoverage {
  total: number;
  installed: number;
  active: number;
  outdated: number;
}

export interface RiskSummary {
  critical: number;
  high: number;
  medium: number;
  low: number;
}

export interface TrendPoint {
  date: string;
  risks: number;
  conversations: number;
  blocked: number;
}

export interface DashboardSummary {
  pluginCoverage: PluginCoverage;
  riskSummary: RiskSummary;
  riskTrend: TrendPoint[];
}

export interface PluginInstall {
  id: string;
  employeeName: string;
  department: string;
  toolType: string;
  version: string;
  status: string;
  lastHeartbeatAt: string;
}

export interface RiskEvent {
  id: string;
  employeeName: string;
  department: string;
  toolType: string;
  riskLevel: RiskLevel;
  category: string;
  action: string;
  createdAt: string;
}

export interface RuleRecord {
  id: string;
  code: string;
  name: string;
  category: string;
  severity: RiskLevel;
  enabled: boolean;
}

export interface ConversationRecord {
  id: string;
  employeeName: string;
  toolType: string;
  riskLevel: RiskLevel;
  messageCount: number;
  updatedAt: string;
}

export interface ScanResult {
  requestId: string;
  riskLevel: RiskLevel;
  action: string;
  categories: string[];
  matches: Array<{
    ruleCode: string;
    label: string;
    category: string;
    severity: RiskLevel;
    excerpt: string;
  }>;
  maskedContent: string;
}

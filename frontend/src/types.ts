export type RiskLevel = "critical" | "high" | "medium" | "low";
export type DataLevel = "L1" | "L2" | "L3" | "L4";
export type DestinationType = "T1" | "T2" | "T3";
export type Direction = "input" | "output";
export type DecisionAction =
  | "allow"
  | "warn"
  | "redact"
  | "redact_and_alert"
  | "block"
  | "block_and_alert";
export type DetectorType = "regex" | "keywords" | "validator" | "entropy" | "metadata";
export type DecisionMode = "enforce" | "observe";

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
  description: string;
  category: string;
  detectorType: DetectorType;
  pattern: string;
  replacement: string;
  dataLevel: DataLevel;
  severity: RiskLevel;
  defaultAction: DecisionAction;
  decisionMode: DecisionMode;
  confidence: number;
  enabled: boolean;
  priority: number;
  hitCount: number;
  isSystem: boolean;
  version: number;
  createdAt: string;
  updatedAt: string;
}

export type RulePayload = Omit<
  RuleRecord,
  "id" | "hitCount" | "isSystem" | "version" | "createdAt" | "updatedAt"
> & { expectedVersion?: number };

export interface ConversationRecord {
  id: string;
  employeeName: string;
  toolType: string;
  riskLevel: RiskLevel;
  messageCount: number;
  updatedAt: string;
}

export interface RuleMatch {
  ruleCode: string;
  label: string;
  category: string;
  detectorType: DetectorType;
  dataLevel: DataLevel;
  severity: RiskLevel;
  decisionMode: DecisionMode;
  affectsDecision: boolean;
  confidence: number;
  excerpt: string;
  start: number;
  end: number;
  rationale: string;
}

export interface ProcessingSummary {
  originalLength: number;
  processedLength: number;
  replacements: number;
  residualFindings: number;
  residualDataLevel: DataLevel;
  transformations: string[];
}

export interface FileScanMetadata {
  fileName: string;
  mediaType: string;
  sizeBytes: number;
  extractedChars: number;
  parser: string;
}

export interface ScanResult {
  requestId: string;
  riskLevel: RiskLevel;
  dataLevel: DataLevel;
  dataLevelName: string;
  action: DecisionAction;
  actionLabel: string;
  categories: string[];
  matches: RuleMatch[];
  processedContent: string;
  maskedContent: string;
  scanComplete: boolean;
  scanStatus: string;
  policyBasis: string[];
  suggestions: string[];
  processingSummary: ProcessingSummary;
  structuredOutput: Record<string, unknown>;
  file: FileScanMetadata | null;
}

export interface ScanContext {
  toolType: string;
  userId: string;
  department: string;
  direction: Direction;
  destinationType: DestinationType;
  operationType: string;
  declaredLevel?: DataLevel;
  approvedException: boolean;
}

export interface PolicyMatrixRow {
  dataLevel: DataLevel;
  name: string;
  description: string;
  t1Action: DecisionAction;
  t2Action: DecisionAction;
  t3Action: DecisionAction;
  examples: string[];
}

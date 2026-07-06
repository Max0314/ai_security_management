import type { ConversationRecord, DashboardSummary, PluginInstall, RiskEvent, RuleRecord } from "../types";

export const dashboardSeed: DashboardSummary = {
  pluginCoverage: { total: 128, installed: 93, active: 76, outdated: 11 },
  riskSummary: { critical: 8, high: 21, medium: 64, low: 188 },
  riskTrend: [
    { date: "07-01", risks: 18, conversations: 320, blocked: 3 },
    { date: "07-02", risks: 24, conversations: 356, blocked: 5 },
    { date: "07-03", risks: 17, conversations: 338, blocked: 2 },
    { date: "07-04", risks: 31, conversations: 401, blocked: 7 },
    { date: "07-05", risks: 29, conversations: 386, blocked: 6 },
    { date: "07-06", risks: 22, conversations: 364, blocked: 4 }
  ]
};

export const pluginSeed: PluginInstall[] = [
  { id: "pi-001", employeeName: "岳姗", department: "研发管理部", toolType: "Codex", version: "0.1.0", status: "active", lastHeartbeatAt: "2026-07-06 19:12" },
  { id: "pi-002", employeeName: "陈鹏列", department: "平台研发部", toolType: "neocoder", version: "0.1.0", status: "active", lastHeartbeatAt: "2026-07-06 19:10" },
  { id: "pi-003", employeeName: "韩文瀚", department: "技术委员会", toolType: "Codex", version: "0.0.8", status: "outdated", lastHeartbeatAt: "2026-07-05 16:40" }
];

export const riskSeed: RiskEvent[] = [
  { id: "re-001", employeeName: "岳姗", department: "研发管理部", toolType: "Codex", riskLevel: "critical", category: "secret", action: "block", createdAt: "2026-07-06 18:43" },
  { id: "re-002", employeeName: "陈鹏列", department: "平台研发部", toolType: "neocoder", riskLevel: "high", category: "customer_data", action: "mask", createdAt: "2026-07-06 17:22" },
  { id: "re-003", employeeName: "韩文瀚", department: "技术委员会", toolType: "Codex", riskLevel: "medium", category: "internal_system", action: "warn", createdAt: "2026-07-06 15:08" }
];

export const ruleSeed: RuleRecord[] = [
  { id: "rule-001", code: "SECRET_TOKEN", name: "访问令牌与 API Key", category: "secret", severity: "critical", enabled: true },
  { id: "rule-002", code: "CUSTOMER_DATA", name: "客户资料", category: "customer_data", severity: "high", enabled: true },
  { id: "rule-003", code: "INTERNAL_ADDRESS", name: "内网地址", category: "internal_system", severity: "medium", enabled: true }
];

export const conversationSeed: ConversationRecord[] = [
  { id: "conv-001", employeeName: "岳姗", toolType: "Codex", riskLevel: "critical", messageCount: 8, updatedAt: "2026-07-06 18:45" },
  { id: "conv-002", employeeName: "陈鹏列", toolType: "neocoder", riskLevel: "high", messageCount: 5, updatedAt: "2026-07-06 17:25" },
  { id: "conv-003", employeeName: "韩文瀚", toolType: "Codex", riskLevel: "medium", messageCount: 12, updatedAt: "2026-07-06 15:12" }
];

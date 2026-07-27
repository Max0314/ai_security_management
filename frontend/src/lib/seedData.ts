import type { ConversationRecord, DashboardSummary, PluginInstall, RiskEvent } from "../types";

export const dashboardSeed: DashboardSummary = {
  pluginCoverage: { total: 128, installed: 93, active: 76, outdated: 11 },
  riskSummary: { critical: 8, high: 21, medium: 64, low: 188 },
  riskTrend: [
    { date: "07-21", risks: 18, conversations: 320, blocked: 3 },
    { date: "07-22", risks: 24, conversations: 356, blocked: 5 },
    { date: "07-23", risks: 17, conversations: 338, blocked: 2 },
    { date: "07-24", risks: 31, conversations: 401, blocked: 7 },
    { date: "07-25", risks: 29, conversations: 386, blocked: 6 },
    { date: "07-26", risks: 22, conversations: 364, blocked: 4 }
  ]
};

export const pluginSeed: PluginInstall[] = [
  {
    id: "pi-001",
    employeeName: "岳姗",
    department: "研发管理部",
    toolType: "Codex",
    version: "0.1.0",
    status: "active",
    lastHeartbeatAt: "2026-07-27 14:12"
  },
  {
    id: "pi-002",
    employeeName: "陈鹏列",
    department: "平台研发部",
    toolType: "neocoder",
    version: "0.1.0",
    status: "active",
    lastHeartbeatAt: "2026-07-27 14:10"
  },
  {
    id: "pi-003",
    employeeName: "韩文瀚",
    department: "技术委员会",
    toolType: "Codex",
    version: "0.0.8",
    status: "outdated",
    lastHeartbeatAt: "2026-07-26 16:40"
  }
];

export const riskSeed: RiskEvent[] = [
  {
    id: "re-001",
    employeeName: "岳姗",
    department: "研发管理部",
    toolType: "Codex",
    riskLevel: "critical",
    category: "凭据与密钥",
    action: "阻断并预警",
    createdAt: "2026-07-27 13:43"
  },
  {
    id: "re-002",
    employeeName: "陈鹏列",
    department: "平台研发部",
    toolType: "neocoder",
    riskLevel: "high",
    category: "客户数据",
    action: "脱敏",
    createdAt: "2026-07-27 12:22"
  }
];

export const conversationSeed: ConversationRecord[] = [
  {
    id: "conv-001",
    employeeName: "岳姗",
    toolType: "Codex",
    riskLevel: "critical",
    messageCount: 8,
    updatedAt: "2026-07-27 13:45"
  },
  {
    id: "conv-002",
    employeeName: "陈鹏列",
    toolType: "neocoder",
    riskLevel: "high",
    messageCount: 5,
    updatedAt: "2026-07-27 12:25"
  }
];

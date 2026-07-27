import type {
  ConversationRecord,
  DashboardSummary,
  PluginInstall,
  PolicyMatrixRow,
  RiskEvent,
  RulePayload,
  RuleRecord,
  ScanContext,
  ScanResult
} from "../types";
import { conversationSeed, dashboardSeed, pluginSeed, riskSeed } from "./seedData";

const API_BASE = (import.meta.env.VITE_API_BASE || "api").replace(/\/$/, "");

async function readError(response: Response): Promise<string> {
  try {
    const payload = (await response.json()) as { detail?: string | Array<{ msg: string }> };
    if (typeof payload.detail === "string") return payload.detail;
    if (Array.isArray(payload.detail)) return payload.detail.map((item) => item.msg).join("；");
  } catch {
    // Fall through to the HTTP status message.
  }
  return `请求失败（HTTP ${response.status}）`;
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init);
  if (!response.ok) throw new Error(await readError(response));
  return (await response.json()) as T;
}

async function getJson<T>(path: string, fallback: T): Promise<T> {
  try {
    return await requestJson<T>(path);
  } catch {
    return fallback;
  }
}

function scanPayload(content: string, context: ScanContext) {
  return {
    ...context,
    conversationId: "rule-workbench",
    requestId: `preview-${Date.now()}-${Math.random().toString(16).slice(2)}`,
    content
  };
}

export const defaultScanContext: ScanContext = {
  toolType: "ChatGPT",
  userId: "本机演示用户",
  department: "AI 应用研发部",
  direction: "input",
  destinationType: "T1",
  operationType: "text",
  approvedException: false
};

export const api = {
  dashboard: () => getJson<DashboardSummary>("/dashboard/summary", dashboardSeed),
  plugins: () => getJson<PluginInstall[]>("/plugins", pluginSeed),
  riskEvents: () => getJson<RiskEvent[]>("/risk-events", riskSeed),
  rules: () => requestJson<RuleRecord[]>("/rules"),
  policyMatrix: () => requestJson<PolicyMatrixRow[]>("/policy-matrix"),
  conversations: () => getJson<ConversationRecord[]>("/audit/conversations", conversationSeed),
  scan: (content: string, context: ScanContext) =>
    requestJson<ScanResult>("/scan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(scanPayload(content, context))
    }),
  scanFile(file: File, context: ScanContext) {
    const body = new FormData();
    body.append("file", file);
    body.append("tool_type", context.toolType);
    body.append("user_id", context.userId);
    body.append("department", context.department);
    body.append("direction", context.direction);
    body.append("destination_type", context.destinationType);
    body.append("operation_type", context.operationType);
    body.append("declared_level", context.declaredLevel ?? "");
    body.append("approved_exception", String(context.approvedException));
    return requestJson<ScanResult>("/scan/file", { method: "POST", body });
  },
  createRule(payload: RulePayload) {
    return requestJson<RuleRecord>("/rules", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
  },
  updateRule(id: string, payload: RulePayload) {
    return requestJson<RuleRecord>(`/rules/${id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
  },
  toggleRule(rule: RuleRecord, enabled: boolean) {
    return requestJson<RuleRecord>(`/rules/${rule.id}/enabled`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ enabled, expectedVersion: rule.version })
    });
  },
  async deleteRule(id: string) {
    const response = await fetch(`${API_BASE}/rules/${id}`, { method: "DELETE" });
    if (!response.ok) throw new Error(await readError(response));
  }
};

import type { ConversationRecord, DashboardSummary, PluginInstall, RiskEvent, RuleRecord, ScanResult } from "../types";
import { conversationSeed, dashboardSeed, pluginSeed, riskSeed, ruleSeed } from "./seedData";

const API_BASE = import.meta.env.VITE_API_BASE || "/api";

async function getJson<T>(path: string, fallback: T): Promise<T> {
  try {
    const response = await fetch(`${API_BASE}${path}`);
    if (!response.ok) return fallback;
    return (await response.json()) as T;
  } catch {
    return fallback;
  }
}

export const api = {
  dashboard: () => getJson<DashboardSummary>("/dashboard/summary", dashboardSeed),
  plugins: () => getJson<PluginInstall[]>("/plugins", pluginSeed),
  riskEvents: () => getJson<RiskEvent[]>("/risk-events", riskSeed),
  rules: () => getJson<RuleRecord[]>("/rules", ruleSeed),
  conversations: () => getJson<ConversationRecord[]>("/audit/conversations", conversationSeed),
  async scan(content: string): Promise<ScanResult> {
    const response = await fetch(`${API_BASE}/scan`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        toolType: "neocoder",
        userId: "preview-user",
        conversationId: "preview-conversation",
        requestId: `preview-${Date.now()}`,
        content
      })
    });
    if (!response.ok) throw new Error("scan failed");
    return (await response.json()) as ScanResult;
  }
};

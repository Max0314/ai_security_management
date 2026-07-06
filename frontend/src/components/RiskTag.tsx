import { Tag } from "antd";
import type { RiskLevel } from "../types";

const riskMap: Record<RiskLevel, { color: string; label: string }> = {
  critical: { color: "red", label: "严重" },
  high: { color: "orange", label: "高危" },
  medium: { color: "gold", label: "中危" },
  low: { color: "blue", label: "低危" }
};

export function RiskTag({ level }: { level: RiskLevel }) {
  const config = riskMap[level];
  return <Tag color={config.color}>{config.label}</Tag>;
}

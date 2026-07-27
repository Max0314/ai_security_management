import { Tag } from "antd";
import type { DataLevel, DecisionAction } from "../../types";
import { actionMeta, dataLevelMeta } from "./ruleConstants";

export function DataLevelTag({ level }: { level: DataLevel }) {
  const meta = dataLevelMeta[level];
  return (
    <Tag color={meta.color} variant="filled">
      {level} {meta.name}
    </Tag>
  );
}

export function ActionTag({ action }: { action: DecisionAction }) {
  const meta = actionMeta[action];
  return (
    <Tag color={meta.color} variant="filled">
      {meta.label}
    </Tag>
  );
}

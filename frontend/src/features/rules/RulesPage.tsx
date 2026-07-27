import { App as AntApp, Tabs } from "antd";
import { useCallback, useEffect, useState } from "react";
import { PageHeader } from "../../components/PageHeader";
import { api } from "../../lib/api";
import type { PolicyMatrixRow, RuleRecord } from "../../types";
import { DetectionWorkbench } from "./DetectionWorkbench";
import { PolicyMatrixPanel } from "./PolicyMatrixPanel";
import { RuleLibrary } from "./RuleLibrary";

export function RulesPage() {
  const { message } = AntApp.useApp();
  const [rules, setRules] = useState<RuleRecord[]>([]);
  const [policyRows, setPolicyRows] = useState<PolicyMatrixRow[]>([]);
  const [loading, setLoading] = useState(true);

  const refreshRules = useCallback(async () => {
    setLoading(true);
    try {
      setRules(await api.rules());
    } catch (error) {
      void message.error(error instanceof Error ? error.message : "规则加载失败");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refreshRules();
    void api
      .policyMatrix()
      .then(setPolicyRows)
      .catch((error) =>
        message.error(error instanceof Error ? error.message : "分级策略加载失败")
      );
  }, [refreshRules]);

  return (
    <>
      <PageHeader
        title="规则与检测"
        description="在信息发给外部模型之前，完成确定性识别、分级、处置和脱敏复检。"
      />
      <Tabs
        className="rules-page-tabs"
        defaultActiveKey="workbench"
        items={[
          {
            key: "workbench",
            label: "检测实验台",
            children: <DetectionWorkbench onScanned={() => void refreshRules()} />
          },
          {
            key: "library",
            label: `规则库 · ${rules.length}`,
            children: <RuleLibrary rules={rules} loading={loading} refresh={refreshRules} />
          },
          {
            key: "policy",
            label: "分级策略",
            children: <PolicyMatrixPanel rows={policyRows} />
          }
        ]}
      />
    </>
  );
}

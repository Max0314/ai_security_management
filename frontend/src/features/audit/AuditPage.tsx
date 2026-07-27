import { App as AntApp, Card, Input, Space, Table, Typography } from "antd";
import { useEffect, useState } from "react";
import { PageHeader } from "../../components/PageHeader";
import { RiskTag } from "../../components/RiskTag";
import { api, defaultScanContext } from "../../lib/api";
import type { ConversationRecord, ScanResult } from "../../types";

const samplePrompt =
  "请分析客户 A 的资料，token=sk-test-1234567890abcdef，内网地址是 10.8.1.2";

export function AuditPage() {
  const { message } = AntApp.useApp();
  const [rows, setRows] = useState<ConversationRecord[]>([]);
  const [scanResult, setScanResult] = useState<ScanResult | null>(null);
  const [content, setContent] = useState(samplePrompt);

  useEffect(() => {
    void api.conversations().then(setRows);
  }, []);

  const runScan = async () => {
    try {
      setScanResult(await api.scan(content, defaultScanContext));
    } catch {
      void message.error("检测接口暂不可用");
    }
  };

  return (
    <>
      <PageHeader
        title="审计记录"
        description="追踪请求、规则命中和处置结果；数据库不保存原始敏感正文。"
      />
      <Card className="surface-card toolbar-card" title="快速复核" variant="borderless">
        <Space orientation="vertical" className="drawer-stack">
          <Input.TextArea
            rows={3}
            value={content}
            onChange={(event) => setContent(event.target.value)}
          />
          <button className="native-primary-button" onClick={runScan}>
            运行检测
          </button>
          {scanResult ? (
            <div className="scan-result">
              <RiskTag level={scanResult.riskLevel} />
              <Typography.Text>处置：{scanResult.actionLabel}</Typography.Text>
              <Typography.Text type="secondary">
                脱敏内容：{scanResult.maskedContent}
              </Typography.Text>
            </div>
          ) : null}
        </Space>
      </Card>
      <Card className="surface-card page-row" variant="borderless">
        <Table
          rowKey="id"
          dataSource={rows}
          columns={[
            { title: "会话 ID", dataIndex: "id" },
            { title: "员工", dataIndex: "employeeName" },
            { title: "工具", dataIndex: "toolType" },
            {
              title: "风险等级",
              dataIndex: "riskLevel",
              render: (level) => <RiskTag level={level} />
            },
            { title: "消息数", dataIndex: "messageCount" },
            { title: "更新时间", dataIndex: "updatedAt" }
          ]}
        />
      </Card>
    </>
  );
}

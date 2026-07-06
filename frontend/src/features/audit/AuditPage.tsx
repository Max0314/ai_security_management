import { Card, Input, Space, Table, Typography, message } from "antd";
import { useEffect, useState } from "react";
import { PageHeader } from "../../components/PageHeader";
import { RiskTag } from "../../components/RiskTag";
import { api } from "../../lib/api";
import type { ConversationRecord, ScanResult } from "../../types";

const samplePrompt = "请分析客户A资料，token=sk-test-1234567890abcdef，内网地址是 10.8.1.2";

export function AuditPage() {
  const [rows, setRows] = useState<ConversationRecord[]>([]);
  const [scanResult, setScanResult] = useState<ScanResult | null>(null);
  const [content, setContent] = useState(samplePrompt);

  useEffect(() => {
    void api.conversations().then(setRows);
  }, []);

  const runScan = async () => {
    try {
      setScanResult(await api.scan(content));
    } catch {
      void message.error("检测接口暂不可用");
    }
  };

  return (
    <>
      <PageHeader title="会话审计" description="按员工、工具、会话和请求追踪完整 AI 交互，原文查看纳入权限和审计。" />
      <Card className="surface-card toolbar-card" title="输入侧检测预览" bordered={false}>
        <Space direction="vertical" className="drawer-stack">
          <Input.TextArea rows={4} value={content} onChange={(event) => setContent(event.target.value)} />
          <button className="native-primary-button" onClick={runScan}>运行检测</button>
          {scanResult ? (
            <div className="scan-result">
              <RiskTag level={scanResult.riskLevel} />
              <Typography.Text>处置动作：{scanResult.action}</Typography.Text>
              <Typography.Text type="secondary">脱敏内容：{scanResult.maskedContent}</Typography.Text>
            </div>
          ) : null}
        </Space>
      </Card>
      <Card className="surface-card page-row" bordered={false}>
        <Table
          rowKey="id"
          dataSource={rows}
          columns={[
            { title: "会话 ID", dataIndex: "id" },
            { title: "员工", dataIndex: "employeeName" },
            { title: "工具", dataIndex: "toolType" },
            { title: "风险等级", dataIndex: "riskLevel", render: (level) => <RiskTag level={level} /> },
            { title: "消息数", dataIndex: "messageCount" },
            { title: "更新时间", dataIndex: "updatedAt" }
          ]}
        />
      </Card>
    </>
  );
}

import { Card, Space, Table, Tag, Typography } from "antd";
import { useEffect, useState } from "react";
import { PageHeader } from "../../components/PageHeader";
import { StatusPill } from "../../components/StatusPill";
import { api } from "../../lib/api";
import type { PluginInstall } from "../../types";

export function PluginManagementPage() {
  const [rows, setRows] = useState<PluginInstall[]>([]);

  useEffect(() => {
    void api.plugins().then(setRows);
  }, []);

  return (
    <>
      <PageHeader title="插件管理" description="识别员工是否完成 Codex/neocoder 插件安装、钉钉绑定、版本升级和心跳上报。" />
      <Card className="surface-card toolbar-card" variant="borderless">
        <Space wrap>
          <Tag color="blue">Codex 兼容接入</Tag>
          <Tag color="green">neocoder 强制检测</Tag>
          <Tag color="warning">版本过旧需提醒</Tag>
          <Typography.Text type="secondary">后台以登录绑定、心跳、版本和最近调用时间判断真实启用状态。</Typography.Text>
        </Space>
      </Card>
      <Card className="surface-card page-row" variant="borderless">
        <Table
          rowKey="id"
          dataSource={rows}
          columns={[
            { title: "员工", dataIndex: "employeeName" },
            { title: "部门", dataIndex: "department" },
            { title: "AI 工具", dataIndex: "toolType", render: (value) => <Tag color={value === "Codex" ? "blue" : "purple"}>{value}</Tag> },
            { title: "版本", dataIndex: "version" },
            { title: "状态", dataIndex: "status", render: (value) => <StatusPill status={value} /> },
            { title: "最近心跳", dataIndex: "lastHeartbeatAt" }
          ]}
        />
      </Card>
    </>
  );
}

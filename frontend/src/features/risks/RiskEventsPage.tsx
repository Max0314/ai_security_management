import { Card, Drawer, Space, Table, Tag, Typography } from "antd";
import { useEffect, useState } from "react";
import { PageHeader } from "../../components/PageHeader";
import { RiskTag } from "../../components/RiskTag";
import { api } from "../../lib/api";
import type { RiskEvent } from "../../types";

export function RiskEventsPage() {
  const [rows, setRows] = useState<RiskEvent[]>([]);
  const [selected, setSelected] = useState<RiskEvent | null>(null);

  useEffect(() => {
    void api.riskEvents().then(setRows);
  }, []);

  return (
    <>
      <PageHeader title="风险事件" description="汇总规则命中、DLP 命中、AI 分类和处置结果，形成可追溯风险闭环。" />
      <Card className="surface-card" variant="borderless">
        <Table
          rowKey="id"
          dataSource={rows}
          onRow={(record) => ({ onClick: () => setSelected(record) })}
          columns={[
            { title: "事件 ID", dataIndex: "id" },
            { title: "员工", dataIndex: "employeeName" },
            { title: "部门", dataIndex: "department" },
            { title: "工具", dataIndex: "toolType" },
            { title: "等级", dataIndex: "riskLevel", render: (level) => <RiskTag level={level} /> },
            { title: "分类", dataIndex: "category" },
            { title: "处置", dataIndex: "action", render: (value) => <Tag>{value}</Tag> },
            { title: "时间", dataIndex: "createdAt" }
          ]}
        />
      </Card>
      <Drawer title="风险事件详情" size="large" open={Boolean(selected)} onClose={() => setSelected(null)}>
        {selected ? (
          <Space orientation="vertical" size={16} className="drawer-stack">
            <Typography.Text type="secondary">{selected.id}</Typography.Text>
            <div><RiskTag level={selected.riskLevel} /></div>
            <Typography.Paragraph>
              {selected.employeeName} 在 {selected.toolType} 中触发 {selected.category} 风险，当前策略处置为 {selected.action}。
            </Typography.Paragraph>
            <Card size="small" title="审计要求">
              <Typography.Text type="secondary">查看完整原文需记录访问审计，并按角色与部门权限控制。</Typography.Text>
            </Card>
          </Space>
        ) : null}
      </Drawer>
    </>
  );
}

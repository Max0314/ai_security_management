import { Card, Switch, Table, Tag } from "antd";
import { useEffect, useState } from "react";
import { PageHeader } from "../../components/PageHeader";
import { RiskTag } from "../../components/RiskTag";
import { api } from "../../lib/api";
import type { RuleRecord } from "../../types";

export function RulesPage() {
  const [rows, setRows] = useState<RuleRecord[]>([]);

  useEffect(() => {
    void api.rules().then(setRows);
  }, []);

  return (
    <>
      <PageHeader title="规则管理" description="管理敏感词、正则、密钥检测、DLP 适配和 AI 分类策略。" />
      <Card className="surface-card" bordered={false}>
        <Table
          rowKey="id"
          dataSource={rows}
          columns={[
            { title: "规则编码", dataIndex: "code" },
            { title: "名称", dataIndex: "name" },
            { title: "分类", dataIndex: "category", render: (value) => <Tag>{value}</Tag> },
            { title: "等级", dataIndex: "severity", render: (level) => <RiskTag level={level} /> },
            { title: "启用", dataIndex: "enabled", render: (enabled) => <Switch checked={enabled} /> }
          ]}
        />
      </Card>
    </>
  );
}

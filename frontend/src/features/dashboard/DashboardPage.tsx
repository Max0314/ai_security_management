import { AlertOutlined, ApiOutlined, CheckCircleOutlined, MessageOutlined } from "@ant-design/icons";
import { Card, Col, Row, Table, Typography } from "antd";
import ReactECharts from "echarts-for-react";
import { useEffect, useMemo, useState } from "react";
import { MetricCard } from "../../components/MetricCard";
import { PageHeader } from "../../components/PageHeader";
import { RiskTag } from "../../components/RiskTag";
import { api } from "../../lib/api";
import type { DashboardSummary, RiskEvent } from "../../types";

export function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [events, setEvents] = useState<RiskEvent[]>([]);

  useEffect(() => {
    void api.dashboard().then(setSummary);
    void api.riskEvents().then(setEvents);
  }, []);

  const chartOption = useMemo(
    () => ({
      grid: { left: 42, right: 20, top: 36, bottom: 28 },
      tooltip: { trigger: "axis" },
      legend: { top: 0, right: 0 },
      xAxis: { type: "category", data: summary?.riskTrend.map((point) => point.date) ?? [] },
      yAxis: { type: "value" },
      series: [
        { name: "风险事件", type: "line", smooth: true, data: summary?.riskTrend.map((point) => point.risks) ?? [], areaStyle: { opacity: 0.08 } },
        { name: "会话数", type: "line", smooth: true, data: summary?.riskTrend.map((point) => point.conversations) ?? [] },
        { name: "阻断", type: "bar", data: summary?.riskTrend.map((point) => point.blocked) ?? [] }
      ],
      color: ["#ef4444", "#2563eb", "#f59e0b"]
    }),
    [summary]
  );

  const installed = summary?.pluginCoverage.installed ?? 0;
  const total = summary?.pluginCoverage.total ?? 0;
  const coverage = total ? Math.round((installed / total) * 100) : 0;

  return (
    <>
      <PageHeader title="总览看板" description="追踪插件覆盖率、AI 会话、风险事件与阻断趋势。" />
      <Row gutter={[16, 16]} className="short-height-compact">
        <Col xs={24} sm={12} xl={6}>
          <MetricCard title="插件覆盖率" value={coverage} suffix="%" icon={<ApiOutlined />} tone="blue" note={`${installed}/${total} 已安装`} />
        </Col>
        <Col xs={24} sm={12} xl={6}>
          <MetricCard title="活跃实例" value={summary?.pluginCoverage.active ?? 0} icon={<CheckCircleOutlined />} tone="green" note="近 24 小时心跳" />
        </Col>
        <Col xs={24} sm={12} xl={6}>
          <MetricCard title="严重风险" value={summary?.riskSummary.critical ?? 0} icon={<AlertOutlined />} tone="red" note="需优先处置" />
        </Col>
        <Col xs={24} sm={12} xl={6}>
          <MetricCard title="今日会话" value={summary?.riskTrend.at(-1)?.conversations ?? 0} icon={<MessageOutlined />} tone="orange" note="Codex / neocoder" />
        </Col>
      </Row>
      <Row gutter={[16, 16]} className="page-row">
        <Col xs={24} xl={16}>
          <Card className="surface-card" title="近 6 日风险与会话趋势" variant="borderless">
            <ReactECharts option={chartOption} style={{ height: 340 }} />
          </Card>
        </Col>
        <Col xs={24} xl={8}>
          <Card className="surface-card" title="处置优先级" variant="borderless">
            <div className="risk-priority">
              <div>
                <Typography.Text type="secondary">严重</Typography.Text>
                <Typography.Title level={3}>{summary?.riskSummary.critical ?? 0}</Typography.Title>
              </div>
              <div>
                <Typography.Text type="secondary">高危</Typography.Text>
                <Typography.Title level={3}>{summary?.riskSummary.high ?? 0}</Typography.Title>
              </div>
              <div>
                <Typography.Text type="secondary">中危</Typography.Text>
                <Typography.Title level={3}>{summary?.riskSummary.medium ?? 0}</Typography.Title>
              </div>
            </div>
            <Typography.Paragraph type="secondary">
              生产版目标下保留完整会话，但原文查看需要 RBAC、部门权限与访问审计。
            </Typography.Paragraph>
          </Card>
        </Col>
      </Row>
      <Card className="surface-card page-row" title="最新风险事件" variant="borderless">
        <Table
          rowKey="id"
          size="middle"
          pagination={false}
          dataSource={events}
          columns={[
            { title: "员工", dataIndex: "employeeName" },
            { title: "部门", dataIndex: "department" },
            { title: "工具", dataIndex: "toolType" },
            { title: "风险等级", dataIndex: "riskLevel", render: (level) => <RiskTag level={level} /> },
            { title: "分类", dataIndex: "category" },
            { title: "处置", dataIndex: "action" },
            { title: "时间", dataIndex: "createdAt" }
          ]}
        />
      </Card>
    </>
  );
}

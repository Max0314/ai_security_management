import { Card, Statistic, Typography } from "antd";
import type { ReactNode } from "react";

interface MetricCardProps {
  title: string;
  value: number | string;
  suffix?: string;
  icon: ReactNode;
  tone: "blue" | "green" | "orange" | "red";
  note: string;
}

const toneClass = {
  blue: "metric-icon metric-icon-blue",
  green: "metric-icon metric-icon-green",
  orange: "metric-icon metric-icon-orange",
  red: "metric-icon metric-icon-red"
};

export function MetricCard({ title, value, suffix, icon, tone, note }: MetricCardProps) {
  return (
    <Card className="surface-card metric-card" variant="borderless">
      <div className="metric-card-head">
        <div className={toneClass[tone]}>{icon}</div>
        <Typography.Text type="secondary">{note}</Typography.Text>
      </div>
      <Statistic title={title} value={value} suffix={suffix} />
    </Card>
  );
}

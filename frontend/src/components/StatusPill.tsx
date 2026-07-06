import { Badge, Tag } from "antd";

export function StatusPill({ status }: { status: string }) {
  if (status === "active") return <Badge status="success" text="活跃" />;
  if (status === "outdated") return <Tag color="warning">版本过旧</Tag>;
  if (status === "offline") return <Badge status="default" text="离线" />;
  return <Tag>{status}</Tag>;
}

import {
  AlertOutlined,
  ApiOutlined,
  AuditOutlined,
  DashboardOutlined,
  KeyOutlined,
  SafetyOutlined,
  SettingOutlined,
  TeamOutlined
} from "@ant-design/icons";
import { Avatar, Badge, Button, Layout, Menu, Space, Typography } from "antd";
import type { MenuProps } from "antd";
import type { ReactNode } from "react";

const { Header, Sider, Content } = Layout;

export type PageKey = "dashboard" | "plugins" | "risks" | "rules" | "audit" | "settings";

interface AppShellProps {
  activePage: PageKey;
  onPageChange: (page: PageKey) => void;
  children: ReactNode;
}

const menuItems: MenuProps["items"] = [
  { key: "dashboard", icon: <DashboardOutlined />, label: "总览看板" },
  { key: "plugins", icon: <ApiOutlined />, label: "插件管理" },
  { key: "risks", icon: <AlertOutlined />, label: "风险事件" },
  { key: "rules", icon: <KeyOutlined />, label: "规则管理" },
  { key: "audit", icon: <AuditOutlined />, label: "会话审计" },
  { key: "settings", icon: <SettingOutlined />, label: "系统设置" }
];

export function AppShell({ activePage, onPageChange, children }: AppShellProps) {
  return (
    <Layout className="app-shell">
      <Header className="app-header">
        <div className="brand-block">
          <div className="brand-mark">
            <SafetyOutlined />
          </div>
          <div>
            <Typography.Text strong>AI 输入侧合规治理平台</Typography.Text>
            <Typography.Text type="secondary">Codex / neocoder 接入试点</Typography.Text>
          </div>
        </div>
        <Space size={16}>
          <Badge status="processing" text="内网试点环境" />
          <Button icon={<TeamOutlined />}>钉钉登录</Button>
          <Avatar style={{ backgroundColor: "#2563eb" }}>安</Avatar>
        </Space>
      </Header>
      <Layout>
        <Sider width={240} className="app-sidebar">
          <Menu
            mode="inline"
            selectedKeys={[activePage]}
            items={menuItems}
            onClick={(item) => onPageChange(item.key as PageKey)}
          />
        </Sider>
        <Content className="app-main">
          <main className="page-shell">{children}</main>
        </Content>
      </Layout>
    </Layout>
  );
}

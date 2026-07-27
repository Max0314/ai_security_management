import {
  AlertOutlined,
  ApiOutlined,
  AuditOutlined,
  DashboardOutlined,
  KeyOutlined,
  SafetyOutlined,
  SettingOutlined
} from "@ant-design/icons";
import { Avatar, Badge, Layout, Menu, Typography } from "antd";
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
  { key: "dashboard", icon: <DashboardOutlined />, label: "总览" },
  { key: "rules", icon: <KeyOutlined />, label: "规则与检测" },
  { key: "risks", icon: <AlertOutlined />, label: "风险事件" },
  { key: "audit", icon: <AuditOutlined />, label: "审计记录" },
  { key: "plugins", icon: <ApiOutlined />, label: "接入管理" },
  { key: "settings", icon: <SettingOutlined />, label: "系统设置" }
];

export function AppShell({ activePage, onPageChange, children }: AppShellProps) {
  return (
    <Layout className="app-shell">
      <Sider width={216} className="app-sidebar">
        <div className="brand-block">
          <div className="brand-mark">
            <SafetyOutlined />
          </div>
          <div className="brand-copy">
            <Typography.Text strong>AI 安全网关</Typography.Text>
            <Typography.Text type="secondary">Data Guard</Typography.Text>
          </div>
        </div>
        <Menu
          mode="inline"
          selectedKeys={[activePage]}
          items={menuItems}
          onClick={(item) => onPageChange(item.key as PageKey)}
        />
        <div className="sidebar-status">
          <Badge status="success" />
          <div>
            <Typography.Text>检测服务正常</Typography.Text>
            <Typography.Text type="secondary">确定性规则引擎</Typography.Text>
          </div>
        </div>
      </Sider>
      <Layout>
        <Header className="app-header">
          <div>
            <Typography.Text className="header-eyebrow">研发数据安全治理</Typography.Text>
          </div>
          <div className="header-account">
            <div>
              <Typography.Text>本机演示管理员</Typography.Text>
              <Typography.Text type="secondary">安全运营</Typography.Text>
            </div>
            <Avatar>管</Avatar>
          </div>
        </Header>
        <Content className="app-main">
          <main className="page-shell">{children}</main>
        </Content>
      </Layout>
    </Layout>
  );
}

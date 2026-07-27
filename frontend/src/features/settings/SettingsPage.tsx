import { Card, Descriptions, Form, Input, Switch, Typography } from "antd";
import { PageHeader } from "../../components/PageHeader";

export function SettingsPage() {
  return (
    <>
      <PageHeader title="系统设置" description="配置钉钉登录、单域名回调、数据留存、DLP 适配和部署参数。" />
      <div className="settings-grid">
        <Card className="surface-card" title="钉钉 OAuth" variant="borderless">
          <Form layout="vertical">
            <Form.Item label="回调地址">
              <Input value="https://ai-security.example.com/oauth/dingtalk/callback" readOnly />
            </Form.Item>
            <Form.Item label="启用钉钉登录">
              <Switch checked />
            </Form.Item>
          </Form>
        </Card>
        <Card className="surface-card" title="数据留存策略" variant="borderless">
          <Descriptions column={1} size="small">
            <Descriptions.Item label="普通会话">90 天</Descriptions.Item>
            <Descriptions.Item label="风险会话">365 天</Descriptions.Item>
            <Descriptions.Item label="原文查看">记录访问审计</Descriptions.Item>
            <Descriptions.Item label="高风险证据">可扩展审批查看</Descriptions.Item>
          </Descriptions>
          <Typography.Paragraph type="secondary" className="settings-note">
            当前为基础架构默认值，后续可接入组织策略和审批流。
          </Typography.Paragraph>
        </Card>
      </div>
    </>
  );
}

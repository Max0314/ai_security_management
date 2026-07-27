import { Alert, Button, Drawer, Form, Input, InputNumber, Select, Space, Switch } from "antd";
import { useEffect, useState } from "react";
import type {
  DataLevel,
  DecisionAction,
  DecisionMode,
  DetectorType,
  RiskLevel,
  RulePayload,
  RuleRecord
} from "../../types";
import {
  actionMeta,
  categoryLabels,
  dataLevelMeta,
  detectorLabels,
  severityLabels
} from "./ruleConstants";

interface RuleEditorDrawerProps {
  open: boolean;
  rule: RuleRecord | null;
  onClose: () => void;
  onSave: (payload: RulePayload) => Promise<void>;
}

const defaultValues: RulePayload = {
  code: "CUSTOM_SENSITIVE_RULE",
  name: "自定义敏感规则",
  description: "",
  category: "business_confidential",
  detectorType: "keywords",
  pattern: "内部项目代号",
  replacement: "[企业敏感信息]",
  dataLevel: "L3",
  severity: "high",
  defaultAction: "redact",
  decisionMode: "enforce",
  confidence: 85,
  enabled: true,
  priority: 500
};

const patternHelp: Record<DetectorType, string> = {
  regex: "输入兼容 Python regex 的表达式。运行时有超时保护。",
  keywords: "每行一个关键词，执行不区分大小写的精确词典匹配。",
  validator: "内置值：cn_id、bank_card、cn_mobile、email、private_ipv4。",
  entropy: "格式：min_length=24;min_entropy=4.15，仅用于补充检测。",
  metadata: "内置值：sensitive_filename、source_code、hardware_file。"
};

export function RuleEditorDrawer({
  open,
  rule,
  onClose,
  onSave
}: RuleEditorDrawerProps) {
  const [form] = Form.useForm<RulePayload>();
  const [saving, setSaving] = useState(false);
  const detectorType = Form.useWatch("detectorType", form) ?? "keywords";

  useEffect(() => {
    if (!open) return;
    form.setFieldsValue(
      rule
        ? {
            code: rule.code,
            name: rule.name,
            description: rule.description,
            category: rule.category,
            detectorType: rule.detectorType,
            pattern: rule.pattern,
            replacement: rule.replacement,
            dataLevel: rule.dataLevel,
            severity: rule.severity,
            defaultAction: rule.defaultAction,
            decisionMode: rule.decisionMode,
            confidence: rule.confidence,
            enabled: rule.enabled,
            priority: rule.priority,
            expectedVersion: rule.version
          }
        : defaultValues
    );
  }, [form, open, rule]);

  const submit = async () => {
    const values = await form.validateFields();
    setSaving(true);
    try {
      await onSave(values);
    } finally {
      setSaving(false);
    }
  };

  return (
    <Drawer
      title={rule ? `编辑规则 · ${rule.code}` : "新增检测规则"}
      size="large"
      open={open}
      onClose={onClose}
      destroyOnHidden
      extra={
        <Space>
          <Button onClick={onClose}>取消</Button>
          <Button type="primary" loading={saving} onClick={submit}>
            保存规则
          </Button>
        </Space>
      }
    >
      <Alert
        type="info"
        showIcon
        title="保存后立即用于新请求；“观察”模式只展示命中，不参与分级、脱敏或阻断。历史事件不会回算。"
        className="rule-editor-alert"
      />
      <Form form={form} layout="vertical" requiredMark="optional">
        <div className="rule-form-grid">
          <Form.Item
            name="code"
            label="规则编码"
            rules={[
              { required: true },
              {
                pattern: /^[A-Z][A-Z0-9_]{2,79}$/,
                message: "使用大写字母、数字和下划线"
              }
            ]}
          >
            <Input disabled={Boolean(rule?.isSystem)} />
          </Form.Item>
          <Form.Item name="name" label="规则名称" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="category" label="信息分类" rules={[{ required: true }]}>
            <Select
              showSearch
              options={Object.entries(categoryLabels).map(([value, label]) => ({ value, label }))}
            />
          </Form.Item>
          <Form.Item name="detectorType" label="检测器" rules={[{ required: true }]}>
            <Select
              options={(Object.entries(detectorLabels) as Array<[DetectorType, string]>).map(
                ([value, label]) => ({ value, label })
              )}
            />
          </Form.Item>
          <Form.Item name="decisionMode" label="决策参与" rules={[{ required: true }]}>
            <Select
              options={[
                {
                  value: "enforce" satisfies DecisionMode,
                  label: "执行：影响分级与处置"
                },
                {
                  value: "observe" satisfies DecisionMode,
                  label: "观察：仅展示命中"
                }
              ]}
            />
          </Form.Item>
          <Form.Item name="dataLevel" label="数据级别" rules={[{ required: true }]}>
            <Select
              options={(Object.entries(dataLevelMeta) as Array<
                [DataLevel, { name: string }]
              >).map(([value, meta]) => ({ value, label: `${value} ${meta.name}` }))}
            />
          </Form.Item>
          <Form.Item name="severity" label="事件严重度" rules={[{ required: true }]}>
            <Select
              options={(Object.entries(severityLabels) as Array<[RiskLevel, string]>).map(
                ([value, label]) => ({ value, label })
              )}
            />
          </Form.Item>
        </div>
        <Form.Item
          name="pattern"
          label="匹配配置"
          extra={patternHelp[detectorType as DetectorType]}
          rules={[{ required: true }]}
        >
          <Input.TextArea className="rule-pattern-input" rows={5} />
        </Form.Item>
        <Form.Item name="replacement" label="脱敏替换值" rules={[{ required: true }]}>
          <Input />
        </Form.Item>
        <Form.Item name="description" label="规则说明">
          <Input.TextArea rows={2} />
        </Form.Item>
        <div className="rule-form-grid rule-form-grid-three">
          <Form.Item name="defaultAction" label="默认处置" rules={[{ required: true }]}>
            <Select
              options={(Object.entries(actionMeta) as Array<
                [DecisionAction, { label: string }]
              >).map(([value, meta]) => ({ value, label: meta.label }))}
            />
          </Form.Item>
          <Form.Item name="confidence" label="规则置信度" rules={[{ required: true }]}>
            <InputNumber min={1} max={100} addonAfter="%" />
          </Form.Item>
          <Form.Item name="priority" label="执行优先级" rules={[{ required: true }]}>
            <InputNumber min={1} max={9999} />
          </Form.Item>
        </div>
        <Form.Item name="enabled" label="启用状态" valuePropName="checked">
          <Switch checkedChildren="启用" unCheckedChildren="停用" />
        </Form.Item>
      </Form>
    </Drawer>
  );
}

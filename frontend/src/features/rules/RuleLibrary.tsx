import {
  DeleteOutlined,
  EditOutlined,
  PlusOutlined,
  ReloadOutlined,
  SearchOutlined
} from "@ant-design/icons";
import {
  App as AntApp,
  Button,
  Input,
  Popconfirm,
  Select,
  Space,
  Switch,
  Table,
  Tag,
  Typography
} from "antd";
import { useMemo, useState } from "react";
import { api } from "../../lib/api";
import type { DataLevel, RulePayload, RuleRecord } from "../../types";
import { ActionTag, DataLevelTag } from "./RuleVisuals";
import { categoryLabels, detectorLabels } from "./ruleConstants";
import { RuleEditorDrawer } from "./RuleEditorDrawer";

interface RuleLibraryProps {
  rules: RuleRecord[];
  loading: boolean;
  refresh: () => Promise<void>;
}

export function RuleLibrary({ rules, loading, refresh }: RuleLibraryProps) {
  const { message } = AntApp.useApp();
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("all");
  const [level, setLevel] = useState<DataLevel | "all">("all");
  const [enabled, setEnabled] = useState<"all" | "enabled" | "disabled">("all");
  const [editing, setEditing] = useState<RuleRecord | null>(null);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [pendingIds, setPendingIds] = useState<Set<string>>(() => new Set());

  const categoryOptions = useMemo(() => {
    const counts = new Map<string, number>();
    for (const rule of rules) {
      counts.set(rule.category, (counts.get(rule.category) ?? 0) + 1);
    }
    const categories = [...counts.entries()].sort(([left], [right]) =>
      (categoryLabels[left] ?? left).localeCompare(categoryLabels[right] ?? right, "zh-CN")
    );
    return [
      { value: "all", label: `全部分类（${rules.length}）` },
      ...categories.map(([value, count]) => ({
        value,
        label: `${categoryLabels[value] ?? value}（${count}）`
      }))
    ];
  }, [rules]);

  const filtered = useMemo(() => {
    const query = search.trim().toLowerCase();
    return rules.filter((rule) => {
      if (category !== "all" && rule.category !== category) return false;
      if (level !== "all" && rule.dataLevel !== level) return false;
      if (enabled === "enabled" && !rule.enabled) return false;
      if (enabled === "disabled" && rule.enabled) return false;
      return !query ||
        `${rule.code} ${rule.name} ${rule.description} ${rule.category}`
          .toLowerCase()
          .includes(query);
    });
  }, [category, enabled, level, rules, search]);

  const saveRule = async (payload: RulePayload) => {
    try {
      if (editing) await api.updateRule(editing.id, payload);
      else await api.createRule(payload);
      setDrawerOpen(false);
      await refresh();
      void message.success(editing ? "规则已更新" : "规则已创建");
    } catch (error) {
      void message.error(error instanceof Error ? error.message : "保存失败");
      throw error;
    }
  };

  const toggle = async (rule: RuleRecord, next: boolean) => {
    setPendingIds((current) => new Set(current).add(rule.id));
    try {
      await api.toggleRule(rule, next);
      await refresh();
      void message.success(next ? "规则已启用" : "规则已停用");
    } catch (error) {
      void message.error(error instanceof Error ? error.message : "状态更新失败");
    } finally {
      setPendingIds((current) => {
        const nextSet = new Set(current);
        nextSet.delete(rule.id);
        return nextSet;
      });
    }
  };

  const remove = async (rule: RuleRecord) => {
    try {
      await api.deleteRule(rule.id);
      await refresh();
      void message.success("规则已删除");
    } catch (error) {
      void message.error(error instanceof Error ? error.message : "删除失败");
    }
  };

  return (
    <section className="rule-library">
      <div className="rule-library-intro">
        <div>
          <Typography.Title level={4}>检测规则</Typography.Title>
          <Typography.Text type="secondary">
            当前 {rules.length} 条规则，按 {categoryOptions.length - 1} 个信息分类管理
          </Typography.Text>
        </div>
        <Space>
          <Button icon={<ReloadOutlined />} onClick={() => void refresh()}>
            刷新
          </Button>
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => {
              setEditing(null);
              setDrawerOpen(true);
            }}
          >
            新增规则
          </Button>
        </Space>
      </div>

      <div className="rule-toolbar">
        <Input
          allowClear
          prefix={<SearchOutlined />}
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="搜索规则编码、名称或说明"
        />
        <Select
          value={category}
          onChange={setCategory}
          options={categoryOptions}
          aria-label="信息分类筛选"
        />
        <Select
          value={level}
          onChange={setLevel}
          options={[
            { value: "all", label: "全部级别" },
            { value: "L1", label: "L1 公开" },
            { value: "L2", label: "L2 内部" },
            { value: "L3", label: "L3 秘密" },
            { value: "L4", label: "L4 核心秘密" }
          ]}
        />
        <Select
          value={enabled}
          onChange={setEnabled}
          options={[
            { value: "all", label: "全部状态" },
            { value: "enabled", label: "已启用" },
            { value: "disabled", label: "已停用" }
          ]}
        />
      </div>

      <Table
        rowKey="id"
        loading={loading}
        dataSource={filtered}
        pagination={{ pageSize: 10, showSizeChanger: false, showTotal: (total) => `共 ${total} 条` }}
        scroll={{ x: 1180 }}
        columns={[
          {
            title: "规则",
            dataIndex: "name",
            width: 250,
            render: (_, rule) => (
              <div className="rule-name-cell">
                <Space size={6}>
                  <Typography.Text strong>{rule.name}</Typography.Text>
                  {rule.isSystem ? <Tag variant="filled">系统</Tag> : null}
                </Space>
                <Typography.Text type="secondary">{rule.code}</Typography.Text>
              </div>
            )
          },
          {
            title: "分类",
            dataIndex: "category",
            width: 140,
            render: (value) => <Tag>{categoryLabels[value] ?? value}</Tag>
          },
          {
            title: "检测器",
            dataIndex: "detectorType",
            width: 120,
            render: (value) => detectorLabels[value as keyof typeof detectorLabels] ?? value
          },
          {
            title: "级别",
            dataIndex: "dataLevel",
            width: 120,
            render: (value) => <DataLevelTag level={value} />
          },
          {
            title: "默认处置",
            dataIndex: "defaultAction",
            width: 130,
            render: (value) => <ActionTag action={value} />
          },
          {
            title: "决策参与",
            dataIndex: "decisionMode",
            width: 110,
            render: (value) =>
              value === "observe" ? <Tag color="blue">仅观察</Tag> : <Tag color="red">执行</Tag>
          },
          { title: "置信度", dataIndex: "confidence", width: 90, render: (value) => `${value}%` },
          {
            title: "命中次数",
            dataIndex: "hitCount",
            width: 100,
            render: (value) => value.toLocaleString()
          },
          {
            title: "启用",
            dataIndex: "enabled",
            width: 80,
            render: (value, rule) => (
              <Switch
                size="small"
                checked={value}
                loading={pendingIds.has(rule.id)}
                onChange={(next) => void toggle(rule, next)}
              />
            )
          },
          {
            title: "操作",
            key: "actions",
            width: 100,
            fixed: "right",
            render: (_, rule) => (
              <Space size={2}>
                <Button
                  aria-label={`编辑 ${rule.name}`}
                  type="text"
                  size="small"
                  icon={<EditOutlined />}
                  onClick={() => {
                    setEditing(rule);
                    setDrawerOpen(true);
                  }}
                />
                <Popconfirm
                  title={rule.isSystem ? "系统规则不可删除" : "确认删除此规则？"}
                  description={rule.isSystem ? "可关闭启用状态。" : "删除后不可恢复。"}
                  disabled={rule.isSystem}
                  onConfirm={() => void remove(rule)}
                >
                  <Button
                    aria-label={`删除 ${rule.name}`}
                    danger
                    type="text"
                    size="small"
                    disabled={rule.isSystem}
                    icon={<DeleteOutlined />}
                  />
                </Popconfirm>
              </Space>
            )
          }
        ]}
      />

      <RuleEditorDrawer
        open={drawerOpen}
        rule={editing}
        onClose={() => setDrawerOpen(false)}
        onSave={saveRule}
      />
    </section>
  );
}

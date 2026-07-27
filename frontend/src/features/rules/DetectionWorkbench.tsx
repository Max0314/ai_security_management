import {
  CheckCircleFilled,
  CloudUploadOutlined,
  CopyOutlined,
  FileSearchOutlined,
  SafetyCertificateOutlined
} from "@ant-design/icons";
import {
  Alert,
  App as AntApp,
  Button,
  Collapse,
  Empty,
  Input,
  Segmented,
  Select,
  Space,
  Tabs,
  Tag,
  Typography,
  Upload
} from "antd";
import type { UploadFile } from "antd";
import { useMemo, useState } from "react";
import { api } from "../../lib/api";
import type {
  DataLevel,
  Direction,
  RuleMatch,
  ScanContext,
  ScanResult
} from "../../types";
import { ActionTag, DataLevelTag } from "./RuleVisuals";
import {
  categoryLabels,
  dataLevelMeta,
  departmentOptions,
  operationOptions,
  sampleCases
} from "./ruleConstants";

type SimulatorMode = "input" | "output" | "file";

const DEFAULT_SEND_TARGET = {
  toolType: "ChatGPT",
  destinationType: "T1" as const,
  name: "外部 ChatGPT",
  policyLabel: "T1 公有云消费级"
};

export function DetectionWorkbench({ onScanned }: { onScanned: () => void }) {
  const { message } = AntApp.useApp();
  const [mode, setMode] = useState<SimulatorMode>("input");
  const [content, setContent] = useState<string>(sampleCases.combined.content);
  const [department, setDepartment] = useState("AI 应用研发部");
  const [operationType, setOperationType] = useState("text");
  const [declaredLevel, setDeclaredLevel] = useState<DataLevel | undefined>();
  const [fileList, setFileList] = useState<UploadFile[]>([]);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [result, setResult] = useState<ScanResult | null>(null);
  const [loading, setLoading] = useState(false);

  const context: ScanContext = useMemo(
    () => ({
      toolType: DEFAULT_SEND_TARGET.toolType,
      userId: "本机演示用户",
      department,
      direction: (mode === "output" ? "output" : "input") as Direction,
      destinationType: DEFAULT_SEND_TARGET.destinationType,
      operationType: mode === "file" ? "file_upload" : operationType,
      declaredLevel,
      approvedException: false
    }),
    [declaredLevel, department, mode, operationType]
  );

  const applySample = (key: keyof typeof sampleCases) => {
    const sample = sampleCases[key];
    setContent(sample.content);
    setOperationType(sample.operationType);
    setDeclaredLevel(sample.declaredLevel);
    setMode("input");
    setResult(null);
  };

  const runScan = async () => {
    if (mode === "file" && !selectedFile) {
      void message.warning("请先选择要检测的文件");
      return;
    }
    if (mode !== "file" && !content.trim()) {
      void message.warning("请输入需要检测的内容");
      return;
    }
    setLoading(true);
    try {
      const next =
        mode === "file"
          ? await api.scanFile(selectedFile as File, context)
          : await api.scan(content, context);
      setResult(next);
      onScanned();
      void message.success("检测完成，事件摘要已写入审计记录");
    } catch (error) {
      void message.error(error instanceof Error ? error.message : "检测服务暂不可用");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="workbench-frame">
      <section className="workbench-input" aria-label="检测输入">
        <Typography.Text className="section-label">模拟场景</Typography.Text>
        <Segmented
          block
          value={mode}
          onChange={(value) => {
            setMode(value as SimulatorMode);
            setResult(null);
          }}
          options={[
            { label: "用户输入", value: "input" },
            { label: "模型输出", value: "output" },
            { label: "上传文件", value: "file", icon: <CloudUploadOutlined /> }
          ]}
        />

        <div className="send-target-context" role="note" aria-label="固定发送目标">
          <div>
            <Typography.Text type="secondary">发送目标</Typography.Text>
            <Space size={6} wrap>
              <Typography.Text strong>{DEFAULT_SEND_TARGET.name}</Typography.Text>
              <Tag color="blue">{DEFAULT_SEND_TARGET.policyLabel}</Tag>
            </Space>
          </div>
          <Typography.Text type="secondary">
            例如：用户准备把提示词、代码片段或文件发送给 ChatGPT，系统统一按对外发送策略检测。
            目标选择已锁定，不允许在页面降低安全等级。
          </Typography.Text>
        </div>

        <div className="workbench-basic-fields workbench-basic-fields-single">
          <label>
            <span>部门</span>
            <Select value={department} onChange={setDepartment} options={departmentOptions} />
          </label>
        </div>

        <div className="input-content-block">
          <div className="input-content-head">
            <Typography.Text>待检测内容</Typography.Text>
            {mode !== "file" ? (
              <Typography.Text type="secondary">{content.length.toLocaleString()} 字</Typography.Text>
            ) : null}
          </div>
          {mode === "file" ? (
            <Upload.Dragger
              className="secure-upload"
              maxCount={1}
              fileList={fileList}
              beforeUpload={(file) => {
                setFileList([file]);
                setSelectedFile(file);
                setResult(null);
                return false;
              }}
              onRemove={() => {
                setFileList([]);
                setSelectedFile(null);
                setResult(null);
              }}
              accept=".txt,.md,.csv,.json,.yaml,.yml,.xml,.log,.env,.py,.js,.ts,.tsx,.java,.go,.rs,.sql,.pdf,.docx,.xlsx,.zip,.pem,.key,.p12,.pfx"
            >
              <p className="ant-upload-drag-icon">
                <CloudUploadOutlined />
              </p>
              <p className="ant-upload-text">拖拽或选择文件</p>
              <p className="ant-upload-hint">
                文本、代码、PDF、DOCX、XLSX、ZIP，最大 5 MB；无法完整解析时默认阻断
              </p>
            </Upload.Dragger>
          ) : (
            <Input.TextArea
              className="security-textarea"
              value={content}
              onChange={(event) => {
                setContent(event.target.value);
                setResult(null);
              }}
              autoSize={{ minRows: 13, maxRows: 19 }}
              placeholder={
                mode === "input"
                  ? "模拟用户即将发送给模型的内容"
                  : "模拟模型即将返回给用户的内容"
              }
            />
          )}
        </div>

        <Collapse
          ghost
          className="advanced-settings"
          items={[
            {
              key: "advanced",
              label: "高级场景设置",
              children: (
                <div className="advanced-grid">
                  <label>
                    <span>操作类型</span>
                    <Select
                      value={operationType}
                      onChange={setOperationType}
                      options={operationOptions}
                    />
                  </label>
                  <label>
                    <span>来源声明级别</span>
                    <Select
                      allowClear
                      value={declaredLevel}
                      onChange={setDeclaredLevel}
                      placeholder="自动识别"
                      options={(["L1", "L2", "L3", "L4"] as DataLevel[]).map((level) => ({
                        value: level,
                        label: `${level} ${dataLevelMeta[level].name}`
                      }))}
                    />
                  </label>
                </div>
              )
            }
          ]}
        />

        <div className="workbench-actions">
          <div className="sample-shortcuts">
            <Typography.Text type="secondary">示例</Typography.Text>
            {(Object.keys(sampleCases) as Array<keyof typeof sampleCases>).map((key) => (
              <Button key={key} type="link" size="small" onClick={() => applySample(key)}>
                {sampleCases[key].label}
              </Button>
            ))}
          </div>
          <Button
            type="primary"
            size="large"
            icon={<FileSearchOutlined />}
            loading={loading}
            onClick={runScan}
          >
            开始检测
          </Button>
        </div>
      </section>

      <section className="workbench-result" aria-label="检测结果">
        {result ? (
          <ResultInspector result={result} sourceContent={mode === "file" ? null : content} />
        ) : (
          <ResultEmpty />
        )}
      </section>
    </div>
  );
}

function ResultEmpty() {
  return (
    <div className="result-empty">
      <Empty
        image={<SafetyCertificateOutlined className="result-empty-icon" />}
        description={
          <Space orientation="vertical" size={4}>
            <Typography.Text strong>等待检测</Typography.Text>
            <Typography.Text type="secondary">
              此处将显示风险级别、命中证据和可发送的脱敏内容
            </Typography.Text>
          </Space>
        }
      />
    </div>
  );
}

function sourcePosition(content: string, start: number) {
  const prefix = content.slice(0, Math.max(0, start));
  const lines = prefix.split("\n");
  return `第 ${lines.length} 行，第 ${(lines.at(-1)?.length ?? 0) + 1} 列`;
}

function sourceExcerpt(match: RuleMatch, content: string | null) {
  if (!content || match.start === match.end || match.end > content.length) {
    return { excerpt: match.excerpt, position: null };
  }
  return {
    excerpt: content.slice(match.start, match.end).replace(/\n/g, " "),
    position: sourcePosition(content, match.start)
  };
}

function ResultInspector({
  result,
  sourceContent
}: {
  result: ScanResult;
  sourceContent: string | null;
}) {
  const { message } = AntApp.useApp();
  const decisionMatches = result.matches.filter((item) => item.affectsDecision !== false);
  const observedMatches = result.matches.filter((item) => item.affectsDecision === false);
  const confidence = decisionMatches.length
    ? Math.max(...decisionMatches.map((item) => item.confidence))
    : null;
  const dangerous = result.action.includes("block") || result.action.includes("alert");

  const copyProcessed = async () => {
    await navigator.clipboard.writeText(result.processedContent);
    void message.success("已复制脱敏结果");
  };

  return (
    <>
      <div className={`result-decision ${dangerous ? "result-decision-danger" : ""}`}>
        <div className="result-status-line">
          <CheckCircleFilled />
          <span>检测完成</span>
          <span className="result-scan-status">{result.scanStatus}</span>
        </div>
        <div className="result-decision-main">
          <SafetyCertificateOutlined />
          <div>
            <Typography.Title level={2}>
              {result.dataLevel} {result.dataLevelName}
            </Typography.Title>
            <Typography.Title level={3}>{result.actionLabel}</Typography.Title>
          </div>
        </div>
        <div className="result-facts">
          <span>处置证据最高置信度 {confidence === null ? "无" : `${confidence}%`}</span>
          <span>影响处置 {decisionMatches.length} 条</span>
          <span>仅提示 {observedMatches.length} 条</span>
          <span>凭据/个人信息残留 {result.processingSummary.residualFindings} 项</span>
        </div>
      </div>

      <Tabs
        className="result-tabs"
        defaultActiveKey="findings"
        items={[
          {
            key: "findings",
            label: `判定明细 · ${decisionMatches.length}/${result.matches.length}`,
            children: (
              <div className="result-tab-body">
                {observedMatches.length ? (
                  <Alert
                    className="finding-decision-summary"
                    type="info"
                    showIcon
                    title={`${observedMatches.length} 条普通词或弱证据仅供定位，不参与分级、脱敏或阻断`}
                  />
                ) : null}
                {result.matches.length ? (
                  <div className="finding-list">
                    {[...decisionMatches, ...observedMatches].map((match) => {
                      const source = sourceExcerpt(match, sourceContent);
                      return (
                        <div
                          className={`finding-row ${
                            match.affectsDecision === false ? "finding-row-observe" : ""
                          }`}
                          key={`${match.ruleCode}-${match.start}-${match.end}`}
                        >
                          <div className="finding-content">
                            <div className="finding-title">
                              <Typography.Text strong>{match.label}</Typography.Text>
                              <DataLevelTag level={match.dataLevel} />
                              {match.affectsDecision === false ? (
                                <Tag color="blue">仅提示</Tag>
                              ) : (
                                <Tag color="red">影响处置</Tag>
                              )}
                            </div>
                            <Typography.Text type="secondary">
                              {match.ruleCode} · {match.rationale}
                              {source.position ? ` · ${source.position}` : ""}
                            </Typography.Text>
                            <code>{source.excerpt}</code>
                          </div>
                          <Typography.Text type="secondary">{match.confidence}%</Typography.Text>
                        </div>
                      );
                    })}
                  </div>
                ) : (
                  <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description="未命中敏感规则" />
                )}
                <div className="result-recommendation">
                  <Typography.Text strong>建议处置</Typography.Text>
                  <ol>
                    {result.suggestions.slice(0, 3).map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ol>
                </div>
              </div>
            )
          },
          {
            key: "processed",
            label: "脱敏结果",
            children: (
              <div className="result-tab-body">
                <div className="processed-head">
                  <Space>
                    <ActionTag action={result.action} />
                    <Typography.Text type="secondary">
                      已执行 {result.processingSummary.replacements} 处确定性替换
                    </Typography.Text>
                  </Space>
                  <Button icon={<CopyOutlined />} onClick={copyProcessed}>
                    复制
                  </Button>
                </div>
                <pre className="processed-content">{result.processedContent || "没有可展示的文本内容"}</pre>
                {result.processingSummary.residualFindings > 0 ? (
                  <Alert type="warning" showIcon title="脱敏后仍存在残留风险，禁止直接发送" />
                ) : (
                  <Alert type="success" showIcon title="脱敏结果已通过凭据与个人信息残留复检" />
                )}
              </div>
            )
          },
          {
            key: "policy",
            label: "策略依据",
            children: (
              <div className="result-tab-body policy-basis">
                {result.policyBasis.map((item) => (
                  <div key={item}>
                    <CheckCircleFilled />
                    <Typography.Text>{item}</Typography.Text>
                  </div>
                ))}
                <div className="category-line">
                  <Typography.Text type="secondary">识别分类</Typography.Text>
                  <Space wrap>
                    {result.categories.map((category) => (
                      <Tag key={category}>{categoryLabels[category] ?? category}</Tag>
                    ))}
                  </Space>
                </div>
              </div>
            )
          },
          {
            key: "json",
            label: "JSON",
            children: (
              <div className="result-tab-body">
                <pre className="processed-content json-content">
                  {JSON.stringify(result.structuredOutput, null, 2)}
                </pre>
              </div>
            )
          }
        ]}
      />
    </>
  );
}

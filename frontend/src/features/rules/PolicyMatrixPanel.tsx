import { Alert, Table, Tag, Typography } from "antd";
import type { PolicyMatrixRow } from "../../types";
import { ActionTag, DataLevelTag } from "./RuleVisuals";

export function PolicyMatrixPanel({ rows }: { rows: PolicyMatrixRow[] }) {
  return (
    <section className="policy-panel">
      <div className="policy-intro">
        <Typography.Title level={4}>数据分级与发送目标策略</Typography.Title>
        <Typography.Paragraph type="secondary">
          当前实验台固定发送到外部 ChatGPT，对应 T1 对外策略；T2/T3 作为未来接入企业批准模型和私有化模型时的预留策略。
        </Typography.Paragraph>
      </div>
      <Alert
        type="warning"
        showIcon
        title="T1 先按等级矩阵确定基线，再结合类别和可脱敏性调整：单个联系方式可脱敏，身份证、银行卡、批量明细和凭据仍阻断。"
        description="账号口令、API Key、私钥和会话令牌不受矩阵“允许”项影响，禁止进入任何模型明文上下文。"
      />
      <Table
        className="policy-table"
        rowKey="dataLevel"
        pagination={false}
        dataSource={rows}
        scroll={{ x: 860 }}
        columns={[
          {
            title: "数据级别",
            dataIndex: "dataLevel",
            width: 140,
            render: (value) => <DataLevelTag level={value} />
          },
          {
            title: "定义与示例",
            key: "definition",
            render: (_, row) => (
              <div className="policy-definition">
                <Typography.Text>{row.description}</Typography.Text>
                <div>
                  {row.examples.map((example) => (
                    <Tag key={example}>{example}</Tag>
                  ))}
                </div>
              </div>
            )
          },
          {
            title: "T1 外部 ChatGPT",
            dataIndex: "t1Action",
            width: 130,
            render: (value) => <ActionTag action={value} />
          },
          {
            title: "T2 企业批准模型",
            dataIndex: "t2Action",
            width: 130,
            render: (value) => <ActionTag action={value} />
          },
          {
            title: "T3 私有化模型",
            dataIndex: "t3Action",
            width: 130,
            render: (value) => <ActionTag action={value} />
          }
        ]}
      />
      <div className="policy-notes">
        <Typography.Title level={5}>决策优先级</Typography.Title>
        <ol>
          <li>凭据、密钥、私钥与会话材料：无条件阻断并预警。</li>
          <li>不可解析、加密或超过扫描上限的文件：扫描不完整即阻断。</li>
          <li>单个手机号、姓名、地址等可可靠替换的内容：T1 下脱敏后允许。</li>
          <li>身份证、银行卡、批量客户、人事薪酬和经营明细：T1 下继续阻断。</li>
          <li>无上下文高熵字符串仅观察；字段、Bearer 或厂商格式命中后再升级为凭据。</li>
          <li>模型输出侧将“阻断”转换为“展示前脱敏”，并保留预警和审计。</li>
        </ol>
      </div>
    </section>
  );
}

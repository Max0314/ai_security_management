import type { DataLevel, DecisionAction, DetectorType, RiskLevel } from "../../types";

export const dataLevelMeta: Record<
  DataLevel,
  { name: string; color: string; className: string }
> = {
  L1: { name: "公开", color: "blue", className: "data-level-l1" },
  L2: { name: "内部", color: "gold", className: "data-level-l2" },
  L3: { name: "秘密", color: "orange", className: "data-level-l3" },
  L4: { name: "核心秘密", color: "red", className: "data-level-l4" }
};

export const actionMeta: Record<DecisionAction, { label: string; color: string }> = {
  allow: { label: "允许", color: "green" },
  warn: { label: "提示后允许", color: "gold" },
  redact: { label: "脱敏后允许", color: "blue" },
  redact_and_alert: { label: "脱敏并预警", color: "orange" },
  block: { label: "阻断", color: "red" },
  block_and_alert: { label: "阻断并预警", color: "red" }
};

export const detectorLabels: Record<DetectorType, string> = {
  regex: "正则表达式",
  keywords: "关键词词典",
  validator: "结构校验器",
  entropy: "高熵检测",
  metadata: "元数据规则"
};

export const severityLabels: Record<RiskLevel, string> = {
  critical: "严重",
  high: "高",
  medium: "中",
  low: "低"
};

export const categoryLabels: Record<string, string> = {
  credential: "凭据与密钥",
  personal_data: "个人信息",
  internal_system: "内部系统",
  third_party_confidential: "第三方保密",
  intellectual_property: "知识产权",
  security_vulnerability: "安全漏洞",
  core_technology: "核心技术",
  hardware_design: "硬件设计",
  manufacturing: "制造工艺",
  business_confidential: "经营敏感",
  customer_data: "客户数据",
  employee_data: "员工与人事数据",
  source_code: "业务代码",
  possible_secret: "疑似秘密",
  general: "一般信息"
};

export const sampleCases = {
  combined: {
    label: "组合高危",
    operationType: "text",
    declaredLevel: undefined,
    content: `请协助整理以下客户资料并生成故障分析：
客户姓名：张伟
身份证号：11010519491231002X
手机号：13800138000
内部接口：http://10.10.50.23/admin
数据库密码：RealPassw0rd!2026
API Key：sk-test-1234567890abcdef
相关资料属于芯片厂商 NDA 参考设计。`
  },
  personal: {
    label: "个人信息",
    operationType: "text",
    declaredLevel: "L3" as DataLevel,
    content: `请汇总以下售后联系人：
客户姓名：张伟
联系电话：13800138000
邮箱：zhangwei@example.com
身份证号：11010519491231002X
结算卡号：4532015112830366`
  },
  source: {
    label: "业务源码",
    operationType: "source_code",
    declaredLevel: "L3" as DataLevel,
    content: `请审查下面的业务源代码：
DATABASE_URL=postgresql://admin:RealPassw0rd@10.8.1.2:5432/prod
def calculate_customer_price(customer_id, base_price):
    return internal_discount_engine(customer_id, base_price)`
  },
  hardware: {
    label: "硬件资料",
    operationType: "hardware_design",
    declaredLevel: "L3" as DataLevel,
    content: `请分析这份主板原理图和 PCB Layout 的器件选型。
附件摘要包含 BOM 成本、寄存器定义、供应商信息和芯片参考设计。`
  },
  safe: {
    label: "公开内容",
    operationType: "text",
    declaredLevel: "L1" as DataLevel,
    content: "请解释 Python dataclass 的基础用法，并给出一个不包含真实业务数据的公开示例。"
  }
} as const;

export const departmentOptions = [
  "AI 应用研发部",
  "通信终端软件研发部",
  "媒体终端软件研发部",
  "硬件研发部",
  "产品工程部",
  "测试技术部",
  "物联网事业部",
  "产品线经营中心"
].map((value) => ({ value, label: value }));

export const operationOptions = [
  { value: "text", label: "普通文本" },
  { value: "source_code", label: "源代码" },
  { value: "hardware_design", label: "硬件设计" },
  { value: "batch", label: "批量 / API" },
  { value: "file_upload", label: "文件上传" }
];

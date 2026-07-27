from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel


DataLevel = Literal["L1", "L2", "L3", "L4"]
RiskLevel = Literal["low", "medium", "high", "critical"]
DecisionAction = Literal[
    "allow",
    "warn",
    "redact",
    "redact_and_alert",
    "block",
    "block_and_alert",
]
DecisionMode = Literal["enforce", "observe"]
DestinationType = Literal["T1", "T2", "T3"]
Direction = Literal["input", "output"]


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=to_camel)


class ScanRequest(CamelModel):
    tool_type: str = Field(min_length=1, max_length=80)
    user_id: str = Field(min_length=1, max_length=120)
    conversation_id: str = Field(default="preview-conversation", max_length=120)
    request_id: str = Field(min_length=1, max_length=120)
    department: str = Field(default="研发中心", max_length=120)
    direction: Direction = "input"
    destination_type: DestinationType = "T1"
    operation_type: str = Field(default="text", max_length=40)
    declared_level: DataLevel | None = None
    approved_exception: bool = False
    content: str = Field(max_length=200_000)
    file_name: str | None = Field(default=None, max_length=255)
    scan_complete: bool = True
    scan_issues: list[str] = Field(default_factory=list)


class RuleMatch(CamelModel):
    rule_code: str
    label: str
    category: str
    detector_type: str
    data_level: DataLevel
    severity: RiskLevel
    decision_mode: DecisionMode
    affects_decision: bool
    confidence: int = Field(ge=0, le=100)
    excerpt: str
    start: int = Field(ge=0)
    end: int = Field(ge=0)
    rationale: str


class ProcessingSummary(CamelModel):
    original_length: int
    processed_length: int
    replacements: int
    residual_findings: int
    residual_data_level: DataLevel
    transformations: list[str]


class FileScanMetadata(CamelModel):
    file_name: str
    media_type: str
    size_bytes: int
    extracted_chars: int
    parser: str


class ScanResult(CamelModel):
    request_id: str
    risk_level: RiskLevel
    data_level: DataLevel
    data_level_name: str
    action: DecisionAction
    action_label: str
    categories: list[str]
    matches: list[RuleMatch]
    processed_content: str
    masked_content: str
    scan_complete: bool
    scan_status: str
    policy_basis: list[str]
    suggestions: list[str]
    processing_summary: ProcessingSummary
    structured_output: dict[str, Any]
    file: FileScanMetadata | None = None


class RuleBase(CamelModel):
    code: str = Field(pattern=r"^[A-Z][A-Z0-9_]{2,79}$")
    name: str = Field(min_length=2, max_length=160)
    description: str = Field(default="", max_length=1000)
    category: str = Field(min_length=2, max_length=80)
    detector_type: Literal["regex", "keywords", "validator", "entropy", "metadata"]
    pattern: str = Field(default="", max_length=8000)
    replacement: str = Field(default="[敏感信息已移除]", max_length=160)
    data_level: DataLevel
    severity: RiskLevel
    default_action: DecisionAction
    decision_mode: DecisionMode = "enforce"
    confidence: int = Field(default=90, ge=1, le=100)
    enabled: bool = True
    priority: int = Field(default=100, ge=1, le=9999)

    @field_validator("pattern")
    @classmethod
    def require_pattern_for_configurable_detectors(cls, value: str, info):
        detector_type = info.data.get("detector_type")
        if detector_type in {"regex", "keywords", "validator", "metadata"} and not value.strip():
            raise ValueError("该检测器类型必须配置匹配表达式或内置校验器名称")
        return value


class RuleCreate(RuleBase):
    pass


class RuleUpdate(RuleBase):
    expected_version: int | None = Field(default=None, ge=1)


class RuleRead(RuleBase):
    id: str
    hit_count: int
    is_system: bool
    version: int
    created_at: str
    updated_at: str


class RuleToggle(CamelModel):
    enabled: bool
    expected_version: int | None = Field(default=None, ge=1)


class PolicyMatrixRow(CamelModel):
    data_level: DataLevel
    name: str
    description: str
    t1_action: DecisionAction
    t2_action: DecisionAction
    t3_action: DecisionAction
    examples: list[str]

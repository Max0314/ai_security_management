from pydantic import BaseModel, ConfigDict, Field


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True)


class ScanRequest(CamelModel):
    tool_type: str = Field(alias="toolType")
    user_id: str = Field(alias="userId")
    conversation_id: str = Field(alias="conversationId")
    request_id: str = Field(alias="requestId")
    content: str


class RuleMatch(CamelModel):
    rule_code: str = Field(alias="ruleCode")
    label: str
    category: str
    severity: str
    excerpt: str


class ScanResult(CamelModel):
    request_id: str = Field(alias="requestId")
    risk_level: str = Field(alias="riskLevel")
    action: str
    categories: list[str]
    matches: list[RuleMatch]
    masked_content: str = Field(alias="maskedContent")

from pydantic import BaseModel, ConfigDict, Field


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True)


class PluginInstall(CamelModel):
    id: str
    employee_name: str = Field(alias="employeeName")
    department: str
    tool_type: str = Field(alias="toolType")
    version: str
    status: str
    last_heartbeat_at: str = Field(alias="lastHeartbeatAt")


class RiskEvent(CamelModel):
    id: str
    employee_name: str = Field(alias="employeeName")
    department: str
    tool_type: str = Field(alias="toolType")
    risk_level: str = Field(alias="riskLevel")
    category: str
    action: str
    created_at: str = Field(alias="createdAt")


class RuleRecord(CamelModel):
    id: str
    code: str
    name: str
    category: str
    severity: str
    enabled: bool


class ConversationRecord(CamelModel):
    id: str
    employee_name: str = Field(alias="employeeName")
    tool_type: str = Field(alias="toolType")
    risk_level: str = Field(alias="riskLevel")
    message_count: int = Field(alias="messageCount")
    updated_at: str = Field(alias="updatedAt")

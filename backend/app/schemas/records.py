from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=to_camel)


class PluginInstall(CamelModel):
    id: str
    employee_name: str
    department: str
    tool_type: str
    version: str
    status: str
    last_heartbeat_at: str


class RiskEvent(CamelModel):
    id: str
    employee_name: str
    department: str
    tool_type: str
    risk_level: str
    category: str
    action: str
    created_at: str


class RuleRecord(CamelModel):
    id: str
    code: str
    name: str
    category: str
    severity: str
    enabled: bool


class ConversationRecord(CamelModel):
    id: str
    employee_name: str
    tool_type: str
    risk_level: str
    message_count: int
    updated_at: str

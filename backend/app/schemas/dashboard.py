from pydantic import BaseModel, ConfigDict, Field


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True)


class PluginCoverage(CamelModel):
    total: int
    installed: int
    active: int
    outdated: int


class RiskSummary(CamelModel):
    critical: int
    high: int
    medium: int
    low: int


class TrendPoint(CamelModel):
    date: str
    risks: int
    conversations: int
    blocked: int


class DashboardSummary(CamelModel):
    plugin_coverage: PluginCoverage = Field(alias="pluginCoverage")
    risk_summary: RiskSummary = Field(alias="riskSummary")
    risk_trend: list[TrendPoint] = Field(alias="riskTrend")

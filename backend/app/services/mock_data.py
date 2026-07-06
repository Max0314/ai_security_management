from app.schemas.dashboard import DashboardSummary, PluginCoverage, RiskSummary, TrendPoint
from app.schemas.records import ConversationRecord, PluginInstall, RiskEvent, RuleRecord


def dashboard_summary() -> DashboardSummary:
    return DashboardSummary(
        plugin_coverage=PluginCoverage(total=128, installed=93, active=76, outdated=11),
        risk_summary=RiskSummary(critical=8, high=21, medium=64, low=188),
        risk_trend=[
            TrendPoint(date="07-01", risks=18, conversations=320, blocked=3),
            TrendPoint(date="07-02", risks=24, conversations=356, blocked=5),
            TrendPoint(date="07-03", risks=17, conversations=338, blocked=2),
            TrendPoint(date="07-04", risks=31, conversations=401, blocked=7),
            TrendPoint(date="07-05", risks=29, conversations=386, blocked=6),
            TrendPoint(date="07-06", risks=22, conversations=364, blocked=4),
        ],
    )


def plugin_installs() -> list[PluginInstall]:
    return [
        PluginInstall(id="pi-001", employee_name="岳姗", department="研发管理部", tool_type="Codex", version="0.1.0", status="active", last_heartbeat_at="2026-07-06 19:12"),
        PluginInstall(id="pi-002", employee_name="陈鹏列", department="平台研发部", tool_type="neocoder", version="0.1.0", status="active", last_heartbeat_at="2026-07-06 19:10"),
        PluginInstall(id="pi-003", employee_name="韩文瀚", department="技术委员会", tool_type="Codex", version="0.0.8", status="outdated", last_heartbeat_at="2026-07-05 16:40"),
    ]


def risk_events() -> list[RiskEvent]:
    return [
        RiskEvent(id="re-001", employee_name="岳姗", department="研发管理部", tool_type="Codex", risk_level="critical", category="secret", action="block", created_at="2026-07-06 18:43"),
        RiskEvent(id="re-002", employee_name="陈鹏列", department="平台研发部", tool_type="neocoder", risk_level="high", category="customer_data", action="mask", created_at="2026-07-06 17:22"),
        RiskEvent(id="re-003", employee_name="韩文瀚", department="技术委员会", tool_type="Codex", risk_level="medium", category="internal_system", action="warn", created_at="2026-07-06 15:08"),
    ]


def rules() -> list[RuleRecord]:
    return [
        RuleRecord(id="rule-001", code="SECRET_TOKEN", name="访问令牌与 API Key", category="secret", severity="critical", enabled=True),
        RuleRecord(id="rule-002", code="CUSTOMER_DATA", name="客户资料", category="customer_data", severity="high", enabled=True),
        RuleRecord(id="rule-003", code="INTERNAL_ADDRESS", name="内网地址", category="internal_system", severity="medium", enabled=True),
    ]


def conversations() -> list[ConversationRecord]:
    return [
        ConversationRecord(id="conv-001", employee_name="岳姗", tool_type="Codex", risk_level="critical", message_count=8, updated_at="2026-07-06 18:45"),
        ConversationRecord(id="conv-002", employee_name="陈鹏列", tool_type="neocoder", risk_level="high", message_count=5, updated_at="2026-07-06 17:25"),
        ConversationRecord(id="conv-003", employee_name="韩文瀚", tool_type="Codex", risk_level="medium", message_count=12, updated_at="2026-07-06 15:12"),
    ]

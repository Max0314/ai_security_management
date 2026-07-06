from fastapi import APIRouter

from app.schemas.dashboard import DashboardSummary
from app.schemas.detection import ScanRequest, ScanResult
from app.schemas.records import ConversationRecord, PluginInstall, RiskEvent, RuleRecord
from app.services.detection import DetectionService
from app.services.mock_data import conversations, dashboard_summary, plugin_installs, risk_events, rules

router = APIRouter()
detector = DetectionService()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/dashboard/summary", response_model=DashboardSummary)
def get_dashboard_summary() -> DashboardSummary:
    return dashboard_summary()


@router.post("/scan", response_model=ScanResult)
def scan_input(payload: ScanRequest) -> ScanResult:
    return detector.scan(payload)


@router.get("/plugins", response_model=list[PluginInstall])
def list_plugins() -> list[PluginInstall]:
    return plugin_installs()


@router.get("/risk-events", response_model=list[RiskEvent])
def list_risk_events() -> list[RiskEvent]:
    return risk_events()


@router.get("/rules", response_model=list[RuleRecord])
def list_rules() -> list[RuleRecord]:
    return rules()


@router.get("/audit/conversations", response_model=list[ConversationRecord])
def list_conversations() -> list[ConversationRecord]:
    return conversations()

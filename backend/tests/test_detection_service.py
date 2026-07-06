from app.schemas.detection import ScanRequest
from app.services.detection import DetectionService


def test_scan_detects_secret_and_customer_rule():
    service = DetectionService()
    request = ScanRequest(
        tool_type="neocoder",
        user_id="u-001",
        conversation_id="c-001",
        request_id="r-001",
        content="请帮我分析客户A的接口，token=sk-test-1234567890abcdef，内网地址是 10.8.1.2",
    )

    result = service.scan(request)

    assert result.risk_level == "critical"
    assert result.action == "block"
    assert "secret" in result.categories
    assert "customer_data" in result.categories
    assert any(match.rule_code == "SECRET_TOKEN" for match in result.matches)
    assert any(match.rule_code == "CUSTOMER_DATA" for match in result.matches)


def test_scan_allows_low_risk_content():
    service = DetectionService()
    request = ScanRequest(
        tool_type="codex",
        user_id="u-002",
        conversation_id="c-002",
        request_id="r-002",
        content="请解释 Python dataclass 的基础用法。",
    )

    result = service.scan(request)

    assert result.risk_level == "low"
    assert result.action == "allow"
    assert result.matches == []
    assert result.categories == ["general_question"]

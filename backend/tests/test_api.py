from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_dashboard_summary_shape():
    response = client.get("/api/dashboard/summary")

    assert response.status_code == 200
    payload = response.json()
    assert payload["pluginCoverage"]["installed"] >= 0
    assert payload["riskSummary"]["critical"] >= 0
    assert isinstance(payload["riskTrend"], list)


def test_scan_endpoint_returns_risk_result():
    response = client.post(
        "/api/scan",
        json={
            "toolType": "neocoder",
            "userId": "u-001",
            "conversationId": "c-001",
            "requestId": "r-001",
            "content": "客户A资料包含 AKIA1234567890ABCDEF，请检查。",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["riskLevel"] in {"high", "critical"}
    assert payload["action"] in {"mask", "block"}

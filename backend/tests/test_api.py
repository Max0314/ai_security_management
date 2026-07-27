from sqlalchemy import desc, select

from app.models import ScanEventModel


def test_health_endpoint(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["database"] == "ok"
    assert response.json()["rules"] >= 15


def test_scan_endpoint_returns_structured_risk_result(client):
    response = client.post(
        "/api/scan",
        json={
            "toolType": "Codex",
            "userId": "u-001",
            "conversationId": "c-001",
            "requestId": "api-r-001",
            "department": "通讯终端软件研发部",
            "destinationType": "T1",
            "operationType": "text",
            "content": "客户资料中包含 token=sk-test-1234567890abcdef，内网地址是 10.8.1.2。",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["dataLevel"] == "L4"
    assert payload["action"] == "block_and_alert"
    assert payload["scanComplete"] is True
    assert payload["processingSummary"]["residualFindings"] == 0
    assert "sk-test-1234567890abcdef" not in payload["processedContent"]
    assert payload["structuredOutput"]["contentFingerprint"]


def test_rule_toggle_changes_live_detection(client):
    rules = client.get("/api/rules").json()
    target = next(rule for rule in rules if rule["code"] == "INTERNAL_NETWORK")

    disabled = client.patch(
        f"/api/rules/{target['id']}/enabled",
        json={"enabled": False, "expectedVersion": target["version"]},
    )
    assert disabled.status_code == 200

    response = client.post(
        "/api/scan",
        json={
            "toolType": "Codex",
            "userId": "u-002",
            "requestId": "api-r-toggle",
            "destinationType": "T1",
            "content": "测试环境地址是 10.20.30.40",
        },
    )
    assert response.status_code == 200
    assert all(item["ruleCode"] != "INTERNAL_NETWORK" for item in response.json()["matches"])

    reenabled = client.patch(
        f"/api/rules/{target['id']}/enabled",
        json={"enabled": True, "expectedVersion": disabled.json()["version"]},
    )
    assert reenabled.status_code == 200


def test_rule_decision_mode_changes_live_detection(client):
    rule = next(
        item for item in client.get("/api/rules").json() if item["code"] == "CUSTOMER_DATA"
    )
    assert rule["decisionMode"] == "observe"

    observed = client.post(
        "/api/scan",
        json={
            "toolType": "Codex",
            "userId": "u-observe",
            "requestId": "api-r-observe",
            "destinationType": "T1",
            "content": "本文介绍客户资料和生产数据的检测能力。",
        },
    )
    assert observed.status_code == 200
    assert observed.json()["action"] == "allow"
    assert all(
        item["affectsDecision"] is False
        for item in observed.json()["matches"]
        if item["ruleCode"] == "CUSTOMER_DATA"
    )

    payload = {
        key: value
        for key, value in rule.items()
        if key
        in {
            "code",
            "name",
            "description",
            "category",
            "detectorType",
            "pattern",
            "replacement",
            "dataLevel",
            "severity",
            "defaultAction",
            "decisionMode",
            "confidence",
            "enabled",
            "priority",
        }
    }
    payload["decisionMode"] = "enforce"
    payload["expectedVersion"] = rule["version"]
    updated = client.put(f"/api/rules/{rule['id']}", json=payload)
    assert updated.status_code == 200

    enforced = client.post(
        "/api/scan",
        json={
            "toolType": "Codex",
            "userId": "u-enforce",
            "requestId": "api-r-enforce",
            "destinationType": "T1",
            "content": "本文介绍客户资料和生产数据的检测能力。",
        },
    )
    assert enforced.status_code == 200
    assert enforced.json()["action"] == "block"

    payload["decisionMode"] = "observe"
    payload["expectedVersion"] = updated.json()["version"]
    restored = client.put(f"/api/rules/{rule['id']}", json=payload)
    assert restored.status_code == 200


def test_text_file_upload_is_scanned(client):
    response = client.post(
        "/api/scan/file",
        data={
            "tool_type": "Codex",
            "user_id": "u-file",
            "department": "硬件研发部",
            "destination_type": "T1",
            "operation_type": "file_upload",
        },
        files={
            "file": (
                "secrets.env",
                b"DB_PASSWORD=RealPassw0rd!\nOPENAI_API_KEY=sk-test-1234567890abcdef",
                "text/plain",
            )
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["action"] == "block_and_alert"
    assert payload["file"]["parser"] == "text"
    assert payload["file"]["fileName"] == "secrets.env"
    assert "RealPassw0rd!" not in payload["processedContent"]


def test_unparseable_image_upload_fails_closed(client):
    response = client.post(
        "/api/scan/file",
        data={"destination_type": "T2"},
        files={"file": ("screenshot.png", b"\x89PNG\r\n\x1a\nnot-a-real-image", "image/png")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["scanComplete"] is False
    assert payload["action"] == "block"


def test_rule_catalog_contains_complete_system_baseline(client):
    response = client.get("/api/rules")

    assert response.status_code == 200
    rules = response.json()
    assert len(rules) == 28
    assert all(rule["isSystem"] for rule in rules)
    assert {
        "BEARER_TOKEN",
        "BULK_CUSTOMER_DATA",
        "EMPLOYEE_COMPENSATION",
        "FINANCIAL_METRIC",
        "INTERNAL_DOMAIN",
        "PRIVATE_KEY",
        "ACCESS_TOKEN",
        "CN_ID_CARD",
        "UNPATCHED_VULNERABILITY",
        "HARDWARE_DESIGN",
        "SOURCE_CODE_CONTEXT",
    }.issubset({rule["code"] for rule in rules})


def test_invalid_regex_rule_is_rejected(client):
    response = client.post(
        "/api/rules",
        json={
            "code": "INVALID_REGEX_TEST",
            "name": "无效正则测试",
            "description": "测试规则校验",
            "category": "business_confidential",
            "detectorType": "regex",
            "pattern": "(unclosed",
            "replacement": "[已脱敏]",
            "dataLevel": "L3",
            "severity": "high",
            "defaultAction": "redact",
            "confidence": 80,
            "enabled": True,
            "priority": 900,
        },
    )

    assert response.status_code == 422


def test_system_rule_cannot_be_deleted(client):
    rule = next(
        item for item in client.get("/api/rules").json() if item["code"] == "PRIVATE_KEY"
    )

    response = client.delete(f"/api/rules/{rule['id']}")

    assert response.status_code == 409


def test_scan_event_does_not_persist_message_body(client, db):
    marker = "NeverPersistThisSecretValue"
    response = client.post(
        "/api/scan",
        json={
            "toolType": "Codex",
            "userId": "privacy-test",
            "requestId": "privacy-event-001",
            "destinationType": "T1",
            "content": f"password={marker}",
        },
    )
    assert response.status_code == 200

    event = db.scalar(
        select(ScanEventModel)
        .where(ScanEventModel.request_id == "privacy-event-001")
        .order_by(desc(ScanEventModel.created_at))
    )
    assert event is not None
    assert event.redacted_preview == ""
    assert len(event.content_sha256) == 64
    assert marker not in str(event.metadata_json)


def test_oversized_upload_is_rejected(client):
    response = client.post(
        "/api/scan/file",
        files={"file": ("too-large.txt", b"x" * (5 * 1024 * 1024 + 1), "text/plain")},
    )

    assert response.status_code == 413

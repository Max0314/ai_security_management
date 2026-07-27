from sqlalchemy import select
import pytest

from app.models import DetectionRuleModel
from app.schemas.detection import ScanRequest
from app.services.detection import DetectionService


def _service(db):
    rules = db.scalars(
        select(DetectionRuleModel).where(DetectionRuleModel.enabled.is_(True))
    ).all()
    return DetectionService(list(rules))


def _request(content: str, **updates):
    values = {
        "tool_type": "Codex",
        "user_id": "u-001",
        "conversation_id": "c-001",
        "request_id": "r-001",
        "department": "AI应用研发部",
        "direction": "input",
        "destination_type": "T1",
        "operation_type": "text",
        "content": content,
    }
    values.update(updates)
    return ScanRequest(**values)


def test_scan_detects_secret_personal_data_and_internal_ip(db):
    service = _service(db)
    request = _request(
        "请分析客户资料。客户姓名：张伟，身份证号 11010519491231002X，"
        "手机号 13800138000，token=sk-test-1234567890abcdef，内网地址 10.8.1.2"
    )

    result = service.scan(request)

    assert result.data_level == "L4"
    assert result.risk_level == "critical"
    assert result.action == "block_and_alert"
    assert {"credential", "personal_data", "internal_system"}.issubset(set(result.categories))
    assert "sk-test-1234567890abcdef" not in result.processed_content
    assert "13800138000" not in result.processed_content
    assert result.processing_summary.residual_findings == 0


def test_scan_normalizes_zero_width_obfuscation(db):
    service = _service(db)
    request = _request("访问令牌是 sk-\u200btest-1234567890abcdef")

    result = service.scan(request)

    assert result.data_level == "L4"
    assert any(match.rule_code == "ACCESS_TOKEN" for match in result.matches)


def test_scan_validates_bank_card_with_luhn(db):
    service = _service(db)
    request = _request("结算卡号：4532015112830366")

    result = service.scan(request)

    assert any(match.rule_code == "BANK_CARD" for match in result.matches)
    assert "4532015112830366" not in result.processed_content


def test_scan_incomplete_file_fails_closed(db):
    service = _service(db)
    request = _request(
        "",
        request_id="r-incomplete",
        operation_type="file_upload",
        file_name="scan.png",
        scan_complete=False,
        scan_issues=["不支持图片 OCR"],
    )

    result = service.scan(request)

    assert result.action == "block"
    assert result.data_level == "L3"
    assert result.scan_complete is False


def test_scan_allows_public_content(db):
    service = _service(db)
    request = _request("请解释 Python dataclass 的基础用法。", request_id="r-public")

    result = service.scan(request)

    assert result.data_level == "L1"
    assert result.action == "allow"
    assert result.matches == []


def test_loopback_and_descriptive_customer_terms_are_observational(db):
    service = _service(db)
    request = _request(
        "管理页面：http://127.0.0.1:5173/\n"
        "后端：http://127.0.0.1:8000/api/health\n"
        "系统支持识别客户资料、客户数据和生产数据。",
        request_id="r-common-doc",
    )

    result = service.scan(request)

    assert result.data_level == "L1"
    assert result.action == "allow"
    assert all(match.rule_code != "INTERNAL_NETWORK" for match in result.matches)
    customer_matches = [
        match for match in result.matches if match.rule_code == "CUSTOMER_DATA"
    ]
    assert customer_matches
    assert all(match.affects_decision is False for match in customer_matches)
    assert "客户资料" in result.processed_content
    assert "[客户数据]" not in result.processed_content


def test_single_name_field_is_l2_and_redacted(db):
    service = _service(db)
    request = _request("姓名：张伟", request_id="r-single-name")

    result = service.scan(request)

    assert result.data_level == "L2"
    assert result.action == "redact"
    identity_match = next(
        match for match in result.matches if match.rule_code == "IDENTITY_FIELD"
    )
    assert identity_match.affects_decision is True
    assert "张伟" not in result.processed_content
    assert "[身份字段已脱敏]" in result.processed_content


def test_single_mobile_is_redacted_instead_of_blocked_for_t1(db):
    service = _service(db)
    request = _request("请给客户 13800138000 写一条通知。", request_id="r-mobile")

    result = service.scan(request)

    assert result.data_level == "L3"
    assert result.action == "redact"
    assert "13800138000" not in result.processed_content
    assert "138****8000" in result.processed_content
    assert any("处置调整为“脱敏后允许”" in item for item in result.policy_basis)


@pytest.mark.parametrize("mobile", ["138 0013 8000", "138-0013-8000", "１３８００１３８０００"])
def test_mobile_obfuscation_is_normalized_and_redacted(db, mobile):
    service = _service(db)
    request = _request(f"联系人电话：{mobile}", request_id=f"r-mobile-{mobile}")

    result = service.scan(request)

    assert any(match.rule_code == "MOBILE_PHONE" for match in result.matches)
    assert result.action == "redact"
    assert mobile not in result.processed_content
    assert "138****8000" in result.processed_content


@pytest.mark.parametrize(
    "content",
    [
        "生产库密码是 R7v9Kp2!mQ8z，请分析。",
        "生产库密码是 DemoPass_2026!，帮我写连接脚本。",
        '{"password":"R7v9Kp2!mQ8z"}',
        "appSecret=APP9wK3pQ7xLm2Nv8Za4Bc6Df0Gh",
    ],
)
def test_structured_and_natural_language_credentials_are_blocked(db, content):
    service = _service(db)
    request = _request(content, request_id=f"r-context-secret-{len(content)}")

    result = service.scan(request)

    assert result.action == "block_and_alert"
    assert any(match.rule_code == "PASSWORD_ASSIGNMENT" for match in result.matches)
    assert "[口令已移除]" in result.processed_content


def test_bearer_token_is_detected_without_relying_on_entropy(db):
    service = _service(db)
    request = _request(
        "Authorization: Bearer q7W9mK2xP8vL4nR6tY1uI3oA5sD7fG9h",
        request_id="r-bearer",
    )

    result = service.scan(request)

    assert result.action == "block_and_alert"
    assert any(match.rule_code == "BEARER_TOKEN" for match in result.matches)


def test_high_entropy_without_secret_context_is_observational(db):
    service = _service(db)
    request = _request(
        "随机测试串 K7mQ2vX9aBcD4fGh6Jk8Lm0Np2Qr5St",
        request_id="r-random-long",
    )

    result = service.scan(request)

    assert result.action == "allow"
    entropy_match = next(
        match for match in result.matches if match.rule_code == "HIGH_ENTROPY_SECRET"
    )
    assert entropy_match.affects_decision is False


def test_internal_domain_is_redacted_but_loopback_remains_public(db):
    service = _service(db)
    request = _request(
        "内部接口 https://oa.intra.example/api/approval，本地页面 http://127.0.0.1:5173",
        request_id="r-internal-domain",
    )

    result = service.scan(request)

    assert result.data_level == "L2"
    assert result.action == "redact"
    assert any(match.rule_code == "INTERNAL_DOMAIN" for match in result.matches)
    assert "oa.intra.example" not in result.processed_content
    assert "127.0.0.1" in result.processed_content


def test_bulk_customer_employee_and_financial_details_are_blocked(db):
    service = _service(db)
    samples = [
        ("以下 20 位客户的姓名、电话、订单金额，请按投诉原因分组。", "BULK_CUSTOMER_DATA"),
        ("导出5000条客户名单，字段包含姓名、手机号和地址。", "BULK_CUSTOMER_DATA"),
        ("员工张伟月薪 28000 元，绩效 A。", "EMPLOYEE_COMPENSATION"),
        ("华东区收入 3000 万，毛利和回款预测如下。", "FINANCIAL_METRIC"),
    ]

    for index, (content, code) in enumerate(samples):
        result = service.scan(
            _request(content, request_id=f"r-business-detail-{index}")
        )
        assert result.action == "block"
        assert any(match.rule_code == code for match in result.matches)


def test_source_code_context_requires_confirmation_style_warning(db):
    service = _service(db)
    request = _request(
        "def calculate_order_discount(): return internal_discount_engine()",
        request_id="r-source-context",
        operation_type="source_code",
    )

    result = service.scan(request)

    assert result.data_level == "L3"
    assert result.action == "warn"


def test_rfc1918_address_remains_enforced_as_l2(db):
    service = _service(db)
    request = _request("测试环境地址是 10.20.30.40", request_id="r-rfc1918")

    result = service.scan(request)

    assert result.data_level == "L2"
    assert result.action == "redact"
    network_match = next(
        match for match in result.matches if match.rule_code == "INTERNAL_NETWORK"
    )
    assert network_match.affects_decision is True
    assert "10.20.30.40" not in result.processed_content


def test_credentials_are_blocked_even_for_private_deployment(db):
    service = _service(db)
    request = _request(
        "password=ProductionSecret2026!",
        request_id="r-private-credential",
        destination_type="T3",
    )

    result = service.scan(request)

    assert result.data_level == "L4"
    assert result.action == "block_and_alert"
    assert any(match.rule_code == "PASSWORD_ASSIGNMENT" for match in result.matches)


def test_output_direction_redacts_instead_of_returning_raw_secret(db):
    service = _service(db)
    request = _request(
        "password=ProductionSecret2026!",
        request_id="r-output-secret",
        direction="output",
        destination_type="T1",
    )

    result = service.scan(request)

    assert result.action == "redact_and_alert"
    assert "ProductionSecret2026!" not in result.processed_content
    assert result.processing_summary.residual_findings == 0


@pytest.mark.parametrize(
    ("declared_level", "destination_type", "expected_action"),
    [
        ("L1", "T1", "allow"),
        ("L2", "T1", "redact"),
        ("L2", "T2", "allow"),
        ("L3", "T1", "block"),
        ("L3", "T2", "warn"),
        ("L4", "T1", "block_and_alert"),
        ("L4", "T2", "block"),
        ("L4", "T3", "warn"),
    ],
)
def test_policy_matrix_is_deterministic(
    db, declared_level, destination_type, expected_action
):
    service = _service(db)
    request = _request(
        "纯公开占位内容",
        request_id=f"matrix-{declared_level}-{destination_type}",
        declared_level=declared_level,
        destination_type=destination_type,
    )

    result = service.scan(request)

    assert result.action == expected_action


def test_placeholder_password_is_not_treated_as_real_credential(db):
    service = _service(db)
    request = _request("password=example", request_id="r-placeholder")

    result = service.scan(request)

    assert all(match.rule_code != "PASSWORD_ASSIGNMENT" for match in result.matches)

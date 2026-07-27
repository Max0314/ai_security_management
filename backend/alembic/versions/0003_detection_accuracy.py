"""Improve deterministic detection accuracy and reduce false positives.

Revision ID: 0003_detection_accuracy
Revises: 0002_rule_decision_mode
Create Date: 2026-07-27
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "0003_detection_accuracy"
down_revision: str | None = "0002_rule_decision_mode"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


PASSWORD_PATTERN = (
    r"(?i)[\"']?(?:password|passwd|pwd|client[_-]?secret|api[_-]?secret|"
    r"app[_-]?secret|secret[_-]?access[_-]?key|access[_-]?token|api\s*key|"
    r"密码|口令|密钥)[\"']?\s*(?:[=:：]|是|为)\s*[\"']?"
    r"(?!example|sample|placeholder|x{3,}|\*{3,}|\$\{)"
    r"[^\s,\"';}]{6,}"
)
IDENTITY_PATTERN = (
    r"(?:客户|用户|员工)?(?:姓名|名称|联系人|住址|详细地址|家庭地址)"
    r"\s*(?:[:：]|是|为)\s*[^\n,，;；。]{2,80}"
)


def upgrade() -> None:
    connection = op.get_bind()
    connection.execute(
        sa.text(
            """
            UPDATE detection_rules
            SET description = :description,
                pattern = :pattern,
                version = version + 1
            WHERE code = 'PASSWORD_ASSIGNMENT' AND is_system = true
            """
        ),
        {
            "description": "通过字段、结构化键名或自然语言上下文识别口令、密钥和 Secret 赋值。",
            "pattern": PASSWORD_PATTERN,
        },
    )
    connection.execute(
        sa.text(
            """
            UPDATE detection_rules
            SET description = :description,
                pattern = :pattern,
                data_level = 'L2',
                severity = 'medium',
                decision_mode = 'enforce',
                version = version + 1
            WHERE code = 'IDENTITY_FIELD' AND is_system = true
            """
        ),
        {
            "description": "通过客户、用户、员工、联系人等字段上下文识别姓名和详细地址，并按 L2 脱敏。",
            "pattern": IDENTITY_PATTERN,
        },
    )
    connection.execute(
        sa.text(
            """
            UPDATE detection_rules
            SET description = :description,
                decision_mode = 'observe',
                version = version + 1
            WHERE code = 'HIGH_ENTROPY_SECRET' AND is_system = true
            """
        ),
        {
            "description": "发现高随机度长字符串；单独命中仅观察，需结合字段或协议上下文才参与阻断。",
        },
    )


def downgrade() -> None:
    connection = op.get_bind()
    connection.execute(
        sa.text(
            """
            UPDATE detection_rules
            SET description = '通过字段上下文识别 password、passwd、pwd、密码、口令等赋值。',
                pattern = :pattern,
                version = version + 1
            WHERE code = 'PASSWORD_ASSIGNMENT' AND is_system = true
            """
        ),
        {
            "pattern": (
                r"(?i)(?:password|passwd|pwd|client_secret|api_secret|密码|口令)"
                r"\s*[=:：]\s*[\"']?"
                r"(?!example|sample|test|demo|placeholder|x{3,}|\*{3,}|\$\{)"
                r"[^\s,\"';]{6,}"
            ),
        },
    )
    connection.execute(
        sa.text(
            """
            UPDATE detection_rules
            SET description = '通过客户、用户、员工等字段上下文识别姓名和详细地址。',
                pattern = :pattern,
                data_level = 'L3',
                severity = 'high',
                decision_mode = 'observe',
                version = version + 1
            WHERE code = 'IDENTITY_FIELD' AND is_system = true
            """
        ),
        {
            "pattern": (
                r"(?:客户|用户|员工)?(?:姓名|名称|住址|详细地址|家庭地址)"
                r"\s*[:：]\s*[^\n,，;；]{2,80}"
            ),
        },
    )
    connection.execute(
        sa.text(
            """
            UPDATE detection_rules
            SET description = '发现高随机度长字符串；单独命中时置信度较低，用于补充未知令牌格式。',
                decision_mode = 'enforce',
                version = version + 1
            WHERE code = 'HIGH_ENTROPY_SECRET' AND is_system = true
            """
        )
    )

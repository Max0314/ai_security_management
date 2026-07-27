"""Allow rules to observe matches without affecting the final decision.

Revision ID: 0002_rule_decision_mode
Revises: 0001_initial
Create Date: 2026-07-27
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "0002_rule_decision_mode"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "detection_rules",
        sa.Column(
            "decision_mode",
            sa.String(length=16),
            nullable=False,
            server_default="enforce",
        ),
    )
    op.execute(
        sa.text(
            """
            UPDATE detection_rules
            SET decision_mode = 'observe'
            WHERE code IN ('IDENTITY_FIELD', 'CUSTOMER_DATA')
            """
        )
    )


def downgrade() -> None:
    op.drop_column("detection_rules", "decision_mode")

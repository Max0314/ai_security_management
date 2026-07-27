"""Create deterministic detection rules and privacy-safe scan events.

Revision ID: 0001_initial
Revises:
Create Date: 2026-07-27
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "detection_rules",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("code", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("category", sa.String(length=80), nullable=False),
        sa.Column("detector_type", sa.String(length=32), nullable=False),
        sa.Column("pattern", sa.Text(), nullable=False),
        sa.Column("replacement", sa.String(length=160), nullable=False),
        sa.Column("data_level", sa.String(length=2), nullable=False),
        sa.Column("severity", sa.String(length=16), nullable=False),
        sa.Column("default_action", sa.String(length=32), nullable=False),
        sa.Column("confidence", sa.Integer(), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("priority", sa.Integer(), nullable=False),
        sa.Column("hit_count", sa.Integer(), nullable=False),
        sa.Column("is_system", sa.Boolean(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_detection_rules_category", "detection_rules", ["category"])
    op.create_index("ix_detection_rules_code", "detection_rules", ["code"], unique=True)
    op.create_index("ix_detection_rules_data_level", "detection_rules", ["data_level"])
    op.create_index("ix_detection_rules_detector_type", "detection_rules", ["detector_type"])
    op.create_index("ix_detection_rules_enabled", "detection_rules", ["enabled"])
    op.create_index(
        "ix_detection_rules_enabled_priority",
        "detection_rules",
        ["enabled", "priority"],
    )
    op.create_index("ix_detection_rules_priority", "detection_rules", ["priority"])
    op.create_index("ix_detection_rules_severity", "detection_rules", ["severity"])

    op.create_table(
        "scan_events",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("request_id", sa.String(length=120), nullable=False),
        sa.Column("user_id", sa.String(length=120), nullable=False),
        sa.Column("department", sa.String(length=120), nullable=False),
        sa.Column("tool_type", sa.String(length=80), nullable=False),
        sa.Column("direction", sa.String(length=16), nullable=False),
        sa.Column("destination_type", sa.String(length=8), nullable=False),
        sa.Column("operation_type", sa.String(length=40), nullable=False),
        sa.Column("declared_level", sa.String(length=2), nullable=True),
        sa.Column("detected_level", sa.String(length=2), nullable=False),
        sa.Column("risk_level", sa.String(length=16), nullable=False),
        sa.Column("action", sa.String(length=32), nullable=False),
        sa.Column("categories", sa.JSON(), nullable=False),
        sa.Column("finding_count", sa.Integer(), nullable=False),
        sa.Column("content_sha256", sa.String(length=64), nullable=False),
        sa.Column("redacted_preview", sa.Text(), nullable=False),
        sa.Column("scan_complete", sa.Boolean(), nullable=False),
        sa.Column("file_name", sa.String(length=255), nullable=True),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_scan_events_action", "scan_events", ["action"])
    op.create_index("ix_scan_events_content_sha256", "scan_events", ["content_sha256"])
    op.create_index("ix_scan_events_created_at", "scan_events", ["created_at"])
    op.create_index("ix_scan_events_department", "scan_events", ["department"])
    op.create_index("ix_scan_events_destination_type", "scan_events", ["destination_type"])
    op.create_index("ix_scan_events_detected_level", "scan_events", ["detected_level"])
    op.create_index("ix_scan_events_direction", "scan_events", ["direction"])
    op.create_index("ix_scan_events_operation_type", "scan_events", ["operation_type"])
    op.create_index("ix_scan_events_request_id", "scan_events", ["request_id"], unique=True)
    op.create_index("ix_scan_events_risk_created_at", "scan_events", ["risk_level", "created_at"])
    op.create_index("ix_scan_events_risk_level", "scan_events", ["risk_level"])
    op.create_index("ix_scan_events_scan_complete", "scan_events", ["scan_complete"])
    op.create_index("ix_scan_events_tool_type", "scan_events", ["tool_type"])
    op.create_index("ix_scan_events_user_created_at", "scan_events", ["user_id", "created_at"])
    op.create_index("ix_scan_events_user_id", "scan_events", ["user_id"])


def downgrade() -> None:
    op.drop_table("scan_events")
    op.drop_table("detection_rules")

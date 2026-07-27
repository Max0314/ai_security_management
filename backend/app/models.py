from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, Index, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class DetectionRuleModel(Base):
    __tablename__ = "detection_rules"
    __table_args__ = (
        Index("ix_detection_rules_enabled_priority", "enabled", "priority"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    code: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(160))
    description: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[str] = mapped_column(String(80), index=True)
    detector_type: Mapped[str] = mapped_column(String(32), index=True)
    pattern: Mapped[str] = mapped_column(Text, default="")
    replacement: Mapped[str] = mapped_column(String(160), default="[敏感信息已移除]")
    data_level: Mapped[str] = mapped_column(String(2), index=True)
    severity: Mapped[str] = mapped_column(String(16), index=True)
    default_action: Mapped[str] = mapped_column(String(32))
    decision_mode: Mapped[str] = mapped_column(String(16), default="enforce")
    confidence: Mapped[int] = mapped_column(Integer, default=90)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    priority: Mapped[int] = mapped_column(Integer, default=100, index=True)
    hit_count: Mapped[int] = mapped_column(Integer, default=0)
    is_system: Mapped[bool] = mapped_column(Boolean, default=False)
    version: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)


class ScanEventModel(Base):
    __tablename__ = "scan_events"
    __table_args__ = (
        Index("ix_scan_events_risk_created_at", "risk_level", "created_at"),
        Index("ix_scan_events_user_created_at", "user_id", "created_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    request_id: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    user_id: Mapped[str] = mapped_column(String(120), index=True)
    department: Mapped[str] = mapped_column(String(120), index=True)
    tool_type: Mapped[str] = mapped_column(String(80), index=True)
    direction: Mapped[str] = mapped_column(String(16), index=True)
    destination_type: Mapped[str] = mapped_column(String(8), index=True)
    operation_type: Mapped[str] = mapped_column(String(40), index=True)
    declared_level: Mapped[str | None] = mapped_column(String(2), nullable=True)
    detected_level: Mapped[str] = mapped_column(String(2), index=True)
    risk_level: Mapped[str] = mapped_column(String(16), index=True)
    action: Mapped[str] = mapped_column(String(32), index=True)
    categories: Mapped[list[str]] = mapped_column(JSON, default=list)
    finding_count: Mapped[int] = mapped_column(Integer, default=0)
    content_sha256: Mapped[str] = mapped_column(String(64), index=True)
    redacted_preview: Mapped[str] = mapped_column(Text, default="")
    scan_complete: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)

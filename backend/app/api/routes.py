from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

import regex
from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import DetectionRuleModel, ScanEventModel
from app.schemas.dashboard import DashboardSummary
from app.schemas.detection import (
    PolicyMatrixRow,
    RuleCreate,
    RuleRead,
    RuleToggle,
    RuleUpdate,
    ScanRequest,
    ScanResult,
)
from app.schemas.records import ConversationRecord, PluginInstall, RiskEvent
from app.services.detection import DetectionService
from app.services.file_inspection import FileInspector
from app.services.mock_data import conversations, dashboard_summary, plugin_installs
from app.services.policy import DATA_LEVELS, POLICY_MATRIX


router = APIRouter()
file_inspector = FileInspector()
VALID_VALIDATORS = {"cn_id", "bank_card", "cn_mobile", "email", "private_ipv4"}
VALID_METADATA = {"sensitive_filename", "source_code", "hardware_file"}


@router.get("/health")
def health(db: Session = Depends(get_db)) -> dict[str, str | int]:
    rule_count = db.scalar(select(func.count()).select_from(DetectionRuleModel)) or 0
    return {"status": "ok", "database": "ok", "rules": rule_count}


@router.get("/dashboard/summary", response_model=DashboardSummary)
def get_dashboard_summary() -> DashboardSummary:
    return dashboard_summary()


@router.post("/scan", response_model=ScanResult)
def scan_input(payload: ScanRequest, db: Session = Depends(get_db)) -> ScanResult:
    return _scan_and_persist(payload, db)


@router.post("/scan/file", response_model=ScanResult)
async def scan_file(
    file: UploadFile = File(...),
    tool_type: str = Form("Codex"),
    user_id: str = Form("preview-user"),
    department: str = Form("研发中心"),
    direction: str = Form("input"),
    destination_type: str = Form("T1"),
    operation_type: str = Form("file_upload"),
    declared_level: str = Form(""),
    approved_exception: bool = Form(False),
    db: Session = Depends(get_db),
) -> ScanResult:
    file_name = file.filename or "unnamed"
    raw = await file.read()
    try:
        inspection = file_inspector.inspect(file_name, file.content_type or "", raw)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_413_CONTENT_TOO_LARGE, detail=str(exc)) from exc

    request = ScanRequest(
        tool_type=tool_type,
        user_id=user_id,
        conversation_id=f"file-{uuid4()}",
        request_id=f"file-{uuid4()}",
        department=department,
        direction=direction,
        destination_type=destination_type,
        operation_type=operation_type,
        declared_level=declared_level or None,
        approved_exception=approved_exception,
        content=inspection.content,
        file_name=inspection.metadata.file_name,
        scan_complete=inspection.complete,
        scan_issues=inspection.issues,
    )
    return _scan_and_persist(request, db, file_metadata=inspection.metadata)


@router.get("/rules", response_model=list[RuleRead])
def list_rules(db: Session = Depends(get_db)) -> list[RuleRead]:
    rows = db.scalars(
        select(DetectionRuleModel).order_by(DetectionRuleModel.priority, DetectionRuleModel.code)
    ).all()
    return [_rule_read(row) for row in rows]


@router.post("/rules", response_model=RuleRead, status_code=status.HTTP_201_CREATED)
def create_rule(payload: RuleCreate, db: Session = Depends(get_db)) -> RuleRead:
    _validate_rule(payload)
    if db.scalar(select(DetectionRuleModel).where(DetectionRuleModel.code == payload.code)):
        raise HTTPException(status_code=409, detail="规则编码已存在")
    row = DetectionRuleModel(**payload.model_dump(), is_system=False)
    db.add(row)
    db.commit()
    db.refresh(row)
    return _rule_read(row)


@router.put("/rules/{rule_id}", response_model=RuleRead)
def update_rule(rule_id: str, payload: RuleUpdate, db: Session = Depends(get_db)) -> RuleRead:
    _validate_rule(payload)
    row = db.get(DetectionRuleModel, rule_id)
    if not row:
        raise HTTPException(status_code=404, detail="规则不存在")
    if payload.expected_version and payload.expected_version != row.version:
        raise HTTPException(status_code=409, detail="规则已被其他用户修改，请刷新后重试")
    duplicate = db.scalar(
        select(DetectionRuleModel).where(
            DetectionRuleModel.code == payload.code,
            DetectionRuleModel.id != rule_id,
        )
    )
    if duplicate:
        raise HTTPException(status_code=409, detail="规则编码已存在")
    values = payload.model_dump(exclude={"expected_version"})
    for key, value in values.items():
        setattr(row, key, value)
    row.version += 1
    row.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(row)
    return _rule_read(row)


@router.patch("/rules/{rule_id}/enabled", response_model=RuleRead)
def toggle_rule(rule_id: str, payload: RuleToggle, db: Session = Depends(get_db)) -> RuleRead:
    row = db.get(DetectionRuleModel, rule_id)
    if not row:
        raise HTTPException(status_code=404, detail="规则不存在")
    if payload.expected_version and payload.expected_version != row.version:
        raise HTTPException(status_code=409, detail="规则已被其他用户修改，请刷新后重试")
    row.enabled = payload.enabled
    row.version += 1
    row.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(row)
    return _rule_read(row)


@router.delete("/rules/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rule(rule_id: str, db: Session = Depends(get_db)) -> Response:
    row = db.get(DetectionRuleModel, rule_id)
    if not row:
        raise HTTPException(status_code=404, detail="规则不存在")
    if row.is_system:
        raise HTTPException(status_code=409, detail="系统规则不可删除，可选择停用")
    db.delete(row)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/policy-matrix", response_model=list[PolicyMatrixRow])
def policy_matrix() -> list[PolicyMatrixRow]:
    return [
        PolicyMatrixRow(
            data_level=level,
            name=spec["name"],
            description=spec["description"],
            t1_action=POLICY_MATRIX[level]["T1"],
            t2_action=POLICY_MATRIX[level]["T2"],
            t3_action=POLICY_MATRIX[level]["T3"],
            examples=spec["examples"],
        )
        for level, spec in DATA_LEVELS.items()
    ]


@router.get("/plugins", response_model=list[PluginInstall])
def list_plugins() -> list[PluginInstall]:
    return plugin_installs()


@router.get("/risk-events", response_model=list[RiskEvent])
def list_risk_events(db: Session = Depends(get_db)) -> list[RiskEvent]:
    rows = db.scalars(
        select(ScanEventModel)
        .where(ScanEventModel.risk_level.in_(["medium", "high", "critical"]))
        .order_by(desc(ScanEventModel.created_at))
        .limit(100)
    ).all()
    return [
        RiskEvent(
            id=row.id,
            employee_name=row.user_id,
            department=row.department,
            tool_type=row.tool_type,
            risk_level=row.risk_level,
            category=(row.categories or ["general"])[0],
            action=row.action,
            created_at=row.created_at.astimezone().strftime("%Y-%m-%d %H:%M"),
        )
        for row in rows
    ]


@router.get("/audit/conversations", response_model=list[ConversationRecord])
def list_conversations() -> list[ConversationRecord]:
    return conversations()


def _active_rules(db: Session) -> list[DetectionRuleModel]:
    return list(
        db.scalars(
            select(DetectionRuleModel)
            .where(DetectionRuleModel.enabled.is_(True))
            .order_by(DetectionRuleModel.priority)
        ).all()
    )


def _scan_and_persist(
    payload: ScanRequest,
    db: Session,
    *,
    file_metadata=None,
) -> ScanResult:
    rules = _active_rules(db)
    result = DetectionService(rules).scan(payload, file_metadata=file_metadata)

    hit_codes = {match.rule_code for match in result.matches}
    if hit_codes:
        hit_rows = db.scalars(
            select(DetectionRuleModel).where(DetectionRuleModel.code.in_(hit_codes))
        ).all()
        for row in hit_rows:
            row.hit_count += 1

    event = ScanEventModel(
        request_id=payload.request_id,
        user_id=payload.user_id,
        department=payload.department,
        tool_type=payload.tool_type,
        direction=payload.direction,
        destination_type=payload.destination_type,
        operation_type=payload.operation_type,
        declared_level=payload.declared_level,
        detected_level=result.data_level,
        risk_level=result.risk_level,
        action=result.action,
        categories=result.categories,
        finding_count=len(result.matches),
        content_sha256=result.structured_output["contentFingerprint"],
        # Do not persist message bodies, even after deterministic redaction: a future
        # rule improvement could reveal that an earlier scan missed sensitive content.
        redacted_preview="",
        scan_complete=result.scan_complete,
        file_name=payload.file_name,
        metadata_json={
            "conversationId": payload.conversation_id,
            "scanIssues": payload.scan_issues,
            "policyBasis": result.policy_basis,
        },
    )
    db.add(event)
    try:
        db.commit()
    except Exception:
        db.rollback()
        existing = db.scalar(
            select(ScanEventModel).where(ScanEventModel.request_id == payload.request_id)
        )
        if not existing:
            raise
    return result


def _rule_read(row: DetectionRuleModel) -> RuleRead:
    return RuleRead(
        id=row.id,
        code=row.code,
        name=row.name,
        description=row.description,
        category=row.category,
        detector_type=row.detector_type,
        pattern=row.pattern,
        replacement=row.replacement,
        data_level=row.data_level,
        severity=row.severity,
        default_action=row.default_action,
        decision_mode=row.decision_mode,
        confidence=row.confidence,
        enabled=row.enabled,
        priority=row.priority,
        hit_count=row.hit_count,
        is_system=row.is_system,
        version=row.version,
        created_at=row.created_at.isoformat(),
        updated_at=row.updated_at.isoformat(),
    )


def _validate_rule(payload: RuleCreate | RuleUpdate) -> None:
    if payload.detector_type == "regex":
        try:
            regex.compile(payload.pattern)
        except regex.error as exc:
            raise HTTPException(status_code=422, detail=f"正则表达式无效：{exc}") from exc
    elif payload.detector_type == "keywords":
        if not any(item.strip() for item in payload.pattern.splitlines()):
            raise HTTPException(status_code=422, detail="关键词规则至少需要一个关键词")
    elif payload.detector_type == "validator" and payload.pattern not in VALID_VALIDATORS:
        raise HTTPException(status_code=422, detail="未知内置校验器")
    elif payload.detector_type == "metadata" and payload.pattern not in VALID_METADATA:
        raise HTTPException(status_code=422, detail="未知元数据检测器")

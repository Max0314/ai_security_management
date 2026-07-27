from __future__ import annotations

import hashlib
import html
import ipaddress
import math
import re as stdlib_re
import unicodedata
from dataclasses import dataclass
from pathlib import PurePath
from urllib.parse import unquote

import regex

from app.core.config import get_settings
from app.models import DetectionRuleModel
from app.schemas.detection import (
    FileScanMetadata,
    ProcessingSummary,
    RuleMatch,
    ScanRequest,
    ScanResult,
)
from app.services.policy import DATA_LEVELS, POLICY_MATRIX


LEVEL_SCORE = {"L1": 1, "L2": 2, "L3": 3, "L4": 4}
ACTION_SCORE = {
    "allow": 0,
    "warn": 1,
    "redact": 2,
    "redact_and_alert": 3,
    "block": 4,
    "block_and_alert": 5,
}
ACTION_LABELS = {
    "allow": "允许",
    "warn": "允许并提示",
    "redact": "脱敏后允许",
    "redact_and_alert": "脱敏并预警",
    "block": "阻断",
    "block_and_alert": "阻断并预警",
}
SEVERITY_BY_LEVEL = {"L1": "low", "L2": "medium", "L3": "high", "L4": "critical"}
CODE_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".go",
    ".rs",
    ".c",
    ".cc",
    ".cpp",
    ".h",
    ".hpp",
    ".cs",
    ".php",
    ".rb",
    ".swift",
    ".kt",
    ".kts",
    ".sql",
    ".vue",
}
HARDWARE_EXTENSIONS = {
    ".sch",
    ".brd",
    ".pcb",
    ".kicad_sch",
    ".kicad_pcb",
    ".dsn",
    ".gbr",
    ".gerber",
    ".bom",
    ".step",
    ".stp",
}
SENSITIVE_FILENAMES = {
    ".env",
    ".env.local",
    ".env.production",
    "credentials.json",
    "service-account.json",
    "id_rsa",
    "id_ed25519",
    "secrets.yml",
    "secrets.yaml",
}
SENSITIVE_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".jks", ".keystore"}
PLACEHOLDER_HINTS = {
    "example",
    "sample",
    "placeholder",
    "replace_me",
    "changeme",
    "your_token",
    "your-key",
    "xxxxxxxx",
    "********",
}
RFC1918_NETWORKS = (
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
)


@dataclass(frozen=True)
class RuntimeRule:
    id: str
    code: str
    name: str
    description: str
    category: str
    detector_type: str
    pattern: str
    replacement: str
    data_level: str
    severity: str
    default_action: str
    decision_mode: str
    confidence: int
    priority: int

    @classmethod
    def from_model(cls, model: DetectionRuleModel) -> "RuntimeRule":
        return cls(
            id=model.id,
            code=model.code,
            name=model.name,
            description=model.description,
            category=model.category,
            detector_type=model.detector_type,
            pattern=model.pattern,
            replacement=model.replacement,
            data_level=model.data_level,
            severity=model.severity,
            default_action=model.default_action,
            decision_mode=model.decision_mode,
            confidence=model.confidence,
            priority=model.priority,
        )


@dataclass(frozen=True)
class RawFinding:
    rule: RuntimeRule
    start: int
    end: int
    raw: str
    rationale: str


class DetectionService:
    def __init__(self, rules: list[DetectionRuleModel | RuntimeRule]) -> None:
        self.rules = sorted(
            [
                rule if isinstance(rule, RuntimeRule) else RuntimeRule.from_model(rule)
                for rule in rules
            ],
            key=lambda item: item.priority,
        )
        self.timeout = get_settings().regex_timeout_seconds

    def scan(
        self,
        request: ScanRequest,
        *,
        file_metadata: FileScanMetadata | None = None,
    ) -> ScanResult:
        normalized = self._normalize(request.content)
        findings = self._deduplicate(self._collect_findings(normalized, request))
        decision_findings = self._decision_findings(findings)
        detected_level = self._detected_level(decision_findings, request)
        action, policy_basis = self._decision(
            detected_level,
            decision_findings,
            request,
            observed_findings=[item for item in findings if item.rule.decision_mode == "observe"],
        )
        processed, transformations = self._apply_replacements(normalized, decision_findings)
        residual_findings = self._residual_findings(processed, request)
        residual_level = self._detected_level(residual_findings, request, include_declared=False)
        matches = [self._to_match(item) for item in findings]
        categories = sorted({item.rule.category for item in findings}) or ["general"]
        suggestions = self._suggestions(action, decision_findings, request)
        scan_status = "完整" if request.scan_complete else "不完整"
        if request.scan_issues:
            scan_status += "：" + "；".join(request.scan_issues[:3])

        summary = ProcessingSummary(
            original_length=len(normalized),
            processed_length=len(processed),
            replacements=len(transformations),
            residual_findings=len(residual_findings),
            residual_data_level=residual_level,
            transformations=transformations,
        )
        structured_output = {
            "classification": {
                "dataLevel": detected_level,
                "dataLevelName": DATA_LEVELS[detected_level]["name"],
                "riskLevel": SEVERITY_BY_LEVEL[detected_level],
                "categories": categories,
            },
            "decision": {
                "action": action,
                "actionLabel": ACTION_LABELS[action],
                "destinationType": request.destination_type,
                "direction": request.direction,
                "scanComplete": request.scan_complete,
            },
            "evidence": [
                {
                    "ruleCode": match.rule_code,
                    "category": match.category,
                    "dataLevel": match.data_level,
                    "confidence": match.confidence,
                    "affectsDecision": match.affects_decision,
                    "excerpt": match.excerpt,
                }
                for match in matches
            ],
            "processing": summary.model_dump(by_alias=True),
            "contentFingerprint": hashlib.sha256(normalized.encode("utf-8")).hexdigest(),
        }
        return ScanResult(
            request_id=request.request_id,
            risk_level=SEVERITY_BY_LEVEL[detected_level],
            data_level=detected_level,
            data_level_name=DATA_LEVELS[detected_level]["name"],
            action=action,
            action_label=ACTION_LABELS[action],
            categories=categories,
            matches=matches,
            processed_content=processed,
            masked_content=processed,
            scan_complete=request.scan_complete,
            scan_status=scan_status,
            policy_basis=policy_basis,
            suggestions=suggestions,
            processing_summary=summary,
            structured_output=structured_output,
            file=file_metadata,
        )

    def _normalize(self, content: str) -> str:
        value = unicodedata.normalize("NFKC", content)
        value = value.replace("\u200b", "").replace("\u200c", "").replace("\u200d", "").replace("\ufeff", "")
        value = html.unescape(value)
        if stdlib_re.search(r"%[0-9A-Fa-f]{2}", value):
            value = unquote(value)
        return value.replace("\r\n", "\n").replace("\r", "\n")

    def _collect_findings(self, content: str, request: ScanRequest) -> list[RawFinding]:
        findings: list[RawFinding] = []
        for rule in self.rules:
            try:
                if rule.detector_type == "regex":
                    findings.extend(self._regex_findings(rule, content))
                elif rule.detector_type == "keywords":
                    findings.extend(self._keyword_findings(rule, content))
                elif rule.detector_type == "validator":
                    findings.extend(self._validator_findings(rule, content))
                elif rule.detector_type == "entropy":
                    findings.extend(self._entropy_findings(rule, content))
                elif rule.detector_type == "metadata":
                    findings.extend(self._metadata_findings(rule, request))
            except (TimeoutError, regex.error):
                continue
        return findings

    def _regex_findings(self, rule: RuntimeRule, content: str) -> list[RawFinding]:
        pattern = regex.compile(rule.pattern)
        return [
            RawFinding(rule, match.start(), match.end(), match.group(0), "正则表达式与上下文组合命中")
            for match in pattern.finditer(content, timeout=self.timeout)
            if rule.category not in {"credential", "possible_secret"}
            or not self._looks_like_placeholder(match.group(0))
        ]

    def _keyword_findings(self, rule: RuntimeRule, content: str) -> list[RawFinding]:
        keywords = [item.strip() for item in rule.pattern.splitlines() if item.strip()]
        if not keywords:
            return []
        pattern = regex.compile("|".join(regex.escape(item) for item in sorted(keywords, key=len, reverse=True)), regex.I)
        return [
            RawFinding(rule, match.start(), match.end(), match.group(0), "命中企业敏感业务词典")
            for match in pattern.finditer(content, timeout=self.timeout)
        ]

    def _validator_findings(self, rule: RuntimeRule, content: str) -> list[RawFinding]:
        if rule.pattern == "cn_id":
            return self._validated_pattern(
                rule,
                content,
                r"(?<!\d)\d{17}[\dXx](?!\d)",
                self._valid_cn_id,
                "身份证格式、出生日期与校验位验证通过",
            )
        if rule.pattern == "bank_card":
            return self._validated_pattern(
                rule,
                content,
                r"(?<!\d)(?:\d[ -]?){15,18}\d(?!\d)",
                lambda raw: self._luhn_valid(stdlib_re.sub(r"\D", "", raw)),
                "银行卡长度与 Luhn 校验通过",
            )
        if rule.pattern == "cn_mobile":
            return self._validated_pattern(
                rule,
                content,
                r"(?<!\d)1[3-9](?:[ -]?\d){9}(?!\d)",
                lambda raw: len(stdlib_re.sub(r"\D", "", raw)) == 11,
                "大陆手机号格式验证通过，已兼容空格和连字符分隔",
            )
        if rule.pattern == "email":
            return self._validated_pattern(
                rule,
                content,
                r"(?i)(?<![\w.+-])[A-Z0-9._%+-]{1,64}@[A-Z0-9.-]+\.[A-Z]{2,24}(?![\w.-])",
                lambda _: True,
                "邮箱地址结构验证通过",
            )
        if rule.pattern == "private_ipv4":
            return self._validated_pattern(
                rule,
                content,
                r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])",
                self._is_private_ipv4,
                "地址属于 RFC1918 私有网络",
            )
        return []

    def _validated_pattern(
        self,
        rule: RuntimeRule,
        content: str,
        pattern: str,
        validator,
        rationale: str,
    ) -> list[RawFinding]:
        compiled = regex.compile(pattern)
        findings: list[RawFinding] = []
        for match in compiled.finditer(content, timeout=self.timeout):
            if validator(match.group(0)):
                findings.append(RawFinding(rule, match.start(), match.end(), match.group(0), rationale))
        return findings

    def _entropy_findings(self, rule: RuntimeRule, content: str) -> list[RawFinding]:
        settings = dict(
            item.split("=", 1)
            for item in rule.pattern.split(";")
            if "=" in item
        )
        min_length = int(settings.get("min_length", "24"))
        min_entropy = float(settings.get("min_entropy", "4.15"))
        token_pattern = regex.compile(rf"(?<![A-Za-z0-9])[A-Za-z0-9_+/=-]{{{min_length},256}}(?![A-Za-z0-9])")
        findings: list[RawFinding] = []
        for match in token_pattern.finditer(content, timeout=self.timeout):
            raw = match.group(0)
            if raw.isdigit() or self._looks_like_placeholder(raw):
                continue
            if self._shannon_entropy(raw) >= min_entropy:
                findings.append(
                    RawFinding(rule, match.start(), match.end(), raw, "长字符串随机度超过确定性阈值")
                )
        return findings

    def _metadata_findings(self, rule: RuntimeRule, request: ScanRequest) -> list[RawFinding]:
        file_name = PurePath(request.file_name or "").name.lower()
        suffix = PurePath(file_name).suffix.lower()
        matched = False
        rationale = ""
        raw = request.file_name or request.operation_type
        if rule.pattern == "sensitive_filename":
            matched = file_name in SENSITIVE_FILENAMES or suffix in SENSITIVE_SUFFIXES
            rationale = "文件名或扩展名属于凭据文件清单"
        elif rule.pattern == "source_code":
            matched = request.operation_type == "source_code" or suffix in CODE_EXTENSIONS
            rationale = "操作类型或文件扩展名表明内容为业务源代码"
        elif rule.pattern == "hardware_file":
            matched = request.operation_type == "hardware_design" or suffix in HARDWARE_EXTENSIONS
            rationale = "文件扩展名或操作类型属于硬件研发资料"
        if not matched:
            return []
        return [RawFinding(rule, 0, 0, raw, rationale)]

    def _deduplicate(self, findings: list[RawFinding]) -> list[RawFinding]:
        ordered = sorted(
            findings,
            key=lambda item: (
                item.end == item.start,
                item.rule.decision_mode != "enforce",
                item.rule.priority,
                -LEVEL_SCORE[item.rule.data_level],
                -(item.end - item.start),
                item.start,
            ),
        )
        accepted: list[RawFinding] = []
        for candidate in ordered:
            if candidate.start == candidate.end:
                if not any(item.rule.code == candidate.rule.code for item in accepted):
                    accepted.append(candidate)
                continue
            if any(
                item.start != item.end
                and candidate.start < item.end
                and candidate.end > item.start
                for item in accepted
            ):
                continue
            accepted.append(candidate)
        return sorted(accepted, key=lambda item: (item.start, item.rule.priority))

    def _detected_level(
        self,
        findings: list[RawFinding],
        request: ScanRequest,
        *,
        include_declared: bool = True,
    ) -> str:
        levels = [item.rule.data_level for item in findings]
        if include_declared and request.declared_level:
            levels.append(request.declared_level)
        if not request.scan_complete:
            levels.append("L3")
        return max(levels, key=LEVEL_SCORE.get) if levels else "L1"

    def _decision_findings(self, findings: list[RawFinding]) -> list[RawFinding]:
        return [item for item in findings if item.rule.decision_mode == "enforce"]

    def _decision(
        self,
        data_level: str,
        findings: list[RawFinding],
        request: ScanRequest,
        *,
        observed_findings: list[RawFinding] | None = None,
    ) -> tuple[str, list[str]]:
        base_matrix_action = POLICY_MATRIX[data_level][request.destination_type]
        matrix_action = self._contextual_matrix_action(data_level, findings, request)
        actions = [matrix_action, *(item.rule.default_action for item in findings)]
        credential_hit = any(item.rule.category == "credential" for item in findings)
        if credential_hit:
            actions.append("block_and_alert")
        if not request.scan_complete:
            actions.append("block")
        if data_level == "L4" and request.destination_type == "T2" and request.approved_exception and not credential_hit:
            actions = [action for action in actions if action not in {"block", "block_and_alert"}]
            actions.append("warn")
        action = max(actions, key=ACTION_SCORE.get)
        if request.direction == "output":
            action = {
                "block_and_alert": "redact_and_alert",
                "block": "redact",
            }.get(action, action)

        basis = [
            f"数据定级：{data_level} {DATA_LEVELS[data_level]['name']}",
            f"目标工具：{request.destination_type}，等级矩阵基准处置为“{ACTION_LABELS[base_matrix_action]}”",
            f"方向：{'发送到模型前' if request.direction == 'input' else '模型输出展示前'}",
        ]
        if matrix_action != base_matrix_action:
            basis.append(
                f"结合命中类别与可脱敏性，处置调整为“{ACTION_LABELS[matrix_action]}”"
            )
        if request.declared_level:
            basis.append(f"用户/来源声明级别：{request.declared_level}")
        if credential_hit:
            basis.append("凭据类数据采用绝对禁止规则，不允许通过确认框绕过")
        if not request.scan_complete:
            basis.append("文件或内容未完成全量解析，按失败关闭策略阻断")
        if request.approved_exception:
            basis.append("检测到 L4 特批标记；凭据类绝对禁止规则仍优先")
        enforcing_codes = sorted({item.rule.code for item in findings})
        if enforcing_codes:
            basis.append(f"影响最终处置的规则：{', '.join(enforcing_codes)}")
        observed_codes = sorted({item.rule.code for item in observed_findings or []})
        if observed_codes:
            basis.append(f"仅提示、不参与分级与处置：{', '.join(observed_codes)}")
        return action, basis

    def _contextual_matrix_action(
        self,
        data_level: str,
        findings: list[RawFinding],
        request: ScanRequest,
    ) -> str:
        matrix_action = POLICY_MATRIX[data_level][request.destination_type]
        if request.destination_type != "T1" or data_level != "L3" or not findings:
            return matrix_action

        codes = {item.rule.code for item in findings}
        personal_findings = [
            item for item in findings if item.rule.category == "personal_data"
        ]
        hard_block_codes = {
            "BANK_CARD",
            "BULK_CUSTOMER_DATA",
            "CN_ID_CARD",
            "EMPLOYEE_COMPENSATION",
            "FINANCIAL_METRIC",
            "HARDWARE_FILE_CONTEXT",
        }
        if codes & hard_block_codes or len(personal_findings) >= 5:
            return "block"

        maskable_codes = {
            "EMAIL_ADDRESS",
            "HARDWARE_DESIGN",
            "IDENTITY_FIELD",
            "INTERNAL_DOMAIN",
            "INTERNAL_NETWORK",
            "MOBILE_PHONE",
        }
        if codes.issubset(maskable_codes):
            return "redact"

        if all(item.rule.category == "source_code" for item in findings):
            return "warn"
        return matrix_action

    def _apply_replacements(
        self,
        content: str,
        findings: list[RawFinding],
    ) -> tuple[str, list[str]]:
        text = content
        transformations: list[str] = []
        for finding in sorted(findings, key=lambda item: item.start, reverse=True):
            if finding.start == finding.end:
                continue
            replacement = self._replacement_for(finding)
            text = text[: finding.start] + replacement + text[finding.end :]
            transformations.append(f"{finding.rule.code} → {replacement}")
        text = "\n".join(line.rstrip() for line in text.splitlines()).strip()
        return text, list(reversed(transformations))

    def _replacement_for(self, finding: RawFinding) -> str:
        raw = finding.raw
        code = finding.rule.code
        if code == "EMAIL_ADDRESS":
            local, _, domain = raw.partition("@")
            return f"{local[:2]}***@{domain}" if domain else finding.rule.replacement
        if code == "MOBILE_PHONE":
            digits = stdlib_re.sub(r"\D", "", raw)
            if len(digits) == 11:
                return f"{digits[:3]}****{digits[-4:]}"
        if code == "CN_ID_CARD" and len(raw) == 18:
            return f"{raw[:3]}***********{raw[-4:]}"
        if code == "BANK_CARD":
            digits = stdlib_re.sub(r"\D", "", raw)
            return f"{digits[:4]} **** **** {digits[-4:]}"
        if code == "INTERNAL_NETWORK":
            parts = raw.split(".")
            return ".".join(parts[:2] + ["*"] * max(0, len(parts) - 2))
        return finding.rule.replacement

    def _residual_findings(self, content: str, request: ScanRequest) -> list[RawFinding]:
        residual_rules = [
            rule
            for rule in self.rules
            if rule.category in {"credential", "personal_data", "possible_secret"}
            and rule.detector_type != "metadata"
        ]
        residual_request = request.model_copy(
            update={
                "content": content,
                "declared_level": None,
                "scan_complete": True,
                "scan_issues": [],
                "file_name": None,
            }
        )
        service = DetectionService(residual_rules)
        findings = service._deduplicate(service._collect_findings(content, residual_request))
        return service._decision_findings(findings)

    def _to_match(self, finding: RawFinding) -> RuleMatch:
        return RuleMatch(
            rule_code=finding.rule.code,
            label=finding.rule.name,
            category=finding.rule.category,
            detector_type=finding.rule.detector_type,
            data_level=finding.rule.data_level,
            severity=finding.rule.severity,
            decision_mode=finding.rule.decision_mode,
            affects_decision=finding.rule.decision_mode == "enforce",
            confidence=finding.rule.confidence,
            excerpt=self._mask_excerpt(finding.raw),
            start=finding.start,
            end=finding.end,
            rationale=finding.rationale,
        )

    def _mask_excerpt(self, value: str) -> str:
        value = value.replace("\n", " ").strip()
        if not value:
            return "[元数据命中]"
        if len(value) <= 6:
            return value[:1] + "***"
        return f"{value[:4]}…{value[-4:]}"[:80]

    def _suggestions(
        self,
        action: str,
        findings: list[RawFinding],
        request: ScanRequest,
    ) -> list[str]:
        suggestions: list[str] = []
        if any(item.rule.category == "credential" for item in findings):
            suggestions.append("删除真实凭据，改为 SECRET_REF 或环境变量名；如凭据可能已出域，立即轮换或吊销。")
        if any(item.rule.category == "personal_data" for item in findings):
            suggestions.append("使用合成数据或稳定占位符替代身份、联系方式和金融标识。")
        if request.destination_type == "T1" and any(LEVEL_SCORE[item.rule.data_level] >= 3 for item in findings):
            suggestions.append("改用批准的 T2 企业级合规服务或 T3 私有化服务。")
        if not request.scan_complete:
            suggestions.append("将文件转换为可解析格式，或进入人工审批通道后再处理。")
        if action in {"redact", "redact_and_alert"}:
            suggestions.append("发送前复核处理后内容，确保业务语义仍满足最小必要原则。")
        if action in {"block", "block_and_alert"} and not suggestions:
            suggestions.append("移除命中内容或申请使用更高信任级别的工具环境。")
        if not suggestions:
            suggestions.append("未发现需处理的敏感信息，仍应遵循最小必要和人工复核原则。")
        return suggestions

    def _looks_like_placeholder(self, raw: str) -> bool:
        lowered = raw.lower()
        return any(hint in lowered for hint in PLACEHOLDER_HINTS)

    def _valid_cn_id(self, raw: str) -> bool:
        if len(raw) != 18:
            return False
        try:
            year = int(raw[6:10])
            month = int(raw[10:12])
            day = int(raw[12:14])
        except ValueError:
            return False
        if not (1900 <= year <= 2099 and 1 <= month <= 12 and 1 <= day <= 31):
            return False
        weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
        check_codes = "10X98765432"
        try:
            checksum = sum(int(raw[index]) * weights[index] for index in range(17))
        except ValueError:
            return False
        return check_codes[checksum % 11] == raw[-1].upper()

    def _luhn_valid(self, digits: str) -> bool:
        if not 16 <= len(digits) <= 19 or len(set(digits)) == 1:
            return False
        total = 0
        parity = len(digits) % 2
        for index, character in enumerate(digits):
            value = int(character)
            if index % 2 == parity:
                value *= 2
                if value > 9:
                    value -= 9
            total += value
        return total % 10 == 0

    def _is_private_ipv4(self, raw: str) -> bool:
        try:
            address = ipaddress.ip_address(raw)
            return address.version == 4 and any(address in network for network in RFC1918_NETWORKS)
        except ValueError:
            return False

    def _shannon_entropy(self, value: str) -> float:
        frequencies = {character: value.count(character) for character in set(value)}
        length = len(value)
        return -sum((count / length) * math.log2(count / length) for count in frequencies.values())

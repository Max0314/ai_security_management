import re
from dataclasses import dataclass

from app.schemas.detection import RuleMatch, ScanRequest, ScanResult


@dataclass(frozen=True)
class DetectionRule:
    code: str
    label: str
    category: str
    severity: str
    pattern: re.Pattern[str]
    replacement: str


class DetectionService:
    def __init__(self) -> None:
        self.rules = [
            DetectionRule(
                code="SECRET_TOKEN",
                label="疑似访问令牌",
                category="secret",
                severity="critical",
                pattern=re.compile(r"(sk-[A-Za-z0-9_-]{8,}|AKIA[0-9A-Z]{12,}|token\s*=\s*[A-Za-z0-9_.-]{8,})", re.I),
                replacement="[REDACTED_SECRET]",
            ),
            DetectionRule(
                code="CUSTOMER_DATA",
                label="客户资料",
                category="customer_data",
                severity="high",
                pattern=re.compile(r"(客户[A-Za-z0-9一-龥_-]*|客户资料|客户数据)"),
                replacement="[REDACTED_CUSTOMER]",
            ),
            DetectionRule(
                code="INTERNAL_ADDRESS",
                label="内网地址",
                category="internal_system",
                severity="medium",
                pattern=re.compile(r"\b(?:10|172\.(?:1[6-9]|2\d|3[0-1])|192\.168)\.\d{1,3}\.\d{1,3}\b"),
                replacement="[REDACTED_INTERNAL_IP]",
            ),
        ]

    def scan(self, request: ScanRequest) -> ScanResult:
        matches: list[RuleMatch] = []
        masked_content = request.content

        for rule in self.rules:
            for match in rule.pattern.finditer(request.content):
                matches.append(
                    RuleMatch(
                        rule_code=rule.code,
                        label=rule.label,
                        category=rule.category,
                        severity=rule.severity,
                        excerpt=match.group(0)[:80],
                    )
                )
            masked_content = rule.pattern.sub(rule.replacement, masked_content)

        categories = sorted({match.category for match in matches})
        if not categories:
            categories = ["general_question"]

        risk_level = self._risk_level(matches)
        action = self._action(risk_level)

        return ScanResult(
            request_id=request.request_id,
            risk_level=risk_level,
            action=action,
            categories=categories,
            matches=matches,
            masked_content=masked_content,
        )

    def _risk_level(self, matches: list[RuleMatch]) -> str:
        severities = {match.severity for match in matches}
        categories = {match.category for match in matches}
        if "critical" in severities or {"secret", "customer_data"}.issubset(categories):
            return "critical"
        if "high" in severities:
            return "high"
        if "medium" in severities:
            return "medium"
        return "low"

    def _action(self, risk_level: str) -> str:
        return {
            "critical": "block",
            "high": "mask",
            "medium": "warn",
            "low": "allow",
        }[risk_level]

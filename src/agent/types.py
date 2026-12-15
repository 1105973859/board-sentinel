"""核心数据类型。"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Severity(str, Enum):
    BLOCK = "block"      # 转板前必须修
    WARN = "warn"        # 建议修，可能影响工艺
    INFO = "info"        # 提示


@dataclass
class Finding:
    """一条审查发现。"""
    rule_id: str                 # 如 BOM001
    severity: Severity
    title: str                   # 一句话结论
    location: str = ""           # 位号/图页/坐标
    detail: str = ""             # 证据与解释
    suggestion: str = ""         # 修复建议

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "severity": self.severity.value,
            "title": self.title,
            "location": self.location,
            "detail": self.detail,
            "suggestion": self.suggestion,
        }


@dataclass
class ReviewResult:
    project: str = ""
    findings: list[Finding] = field(default_factory=list)

    def count(self, severity: Severity) -> int:
        return sum(1 for f in self.findings if f.severity == severity)

    def score(self) -> int:
        """0-100 分：阻断 -15、警告 -5、提示 -1，下限 0。"""
        s = 100 - self.count(Severity.BLOCK) * 15 - self.count(Severity.WARN) * 5 - self.count(Severity.INFO) * 1
        return max(s, 0)

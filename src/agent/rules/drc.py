"""DRC 结果解析与分级。

输入：pcb_Drc.check(true, false, true) 的原始返回——嵌套分组结构：
[{"name": "Clearance Error", "list": [{"name": "Line to Via", "list": [{...errorObj...}]}]}, ...]
顶层数组长度是错误「类别数」而非总数，必须递归展开。
"""
from __future__ import annotations

from typing import Any

from ..types import Finding, Severity

# 关键字 → 严重度。命中即用，未命中默认 WARN。
_BLOCK_KEYWORDS = ("clearance", "short", "spacing", "drill", "annular", "via")
_WARN_KEYWORDS = ("silk", "solder mask", "acid", "board edge", "outline")
_INFO_KEYWORDS = ("courtyard", "text", "overlap")


def _classify(text: str) -> Severity:
    t = text.lower()
    if any(k in t for k in _BLOCK_KEYWORDS):
        return Severity.BLOCK
    if any(k in t for k in _WARN_KEYWORDS):
        return Severity.WARN
    if any(k in t for k in _INFO_KEYWORDS):
        return Severity.INFO
    return Severity.WARN


def _walk(node: Any, path: list[str], out: list[tuple[list[str], dict]]):
    """递归展开 name/list 嵌套，收集叶子项。"""
    if isinstance(node, list):
        for item in node:
            _walk(item, path, out)
        return
    if not isinstance(node, dict):
        return
    name = str(node.get("name") or "")
    newpath = path + ([name] if name else [])
    children = node.get("list")
    if isinstance(children, list) and children:
        _walk(children, newpath, out)
    else:
        out.append((newpath, node))


def check_drc(raw: Any) -> list[Finding]:
    if raw is True or raw is False:
        # 布尔模式：只有通过/不通过，无明细
        if raw:
            return []
        return [Finding(
            rule_id="DRC000",
            severity=Severity.BLOCK,
            title="DRC 未通过（无明细）",
            detail="调用方使用布尔模式，未取明细。",
            suggestion="用 pcb_Drc.check(true, false, true) 重新获取违规明细。",
        )]
    if not isinstance(raw, list):
        return []

    leaves: list[tuple[list[str], dict]] = []
    _walk(raw, [], leaves)

    findings: list[Finding] = []
    for path, node in leaves:
        category = path[0] if path else "DRC"
        subtype = path[-1] if len(path) > 1 else ""
        label = f"{category} / {subtype}" if subtype else category
        sev = _classify(label)
        loc = ""
        for key in ("designator", "layer", "net", "x"):
            if key in node:
                loc = f"{key}={node[key]}"
                break
        findings.append(Finding(
            rule_id="DRC001",
            severity=sev,
            title=f"DRC 违规：{label}",
            location=loc,
            detail=str(node.get("errorType") or label),
            suggestion="按违规类型调整间距/层设置或修改走线，然后复检。",
        ))
    return findings

"""BOM 完整性规则。

输入：BOM 行列表（dict），字段 designator/footprint/manufacturer_part/quantity。
字段名以抽取层实际输出为准，抽取层负责归一化到这里。
"""
from __future__ import annotations

from collections import Counter
from typing import Any

from ..types import Finding, Severity


def check_bom(rows: list[dict[str, Any]]) -> list[Finding]:
    findings: list[Finding] = []
    if not rows:
        findings.append(Finding(
            rule_id="BOM000",
            severity=Severity.BLOCK,
            title="BOM 为空或未能解析",
            detail="抽取层返回 0 行。请确认原理图已打开且 BOM 导出成功。",
            suggestion="检查工程是否含原理图、图页是否被排除出 BOM。",
        ))
        return findings

    # BOM001 缺位号
    for i, row in enumerate(rows, 1):
        des = str(row.get("designator") or "").strip()
        if not des:
            findings.append(Finding(
                rule_id="BOM001",
                severity=Severity.BLOCK,
                title="BOM 行缺位号",
                location=f"第 {i} 行 (footprint={row.get('footprint', '?')})",
                detail="无位号的元件无法贴片与核对。",
                suggestion="在原理图中给该元件分配位号（Designator）后重新导出 BOM。",
            ))

    # BOM002 重复位号
    counter = Counter(str(r.get("designator") or "").strip() for r in rows)
    for des, n in sorted(counter.items()):
        if des and n > 1:
            findings.append(Finding(
                rule_id="BOM002",
                severity=Severity.BLOCK,
                title=f"位号重复：{des} 出现 {n} 次",
                location=des,
                detail="重复位号会导致贴片错误或程序报错。",
                suggestion="使用 Annotate/重新编号功能统一分配位号。",
            ))

    # BOM003 空封装
    for row in rows:
        fp = str(row.get("footprint") or "").strip()
        if not fp:
            findings.append(Finding(
                rule_id="BOM003",
                severity=Severity.BLOCK,
                title="元件无封装",
                location=str(row.get("designator") or "?"),
                detail="无封装的元件无法生成 PCB 与制造数据。",
                suggestion="在元件属性中指定封装（Footprint）。",
            ))

    # BOM004 无制造商料号（警告）
    for row in rows:
        mp = str(row.get("manufacturer_part") or "").strip()
        if not mp:
            findings.append(Finding(
                rule_id="BOM004",
                severity=Severity.WARN,
                title="元件无制造商料号（MPN）",
                location=str(row.get("designator") or "?"),
                detail="无量产料号时采购需人工替代，打样可忽略、量产必须补。",
                suggestion="补充 MPN 或至少填写规格描述。",
            ))

    return findings

"""报告生成：Markdown 一页风险报告。"""
from __future__ import annotations

from .types import ReviewResult, Severity

_BADGE = {Severity.BLOCK: "🛑 阻断", Severity.WARN: "⚠️ 警告", Severity.INFO: "ℹ️ 提示"}


def render_markdown(result: ReviewResult, explanations: dict[str, str] | None = None) -> str:
    explanations = explanations or {}
    r = result
    lines: list[str] = []
    lines.append(f"# 转板风险报告 · {r.project or '未命名工程'}")
    lines.append("")
    verdict = "✅ 可以转板" if r.count(Severity.BLOCK) == 0 else "🛑 不建议转板"
    lines.append(f"**结论：{verdict}**　｜　评分：**{r.score()}/100**　｜　"
                 f"阻断 {r.count(Severity.BLOCK)} · 警告 {r.count(Severity.WARN)} · 提示 {r.count(Severity.INFO)}")
    lines.append("")

    if not r.findings:
        lines.append("未发现任何问题。")
        return "\n".join(lines) + "\n"

    order = {Severity.BLOCK: 0, Severity.WARN: 1, Severity.INFO: 2}
    for f in sorted(r.findings, key=lambda x: (order[x.severity], x.rule_id)):
        lines.append(f"## {_BADGE[f.severity]} {f.title}")
        lines.append(f"- 规则：`{f.rule_id}`" + (f"　位置：`{f.location}`" if f.location else ""))
        if f.detail:
            lines.append(f"- 说明：{f.detail}")
        if explanations.get(f.rule_id):
            lines.append(f"- 解读：{explanations[f.rule_id]}")
        if f.suggestion:
            lines.append(f"- 修复：{f.suggestion}")
        lines.append("")

    lines.append("---")
    lines.append("*由板前哨（Board Sentinel）生成 · 嘉立创EDA转板前AI设计审查*")
    return "\n".join(lines) + "\n"

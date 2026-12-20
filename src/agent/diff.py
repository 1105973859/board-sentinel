"""复检对比：修复前 / 修复后两次审查结果差异。

键 = (rule_id, location)。分类：已修复 / 新增 / 仍存在。
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .types import ReviewResult, Severity


@dataclass
class DiffResult:
    resolved: list = field(default_factory=list)
    new: list = field(default_factory=list)
    persisting: list = field(default_factory=list)
    score_before: int = 0
    score_after: int = 0

    @property
    def clean(self) -> bool:
        return not self.new and not self.persisting


def _key(f) -> tuple[str, str]:
    return (f.rule_id, f.location)


def compare(before: ReviewResult, after: ReviewResult) -> DiffResult:
    b = {_key(f): f for f in before.findings}
    a = {_key(f): f for f in after.findings}
    d = DiffResult(score_before=before.score(), score_after=after.score())
    d.resolved = [b[k] for k in b if k not in a]
    d.new = [a[k] for k in a if k not in b]
    d.persisting = [a[k] for k in a if k in b]
    return d


def render_diff_markdown(d: DiffResult, name_before: str = "修复前", name_after: str = "修复后") -> str:
    delta = d.score_after - d.score_before
    arrow = "↑" if delta > 0 else ("↓" if delta < 0 else "→")
    lines = [f"# 复检对比 · {name_before} → {name_after}", ""]
    verdict = "✅ 复检通过，可以转板" if d.clean and d.score_after == 100 else (
        "🟡 部分修复" if d.resolved else "🛑 未通过")
    lines.append(f"**{verdict}**　｜　评分 {d.score_before} → **{d.score_after}**（{arrow}{abs(delta)}）")
    lines.append("")
    if d.resolved:
        lines.append(f"## ✅ 已修复（{len(d.resolved)}）")
        lines += [f"- `{f.rule_id}` {f.title}" for f in d.resolved]
        lines.append("")
    if d.persisting:
        lines.append(f"## ❌ 仍存在（{len(d.persisting)}）")
        lines += [f"- `{f.rule_id}` {f.title}（{f.location}）" for f in d.persisting]
        lines.append("")
    if d.new:
        lines.append(f"## ⚠️ 新增（{len(d.new)}）")
        lines += [f"- `{f.rule_id}` {f.title}（{f.location}）" for f in d.new]
        lines.append("")
    if not (d.resolved or d.persisting or d.new):
        lines.append("两次审查结果一致，无变化。")
    return "\n".join(lines) + "\n"

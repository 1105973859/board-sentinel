"""报告生成：Markdown 一页风险报告。"""
from __future__ import annotations

from .types import ReviewResult, Severity

_BADGE = {Severity.BLOCK: "🛑 阻断", Severity.WARN: "⚠️ 警告", Severity.INFO: "ℹ️ 提示"}
_COLOR = {Severity.BLOCK: "#d93025", Severity.WARN: "#e37400", Severity.INFO: "#1a73e8"}


def render_markdown(result: ReviewResult, explanations: dict[str, str] | None = None) -> str:
    explanations = explanations or {}
    r = result
    lines: list[str] = []
    lines.append(f"# 转板风险报告 · {r.project or '未命名工程'}")
    lines.append("")
    if r.count(Severity.BLOCK) > 0:
        verdict = "🛑 不建议转板"
    elif r.count(Severity.WARN) > 0:
        verdict = f"⚠️ 可转板，但建议先修 {r.count(Severity.WARN)} 项"
    else:
        verdict = "✅ 可以直接转板"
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
        expl = explanations.get(f"{f.rule_id}|{f.location}") or explanations.get(f.rule_id)
        if expl:
            lines.append(f"- 解读：{expl}")
        if f.suggestion:
            lines.append(f"- 修复：{f.suggestion}")
        lines.append("")

    lines.append("---")
    lines.append("*由板前哨（Board Sentinel）生成 · 嘉立创EDA转板前AI设计审查*")
    return "\n".join(lines) + "\n"


_CSS = """
body{font-family:'Microsoft YaHei',system-ui,sans-serif;max-width:860px;margin:32px auto;
padding:0 20px;color:#202124;background:#fafafa;line-height:1.6}
h1{font-size:26px;border-bottom:3px solid #1a73e8;padding-bottom:10px}
.verdict{font-size:18px;font-weight:700;padding:14px 18px;border-radius:10px;margin:16px 0;
background:#fff;box-shadow:0 1px 4px rgba(0,0,0,.08)}
.score{font-size:34px;font-weight:800}
.finding{background:#fff;border-left:5px solid #999;border-radius:8px;padding:12px 16px;
margin:12px 0;box-shadow:0 1px 3px rgba(0,0,0,.06)}
.finding h3{margin:0 0 6px;font-size:16px}
.tag{display:inline-block;font-size:12px;color:#fff;border-radius:4px;padding:1px 8px;margin-right:8px}
.meta{color:#5f6368;font-size:13px;margin:2px 0}
.explain{background:#f1f8ff;border-radius:6px;padding:8px 12px;margin-top:8px;font-size:14px}
footer{margin-top:28px;color:#9aa0a6;font-size:12px;text-align:center}
"""


def render_html(result: ReviewResult, explanations: dict[str, str] | None = None) -> str:
    """单文件 HTML 报告（内联样式，直接浏览器打开/录屏用）。"""
    explanations = explanations or {}
    r = result
    blocks = r.count(Severity.BLOCK)
    warns = r.count(Severity.WARN)
    if blocks > 0:
        verdict, vcolor = "🛑 不建议转板", "#d93025"
    elif warns > 0:
        verdict, vcolor = f"⚠️ 可转板，但建议先修 {warns} 项", "#e37400"
    else:
        verdict, vcolor = "✅ 可以直接转板", "#188038"
    esc = lambda s: (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    parts = [
        "<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'>",
        f"<title>转板风险报告 · {esc(r.project or '未命名工程')}</title><style>{_CSS}</style></head><body>",
        f"<h1>转板风险报告 · {esc(r.project or '未命名工程')}</h1>",
        (f"<div class='verdict'><span class='score' style='color:{vcolor}'>{r.score()}</span>"
         f" / 100 　{esc(verdict)}　<span class='meta'>阻断 {blocks} · 警告 {r.count(Severity.WARN)}"
         f" · 提示 {r.count(Severity.INFO)}</span></div>"),
    ]
    order = {Severity.BLOCK: 0, Severity.WARN: 1, Severity.INFO: 2}
    if not r.findings:
        parts.append("<div class='finding' style='border-left-color:#188038'><h3>未发现问题</h3></div>")
    for f in sorted(r.findings, key=lambda x: (order[x.severity], x.rule_id)):
        c = _COLOR[f.severity]
        parts.append(
            f"<div class='finding' style='border-left-color:{c}'>"
            f"<h3><span class='tag' style='background:{c}'>{_BADGE[f.severity]}</span>{esc(f.title)}</h3>"
            f"<div class='meta'>规则 {esc(f.rule_id)}"
            + (f"　位置 {esc(f.location)}" if f.location else "") + "</div>"
            + (f"<div class='meta'>{esc(f.detail)}</div>" if f.detail else "")
            + (f"<div class='explain'>🤖 {esc(explanations.get(f'{f.rule_id}|{f.location}') or explanations.get(f.rule_id))}</div>" if (explanations.get(f'{f.rule_id}|{f.location}') or explanations.get(f.rule_id)) else "")
            + (f"<div class='meta'>修复：{esc(f.suggestion)}</div>" if f.suggestion else "")
            + "</div>")
    parts.append("<footer>板前哨 Board Sentinel · 嘉立创EDA转板前AI设计审查</footer></body></html>")
    return "".join(parts)

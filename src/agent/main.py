"""板前哨 · AI 设计审查入口（离线模式：读 dump JSON 出报告）。

用法:
    python -m agent.main --dump-dir path/to/dump --project 示例工程 --out report.md

dump 目录约定（由 extract 层生成）:
    bom.json       [{"designator","footprint","manufacturer_part","quantity"}, ...]
    drc.json       pcb_Drc.check(true,false,true) 的原始返回
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .report import render_markdown
from .report import render_html
from .rules.bom import check_bom
from .rules.drc import check_drc
from .rules.geometry import check_geometry
from .types import ReviewResult, Severity
from .ingest import ingest_dump
from .llm import enrich


def load_json(path: Path, default):
    if not path.exists():
        return default
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def review(dump_dir: Path, project: str) -> ReviewResult:
    result = ReviewResult(project=project)
    meta = load_json(dump_dir / "meta.json", {})
    has_schematic = bool(meta.get("schematics"))
    if has_schematic:
        result.findings += check_bom(load_json(dump_dir / "bom.json", []))
    result.findings += check_drc(load_json(dump_dir / "drc.json", []))
    pads = load_json(dump_dir / "pads.json", None)
    silks = load_json(dump_dir / "silks.json", None)
    outline = load_json(dump_dir / "outline.json", None)
    if pads is not None or silks is not None:
        result.findings += check_geometry(pads or [], silks or [], outline)
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="board-sentinel")
    ap.add_argument("--dump-dir", type=Path, default=None)
    ap.add_argument("--from-dump", type=Path, default=None,
                    help="dump.js 原始输出 JSON（先把其中的 BOM/DRC 落到 --dump-dir）")
    ap.add_argument("--project", default="")
    ap.add_argument("--out", type=Path, default=None, help="报告输出路径（默认 stdout）")
    ap.add_argument("--no-llm", action="store_true", help="跳过模型解读（离线/无 key）")
    ap.add_argument("--ascii", action="store_true", help="英文输出（避免控制台编码问题）")
    ap.add_argument("--compare", nargs=2, type=Path, metavar=("BEFORE", "AFTER"),
                    help="复检对比：两个 dump 目录（修复前/修复后）")
    ap.add_argument("--diff-out", type=Path, default=None, help="对比报告输出路径")
    args = ap.parse_args(argv)

    if not args.compare and not args.dump_dir:
        ap.error("--dump-dir 必填（除非使用 --compare）")

    if args.compare:
        before = review(args.compare[0], args.compare[0].name)
        after = review(args.compare[1], args.compare[1].name)
        from .diff import compare as diff_compare, render_diff_markdown
        md = render_diff_markdown(diff_compare(before, after),
                                  name_before=args.compare[0].name, name_after=args.compare[1].name)
        if args.diff_out:
            args.diff_out.write_text(md, encoding="utf-8")
            print(f"对比报告已写入 {args.diff_out}")
        else:
            print(md)
        return 0 if (after.count(Severity.BLOCK) == 0) else 1

    if args.from_dump:
        raw = json.loads(args.from_dump.read_text(encoding="utf-8"))
        value = raw.get("value", raw)
        stats = ingest_dump(value, args.dump_dir)
        if args.ascii:
            print(f"ingested: BOM {stats['bom_rows']} rows, DRC {stats['drc_items']} items -> {args.dump_dir}")
        else:
            print(f"已入库: BOM {stats['bom_rows']} 行, DRC {stats['drc_items']} 项 → {args.dump_dir}")
        if not args.project:
            args.project = ((value.get("project") or {}).get("friendlyName")
                            or (value.get("project") or {}).get("name") or "")

    if not args.dump_dir or not args.dump_dir.is_dir():
        print(f"dump 目录不存在: {args.dump_dir}", file=sys.stderr)
        return 2

    result = review(args.dump_dir, args.project)
    explanations = {} if args.no_llm else enrich(result.findings)
    if args.out:
        if args.out.suffix.lower() == ".html":
            args.out.write_text(render_html(result, explanations), encoding="utf-8")
        else:
            args.out.write_text(render_markdown(result, explanations), encoding="utf-8")
        if args.ascii:
            print(f"report: {args.out} | score {result.score()} | blocks {result.count(Severity.BLOCK)} | ai {len(explanations)}")
        else:
            print(f"报告已写入 {args.out}（评分 {result.score()}，阻断 {result.count(Severity.BLOCK)}，"
                  f"模型解读 {len(explanations)} 条）")
    else:
        print(render_markdown(result, explanations))
    return 0 if result.count(Severity.BLOCK) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

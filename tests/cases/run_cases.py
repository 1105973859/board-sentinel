"""可运行测试案例执行器（评委用）：python3 tests/cases/run_cases.py

每个案例 = dump.json（真实 dump 结构）+ expected.json（预期规则与分数区间）。
流程：dump → ingest → 规则引擎 → 断言。无需 EDA、无需模型（--no-llm 等价）。
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from agent.ingest import ingest_dump       # noqa: E402
from agent.rules.bom import check_bom      # noqa: E402
from agent.rules.drc import check_drc      # noqa: E402
from agent.rules.geometry import check_geometry  # noqa: E402
from agent.types import ReviewResult, Severity  # noqa: E402


def run_case(case_dir: Path) -> tuple[bool, str]:
    dump = json.loads((case_dir / "dump.json").read_text(encoding="utf-8"))
    expect = json.loads((case_dir / "expected.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        tmpd = Path(tmp)
        ingest_dump(dump, tmpd)
        result = ReviewResult(project=dump.get("project", {}).get("friendlyName", case_dir.name))
        meta = json.loads((tmpd / "meta.json").read_text(encoding="utf-8"))
        if meta.get("schematics"):
            result.findings += check_bom(json.loads((tmpd / "bom.json").read_text(encoding="utf-8")))
        result.findings += check_drc(json.loads((tmpd / "drc.json").read_text(encoding="utf-8")))
        pads = json.loads((tmpd / "pads.json").read_text(encoding="utf-8")) if (tmpd / "pads.json").exists() else None
        silks = json.loads((tmpd / "silks.json").read_text(encoding="utf-8")) if (tmpd / "silks.json").exists() else None
        outline = json.loads((tmpd / "outline.json").read_text(encoding="utf-8")) if (tmpd / "outline.json").exists() else None
        if pads is not None or silks is not None:
            result.findings += check_geometry(pads or [], silks or [], outline)

    rules = [f.rule_id for f in result.findings]
    problems: list[str] = []
    for r in expect.get("required_rules", []):
        if r not in rules:
            problems.append(f"缺少预期规则 {r}")
    for r in expect.get("forbidden_rules", []):
        if r in rules:
            problems.append(f"出现不应有的规则 {r}")
    blocks = result.count(Severity.BLOCK)
    if blocks < expect.get("expect_min_block", 0):
        problems.append(f"阻断数 {blocks} < 预期 {expect['expect_min_block']}")
    score = result.score()
    if "max_score" in expect and score > expect["max_score"]:
        problems.append(f"评分 {score} > 上限 {expect['max_score']}")
    if "min_score" in expect and score < expect["min_score"]:
        problems.append(f"评分 {score} < 下限 {expect['min_score']}")

    detail = f"规则={rules} 阻断={blocks} 评分={score}"
    return (not problems, detail + ("" if not problems else " | " + "; ".join(problems)))


def main() -> int:
    cases = sorted(p for p in HERE.iterdir() if p.is_dir() and (p / "dump.json").exists())
    if not cases:
        print("未找到案例")
        return 2
    failed = 0
    for case in cases:
        ok, detail = run_case(case)
        print(f"{'PASS' if ok else 'FAIL'} {case.name}  {detail}")
        failed += 0 if ok else 1
    print(f"\n{len(cases) - failed}/{len(cases)} cases passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

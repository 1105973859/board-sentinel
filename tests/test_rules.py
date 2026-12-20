import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agent.rules.bom import check_bom          # noqa: E402
from agent.rules.drc import check_drc          # noqa: E402
from agent.types import Severity               # noqa: E402


def test_bom_missing_designator():
    rows = [{"designator": "", "footprint": "0402", "manufacturer_part": "X"}]
    ids = [f.rule_id for f in check_bom(rows)]
    assert "BOM001" in ids


def test_bom_duplicate_designator():
    rows = [
        {"designator": "R1", "footprint": "0402", "manufacturer_part": "X"},
        {"designator": "R1", "footprint": "0402", "manufacturer_part": "Y"},
    ]
    findings = check_bom(rows)
    dup = [f for f in findings if f.rule_id == "BOM002"]
    assert len(dup) == 1 and "R1" in dup[0].title


def test_bom_empty_footprint():
    rows = [{"designator": "C1", "footprint": "", "manufacturer_part": "X"}]
    assert any(f.rule_id == "BOM003" for f in check_bom(rows))


def test_bom_missing_mpn_is_warn_not_block():
    rows = [{"designator": "C1", "footprint": "0603", "manufacturer_part": ""}]
    findings = [f for f in check_bom(rows) if f.rule_id == "BOM004"]
    assert findings and findings[0].severity == Severity.WARN


def test_bom_clean():
    rows = [{"designator": "U1", "footprint": "QFN-32", "manufacturer_part": "STM32F103"}]
    assert check_bom(rows) == []


def test_bom_empty_input_blocks():
    findings = check_bom([])
    assert findings and findings[0].severity == Severity.BLOCK


def test_drc_nested_expansion():
    raw = [
        {"name": "Clearance Error", "list": [
            {"name": "Line to Via", "list": [
                {"errorType": "Clearance Error", "designator": "U3"},
            ]},
        ]},
        {"name": "Silk To Solder Mask", "list": [
            {"name": "Silk Line", "list": [{"errorType": "Silk"}]},
        ]},
    ]
    findings = check_drc(raw)
    assert len(findings) == 2
    sev = {f.title: f.severity for f in findings}
    assert any(s == Severity.BLOCK for s in sev.values())
    assert any("Silk" in t and s == Severity.WARN for t, s in sev.items())


def test_drc_bool_mode():
    assert check_drc(True) == []
    bad = check_drc(False)
    assert bad and bad[0].severity == Severity.BLOCK


def test_report_end_to_end():
    tmp_path = Path(tempfile.mkdtemp(prefix="bs-test-"))
    (tmp_path / "bom.json").write_text(json.dumps([
        {"designator": "R1", "footprint": "0402", "manufacturer_part": "1k"},
        {"designator": "R1", "footprint": "0402", "manufacturer_part": "2k"},
    ]), encoding="utf-8")
    (tmp_path / "drc.json").write_text(json.dumps([
        {"name": "Clearance Error", "list": [{"name": "Via to Line", "list": [{"errorType": "Clearance Error"}]}]},
    ]), encoding="utf-8")
    (tmp_path / "meta.json").write_text(json.dumps({"schematics": [{"name": "S1"}]}), encoding="utf-8")
    out = tmp_path / "report.md"
    proc = subprocess.run(
        [sys.executable, "-m", "agent.main", "--dump-dir", str(tmp_path),
         "--project", "T-Example", "--out", str(out)],
        cwd=ROOT / "src", capture_output=True, text=True,
    )
    assert proc.returncode == 1, proc.stderr  # 有阻断 → 非零退出
    text = out.read_text(encoding="utf-8")
    assert "T-Example" in text and "BOM002" in text and "DRC001" in text


def test_html_report_render():
    import tempfile as _tf
    tmp_path = Path(_tf.mkdtemp())
    (tmp_path / "bom.json").write_text(json.dumps([
        {"designator": "R1", "footprint": "0402", "manufacturer_part": "1k"},
        {"designator": "R1", "footprint": "0402", "manufacturer_part": "2k"},
    ]), encoding="utf-8")
    (tmp_path / "drc.json").write_text("[]", encoding="utf-8")
    (tmp_path / "meta.json").write_text(json.dumps({"schematics": [{"name": "S1"}]}), encoding="utf-8")
    out = tmp_path / "report.html"
    proc = subprocess.run(
        [sys.executable, "-m", "agent.main", "--dump-dir", str(tmp_path),
         "--project", "HTML测试", "--no-llm", "--out", str(out)],
        cwd=ROOT / "src", capture_output=True, text=True,
    )
    assert proc.returncode == 1, proc.stderr
    text = out.read_text(encoding="utf-8")
    assert "<!DOCTYPE html>" in text and "BOM002" in text and "不建议转板" in text


def test_diff_resolve_and_new():
    import tempfile as _tf
    root = Path(_tf.mkdtemp())
    a = root / "before"; b = root / "after"
    meta = json.dumps({"schematics": [{"name": "S1"}]})
    for d in (a, b):
        d.mkdir()
        (d / "meta.json").write_text(meta, encoding="utf-8")
        (d / "drc.json").write_text("[]", encoding="utf-8")
    (a / "bom.json").write_text(json.dumps([
        {"designator": "R1", "footprint": "0402", "manufacturer_part": "x"},
        {"designator": "R1", "footprint": "0402", "manufacturer_part": "y"},
    ]), encoding="utf-8")
    (b / "bom.json").write_text(json.dumps([
        {"designator": "R1", "footprint": "0402", "manufacturer_part": "x"},
        {"designator": "R2", "footprint": "0402", "manufacturer_part": "y"},
        {"designator": "C9", "footprint": "", "manufacturer_part": "z"},
    ]), encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, "-m", "agent.main", "--compare", str(a), str(b),
         "--diff-out", str(root / "diff.md")],
        cwd=ROOT / "src", capture_output=True, text=True,
    )
    text = (root / "diff.md").read_text(encoding="utf-8")
    assert "已修复" in text and "BOM002" in text
    assert "仍存在" not in text or "BOM003" in text  # 新引入的空封装应被标记
    assert proc.returncode == 1  # after 仍有阻断

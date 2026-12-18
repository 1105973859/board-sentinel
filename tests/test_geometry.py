import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agent.rules.geometry import check_geometry  # noqa: E402


def _ids(findings):
    return [f.rule_id for f in findings]


def test_tiny_pad_warn():
    pads = [{"designator": "R1", "x": 1000, "y": 1000, "w": 4, "h": 4, "net": "5V"}]
    assert "PKG001" in _ids(check_geometry(pads, [], None))


def test_pad_overlap_block():
    pads = [
        {"designator": "R1", "x": 1000, "y": 1000, "w": 60, "h": 30, "net": "5V"},
        {"designator": "C1", "x": 1010, "y": 1000, "w": 60, "h": 30, "net": "GND"},
    ]
    assert "PKG002" in _ids(check_geometry(pads, [], None))


def test_same_net_overlap_ok():
    pads = [
        {"designator": "R1", "x": 1000, "y": 1000, "w": 60, "h": 30, "net": "5V"},
        {"designator": "R1b", "x": 1010, "y": 1000, "w": 60, "h": 30, "net": "5V"},
    ]
    assert "PKG002" not in _ids(check_geometry(pads, [], None))


def test_silk_on_pad():
    pads = [{"designator": "U1", "x": 1000, "y": 1000, "w": 60, "h": 60, "net": "SIG"}]
    silks = [{"type": "line", "x1": 970, "y1": 1000, "x2": 1030, "y2": 1000}]
    assert "SILK001" in _ids(check_geometry(pads, silks, None))


def test_silk_out_of_board():
    outline = [{"x": 0, "y": 0}, {"x": 1000, "y": 0}, {"x": 1000, "y": 1000}, {"x": 0, "y": 1000}]
    silks = [{"type": "text", "x": 1200, "y": 500, "w": 100, "h": 40, "text": "REV1.0"}]
    assert "SILK002" in _ids(check_geometry([], silks, outline))


def test_clean_geometry():
    pads = [{"designator": "R1", "x": 500, "y": 500, "w": 40, "h": 20, "net": "A"},
            {"designator": "C1", "x": 700, "y": 500, "w": 40, "h": 20, "net": "B"}]
    silks = [{"type": "text", "x": 600, "y": 300, "w": 60, "h": 20, "text": "BS"}]
    outline = [{"x": 0, "y": 0}, {"x": 2000, "y": 0}, {"x": 2000, "y": 2000}, {"x": 0, "y": 2000}]
    assert check_geometry(pads, silks, outline) == []

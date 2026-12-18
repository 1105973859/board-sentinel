"""把 dump.js 的输出转换成规则引擎输入（bom.json / drc.json / netlist.json）。"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def parse_bom_csv(text: str) -> list[dict[str, str]]:
    """BOM CSV（Tab 分隔，已解码为文本）→ 归一化行。"""
    lines = [l for l in (text or "").splitlines() if l.strip()]
    if len(lines) < 2:
        return []
    header = [h.strip() for h in lines[0].split("\t")]
    idx = {h: i for i, h in enumerate(header)}
    rows: list[dict[str, str]] = []
    for line in lines[1:]:
        cells = line.split("\t")
        get = lambda k: (cells[idx[k]].strip() if k in idx and idx[k] < len(cells) else "")
        rows.append({
            "designator": get("Designator"),
            "footprint": get("Footprint"),
            "manufacturer_part": get("Manufacturer Part"),
            "quantity": get("Quantity"),
            "value": get("Value"),
            "comment": get("Comment"),
        })
    return rows


def ingest_dump(dump_value: dict[str, Any], out_dir: Path) -> dict[str, int]:
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = parse_bom_csv(dump_value.get("bomCsv") or "")
    (out_dir / "bom.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / "netlist.json").write_text(dump_value.get("netlist") or "", encoding="utf-8")
    drc = dump_value.get("pcbDrc") or []
    (out_dir / "drc.json").write_text(json.dumps(drc, ensure_ascii=False, indent=1), encoding="utf-8")
    # 几何段（dump.js 扩展后可用；缺失则规则自动跳过）
    for key in ("pads", "silks", "outline"):
        if dump_value.get(key) is not None:
            (out_dir / f"{key}.json").write_text(
                json.dumps(dump_value[key], ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / "meta.json").write_text(json.dumps({
        "project": dump_value.get("project"),
        "meta": dump_value.get("meta"),
        "pcbs": dump_value.get("pcbs"),
        "schematics": dump_value.get("schematics"),
        "warnings": dump_value.get("warnings"),
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"bom_rows": len(rows), "drc_items": len(drc) if isinstance(drc, list) else 0}

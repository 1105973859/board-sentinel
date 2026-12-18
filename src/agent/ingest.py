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


SILK_LAYERS = {3, 4}      # EPCB_LayerId: TOP_SILKSCREEN / BOTTOM_SILKSCREEN
OUTLINE_LAYER = 11        # EPCB_LayerId: BOARD_OUTLINE


def normalize_geometry(geom: dict[str, Any]) -> tuple[list[dict], list[dict], list[dict]]:
    """dump.js 的原始图元 → geometry 规则输入（pads / silks / outline）。"""
    pads: list[dict] = []
    for p in geom.get("pads") or []:
        arr = p.get("pad") or []
        net = str(p.get("net") or "")
        pads.append({
            "name": str(p.get("padNumber") or ""),
            "designator": net.split("_")[0] if "_" in net else "",
            "x": p.get("x"), "y": p.get("y"),
            "w": arr[1] if len(arr) > 1 else 0,
            "h": arr[2] if len(arr) > 2 else 0,
            "layer": p.get("layer"), "net": net,
        })

    silks: list[dict] = []
    for l in geom.get("lines") or []:
        if l.get("layer") in SILK_LAYERS:
            silks.append({"type": "line", "x1": l.get("startX"), "y1": l.get("startY"),
                          "x2": l.get("endX"), "y2": l.get("endY")})
    for s in geom.get("strings") or []:
        if s.get("layer") in SILK_LAYERS:
            fs = float(s.get("fontSize") or 0)
            text = str(s.get("text") or "")
            silks.append({"type": "text", "x": s.get("x"), "y": s.get("y"),
                          "w": fs * max(len(text), 1) * 0.6, "h": fs, "text": text})

    outline: list[dict] = []
    for pl in geom.get("polylines") or []:
        if pl.get("layer") != OUTLINE_LAYER:
            continue
        tokens = (pl.get("polygon") or {}).get("polygon") or []
        if any(t == "ARC" for t in tokens if isinstance(t, str)):
            continue  # 含圆弧的板框暂不解析（保守跳过，避免误报）
        for i in range(0, len(tokens) - 1, 2):
            a, b = tokens[i], tokens[i + 1]
            if isinstance(a, (int, float)) and isinstance(b, (int, float)):
                outline.append({"x": a, "y": b})
    return pads, silks, outline


def ingest_dump(dump_value: dict[str, Any], out_dir: Path) -> dict[str, int]:
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = parse_bom_csv(dump_value.get("bomCsv") or "")
    (out_dir / "bom.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / "netlist.json").write_text(dump_value.get("netlist") or "", encoding="utf-8")
    drc = dump_value.get("pcbDrc") or []
    (out_dir / "drc.json").write_text(json.dumps(drc, ensure_ascii=False, indent=1), encoding="utf-8")
    geom = dump_value.get("geometry") or {}
    if geom:
        pads, silks, outline = normalize_geometry(geom)
        (out_dir / "pads.json").write_text(json.dumps(pads, ensure_ascii=False, indent=1), encoding="utf-8")
        (out_dir / "silks.json").write_text(json.dumps(silks, ensure_ascii=False, indent=1), encoding="utf-8")
        (out_dir / "outline.json").write_text(json.dumps(outline, ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / "meta.json").write_text(json.dumps({
        "project": dump_value.get("project"),
        "meta": dump_value.get("meta"),
        "pcbs": dump_value.get("pcbs"),
        "schematics": dump_value.get("schematics"),
        "warnings": dump_value.get("warnings"),
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"bom_rows": len(rows), "drc_items": len(drc) if isinstance(drc, list) else 0}

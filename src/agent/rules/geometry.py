"""几何规则：焊盘 / 丝印 / 板框。

输入为 dump 扩展段（几何数据），坐标单位 mil（嘉立创EDA内部单位），
工艺参数默认值对照嘉立创常规 PCB 工艺，可通过 params 覆盖。

规则：
- PKG001 焊盘尺寸异常（宽或高 < 最小值）
- PKG002 不同网络的焊盘重叠（短路风险，阻断）
- SILK001 丝印侵入焊盘（警告；超出间距要求）
- SILK002 丝印越出板框（阻断，制造会被裁切）
"""
from __future__ import annotations

from typing import Any

from ..types import Finding, Severity

MIL_TO_MM = 0.0254

DEFAULT_PARAMS = {
    "min_pad_mil": 6.0,          # ≈0.15mm 最小可制造焊盘
    "silk_pad_gap_mil": 5.0,     # 丝印到焊盘最小间距
    "silk_edge_gap_mil": 8.0,    # 丝印到板框最小间距
}


def _pad_rect(pad: dict[str, Any]) -> tuple[float, float, float, float] | None:
    x, y = pad.get("x"), pad.get("y")
    w = pad.get("w") or 0
    h = pad.get("h") or 0
    if x is None or y is None or not w or not h:
        return None
    return (float(x) - w / 2, float(y) - h / 2, float(x) + w / 2, float(y) + h / 2)


def _rects_overlap(a, b, gap=0.0) -> bool:
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])


def _point_in_polygon(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            xin = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if px < xin:
                inside = not inside
    return inside


def _bbox_of(item: dict[str, Any]) -> tuple[float, float, float, float] | None:
    """丝印图元包围盒：支持 line（x1y1x2y2）与 text/point（x,y 加可选宽高）。"""
    if "x1" in item and "x2" in item:
        xs = (float(item["x1"]), float(item["x2"]))
        ys = (float(item["y1"]), float(item["y2"]))
        return (min(xs), min(ys), max(xs), max(ys))
    if "x" in item and "y" in item:
        w = float(item.get("w") or 0)
        h = float(item.get("h") or 0)
        x, y = float(item["x"]), float(item["y"])
        return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    return None


def check_geometry(pads: list[dict], silks: list[dict], outline: list[dict] | None,
                   params: dict | None = None) -> list[Finding]:
    p = {**DEFAULT_PARAMS, **(params or {})}
    findings: list[Finding] = []

    rects: list[tuple] = []
    for pad in pads:
        r = _pad_rect(pad)
        if r is None:
            continue
        w_mm = pad["w"] * MIL_TO_MM
        h_mm = pad["h"] * MIL_TO_MM
        # PKG001 尺寸异常
        if pad["w"] < p["min_pad_mil"] or pad["h"] < p["min_pad_mil"]:
            findings.append(Finding(
                rule_id="PKG001", severity=Severity.WARN,
                title=f"焊盘尺寸过小：{pad.get('name', '?')}",
                location=str(pad.get("designator", "")),
                detail=f"焊盘 {w_mm:.3f}×{h_mm:.3f}mm，低于常规可制造下限。",
                suggestion="按嘉立创工艺放大焊盘（常规 ≥0.3mm，特殊工艺需确认）。",
            ))
        rects.append((r, pad))

    # PKG002 不同网络焊盘重叠
    for i in range(len(rects)):
        ri, pi = rects[i]
        for j in range(i + 1, len(rects)):
            rj, pj = rects[j]
            net_i, net_j = pi.get("net"), pj.get("net")
            if net_i and net_j and net_i != net_j and _rects_overlap(ri, rj):
                findings.append(Finding(
                    rule_id="PKG002", severity=Severity.BLOCK,
                    title=f"不同网络焊盘重叠：{net_i} × {net_j}",
                    location=f"{pi.get('designator', '?')}/{pj.get('designator', '?')}",
                    detail="重叠即短路，转板前必须处理。",
                    suggestion="移动焊盘或调整封装；确认是否为设计意图（如共网络合并）。",
                ))

    # 丝印类
    gap = p["silk_pad_gap_mil"]
    for silk in silks:
        box = _bbox_of(silk)
        if box is None:
            continue
        label = str(silk.get("text") or silk.get("type") or "silk")
        for r, pad in rects:
            if _rects_overlap(box, r, gap=gap):
                findings.append(Finding(
                    rule_id="SILK001", severity=Severity.WARN,
                    title=f"丝印侵入焊盘：{label}",
                    location=str(pad.get("designator", "")),
                    detail=f"丝印与焊盘间距 < {gap * MIL_TO_MM:.2f}mm，影响外观与识别。",
                    suggestion="移动丝印或调整位置，保持与焊盘的间距。",
                ))
                break
        if outline and len(outline) >= 3:
            poly = [(float(pt["x"]), float(pt["y"])) for pt in outline if "x" in pt and "y" in pt]
            if poly and not all(_point_in_polygon(bx, by, poly) for bx, by in
                                [(box[0], box[1]), (box[2], box[1]), (box[0], box[3]), (box[2], box[3])]):
                findings.append(Finding(
                    rule_id="SILK002", severity=Severity.BLOCK,
                    title=f"丝印越出板框：{label}",
                    location=str(silk.get("text", ""))[:40],
                    detail="板外丝印制造时会被裁切或印到板外。",
                    suggestion="把丝印移回板框内，并保留到板边的安全间距。",
                ))
    return findings

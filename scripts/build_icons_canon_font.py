#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 PocketGull LLC & The PocketGull Project Authors
"""
PocketGull-Icons v4.200: Variable Iconography + 2-Spot COLR/CPAL Era Emojis (~27 KB WOFF2)
==========================================================================================
Built on the canonical PocketGull 1000 UPM Metric Parity Contract:
  UPM=1000 | Ascender=1069 | Descender=-293 | CapHeight=714 | x-Height=536 | BASE v1.0

Includes:
  1. Compact GF Latin Core + Braille 256 (inherited from PocketGull-Regular, 0 dup nodes)
     plus OpenType `feature liga` substitutions so plain ASCII icon names render directly!
  2. 60 Clean-Room Monochrome Icons (U+E500..U+E53B, `currentColor`):
       - Group 1 (U+E500..E517): 24 BrandDesk Archetype Marks (replacing Material Symbols CDN)
       - Group 2 (U+E518..E523): 12 Print, Substrate & Workbench UI Icons
       - Group 3 (U+E524..E52F): 12 Brand Crest & PocketGull Display Emblem Primitives
       - Group 4 (U+E530..E53B): 12 Optimization Power Pillars, Pod Tiers & Regime Badges
  3. 14 Two-Spot COLR v0 + CPAL Era Emojis (U+E540..U+E54D, `era_1790`..`era_2090` + `era_live`):
       - Primary `0xFFFF` currentColor silhouette + spot accent (Workshop Gold / Parchment Brass / 1-Ink)
  4. 26 Direct Unicode Emoji `cmap` Aliases (Format 4 + Format 12 SMP)
  5. Continuous OpenType Variable Axes (`fvar` + `STAT` + `gvar` + `HVAR`, locked 800u 0-CLS):
       - `wght` (300..400..700): Helmholtz 385 Anti-Halation <-> Shop Heavy
       - `THRM` (0..1): 203 DPI Thermal Head Inset & Open-Counter Relief
"""
from __future__ import annotations

import array
import copy
import math
import os
import shutil
from pathlib import Path
from typing import Dict, List, Set, Tuple

import ots
import pathops
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._f_v_a_r import Axis, NamedInstance
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables._g_v_a_r import TupleVariation
from fontTools.varLib.builder import buildVarStore
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC_REG = ROOT / "fonts" / "ttf" / "PocketGull-Regular.ttf"
OUT_TTF = ROOT / "fonts" / "ttf" / "PocketGull-Icons.ttf"
OUT_WOFF2 = ROOT / "fonts" / "woff2" / "PocketGull-Icons.woff2"
PROOF_PNG = ROOT / "private" / "pocketgull_icons_60_proof.png"
VF_PROOF_PNG = ROOT / "private" / "pocketgull_icons_vf_colr_proof.png"

GF_LATIN_CORE = (
    list(range(32, 127))
    + [
        0x00A0, 0x00A1, 0x00A2, 0x00A3, 0x00A4, 0x00A5, 0x00A6, 0x00A7, 0x00A8, 0x00A9,
        0x00AA, 0x00AB, 0x00AC, 0x00AE, 0x00AF, 0x00B0, 0x00B1, 0x00B2, 0x00B3, 0x00B4,
        0x00B5, 0x00B6, 0x00B7, 0x00B8, 0x00B9, 0x00BA, 0x00BB, 0x00BC, 0x00BD, 0x00BE,
        0x00BF,
    ]
    + list(range(0x00C0, 0x0100))
    + [
        0x0100, 0x0101, 0x0102, 0x0103, 0x0104, 0x0105, 0x0106, 0x0107, 0x010C, 0x010D,
        0x010E, 0x010F, 0x0110, 0x0111, 0x0112, 0x0113, 0x0118, 0x0119, 0x011A, 0x011B,
        0x0128, 0x0129, 0x012A, 0x012B, 0x012E, 0x012F, 0x0131, 0x0139, 0x013A, 0x013D,
        0x013E, 0x0141, 0x0142, 0x0143, 0x0144, 0x0147, 0x0148, 0x014C, 0x014D, 0x0150,
        0x0151, 0x0152, 0x0153, 0x0154, 0x0155, 0x0158, 0x0159, 0x015A, 0x015B, 0x015E,
        0x015F, 0x0160, 0x0161, 0x0162, 0x0163, 0x0164, 0x0165, 0x016A, 0x016B, 0x016E,
        0x016F, 0x0170, 0x0171, 0x0178, 0x0179, 0x017A, 0x017B, 0x017C, 0x017D, 0x017E,
        0x2010, 0x2013, 0x2014, 0x2018, 0x2019, 0x201A, 0x201C, 0x201D, 0x201E, 0x2022,
        0x2026, 0x2039, 0x203A, 0x2044, 0x20AC, 0x2212,
    ]
    + list(range(0x2800, 0x2900))
)


def _signed_area(pts: List[Tuple[float, float]]) -> float:
    n = len(pts)
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))


def _poly(pts: List[Tuple[float, float]]) -> pathops.Path:
    if _signed_area(pts) < 0:
        pts = list(reversed(pts))
    p = pathops.Path()
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    p.close()
    return p


def _rect(x0: float, y0: float, x1: float, y1: float) -> pathops.Path:
    return _poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def _bar(p0: Tuple[float, float], p1: Tuple[float, float], w: float = 54.0) -> pathops.Path:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * (w * 0.5), dx / ln * (w * 0.5)
    return _poly([
        (p0[0] - nx, p0[1] - ny),
        (p1[0] - nx, p1[1] - ny),
        (p1[0] + nx, p1[1] + ny),
        (p0[0] + nx, p0[1] + ny),
    ])


def _disc(cx: float, cy: float, rx: float, ry: float | None = None) -> pathops.Path:
    ry = rx if ry is None else ry
    k = 0.5522847498307936
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo((cx + rx, cy))
    pen.curveTo((cx + rx, cy + ry * k), (cx + rx * k, cy + ry), (cx, cy + ry))
    pen.curveTo((cx - rx * k, cy + ry), (cx - rx, cy + ry * k), (cx - rx, cy))
    pen.curveTo((cx - rx, cy - ry * k), (cx - rx * k, cy - ry), (cx, cy - ry))
    pen.curveTo((cx + rx * k, cy - ry), (cx + rx, cy - ry * k), (cx + rx, cy))
    pen.closePath()
    return p


def _round_rect(x0: float, y0: float, x1: float, y1: float, r: float = 48.0) -> pathops.Path:
    r = min(r, abs(x1 - x0) * 0.45, abs(y1 - y0) * 0.45)
    return _poly([
        (x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
        (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r),
    ])


def _cubic_stroke(
    segs: List[Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float], Tuple[float, float]]],
    w: float = 54.0,
    steps: int = 12,
) -> pathops.Path:
    pts: List[Tuple[float, float]] = []
    for si, (p0, p1, p2, p3) in enumerate(segs):
        k0 = 0 if si == 0 else 1
        for k in range(k0, steps + 1):
            t = k / float(steps)
            mt = 1.0 - t
            x = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
            y = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
            pts.append((x, y))
    parts: List[pathops.Path] = []
    rad = w * 0.5
    for idx, pt in enumerate(pts):
        parts.append(_disc(pt[0], pt[1], rad))
        if idx < len(pts) - 1:
            parts.append(_bar(pt, pts[idx + 1], w))
    out = pathops.Path()
    pathops.union(parts, out.getPen())
    return out


def _star_poly(cx: float, cy: float, r_out: float, r_in: float, n: int, rot_deg: float = 90.0) -> pathops.Path:
    pts: List[Tuple[float, float]] = []
    rot = math.radians(rot_deg)
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = rot + math.pi * i / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return _poly(pts)


def _reg_poly(cx: float, cy: float, r: float, n: int, rot_deg: float = 90.0) -> pathops.Path:
    rot = math.radians(rot_deg)
    return _poly([(cx + r * math.cos(rot + 2 * math.pi * i / n), cy + r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)])


def _clean_ttglyph(gl) -> object:
    if gl.numberOfContours <= 0:
        return gl
    coords = [(int(round(x)), int(round(y))) for (x, y) in gl.coordinates]
    flags = [f & 0x3F for f in gl.flags]
    ends = list(gl.endPtsOfContours)
    new_c: List[Tuple[int, int]] = []
    new_f: List[int] = []
    new_e: List[int] = []
    start = 0
    for end in ends:
        d_pts: List[Tuple[int, int]] = []
        d_fl: List[int] = []
        for pt, fl in zip(coords[start : end + 1], flags[start : end + 1]):
            if d_pts and d_pts[-1] == pt:
                if fl & 0x01:
                    d_fl[-1] |= 0x01
                continue
            d_pts.append(pt)
            d_fl.append(fl)
        while len(d_pts) > 2 and d_pts[0] == d_pts[-1]:
            if d_fl[-1] & 0x01:
                d_fl[0] |= 0x01
            d_pts.pop()
            d_fl.pop()
        if len(d_pts) >= 3:
            new_c.extend(d_pts)
            new_f.extend(d_fl)
            new_e.append(len(new_c) - 1)
        start = end + 1
    out = TTGlyphPen(None).glyph()
    out.numberOfContours = len(new_e)
    if new_e:
        out.endPtsOfContours = new_e
        out.coordinates = GlyphCoordinates(new_c)
        xs = [x for (x, _) in new_c]
        ys = [y for (_, y) in new_c]
        xmin_v, xmax_v, ymin_v, ymax_v = min(xs), max(xs), min(ys), max(ys)
        for idx, (x, y) in enumerate(new_c):
            if x == xmin_v or x == xmax_v or y == ymin_v or y == ymax_v:
                new_f[idx] |= 0x01
        out.flags = array.array("B", new_f)
        out.recalcBounds(None)
    return out


def _compose(shapes: List[pathops.Path], holes: List[pathops.Path] | None = None) -> object:
    """Resolve solid UNION first, then strictly subtract flat solid holes (hole-safe in Skia pathops)."""
    builder = pathops.OpBuilder()
    for s in shapes:
        builder.add(s, pathops.PathOp.UNION)
    if holes:
        for h in holes:
            builder.add(h, pathops.PathOp.DIFFERENCE)
    merged = builder.resolve()
    tt_pen = TTGlyphPen(None)
    merged.draw(Cu2QuPen(tt_pen, max_err=1.2, reverse_direction=True))
    return _clean_ttglyph(tt_pen.glyph())


def _path_to_ttglyph(merged: pathops.Path) -> object:
    tt_pen = TTGlyphPen(None)
    merged.draw(Cu2QuPen(tt_pen, max_err=1.2, reverse_direction=True))
    return _clean_ttglyph(tt_pen.glyph())


def _involute_gear(
    cx: float,
    cy: float,
    r_root: float,
    r_tip: float,
    teeth: int = 12,
    rot_deg: float = 0.0,
    tooth_fill: float = 0.44,
    tip_taper: float = 0.62,
) -> pathops.Path:
    """Precision horological involute gear silhouette with >=48u root bridges."""
    pts: List[Tuple[float, float]] = []
    step = 2.0 * math.pi / teeth
    rot = math.radians(rot_deg)
    half_root = step * tooth_fill * 0.5
    half_tip = half_root * tip_taper
    for i in range(teeth):
        a = rot + i * step
        for ang, rad in (
            (a - half_root, r_root),
            (a - half_tip, r_tip),
            (a + half_tip, r_tip),
            (a + half_root, r_root),
        ):
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return _poly(pts)


def _compute_radial_deltas(
    gl,
    cx: float = 400.0,
    cy: float = 360.0,
    radial_scale: float = 0.0,
) -> List[Tuple[int, int]]:
    """Computes pure radial expansion/contraction gvar deltas around (cx, cy) for the IRIS axis."""
    if gl.numberOfContours <= 0:
        return [(0, 0), (0, 0), (0, 0), (0, 0)]
    coords = list(gl.coordinates)
    deltas = []
    for x, y in coords:
        dx = x - cx
        dy = y - cy
        deltas.append((int(round(dx * radial_scale)), int(round(dy * radial_scale))))
    return deltas + [(0, 0), (0, 0), (0, 0), (0, 0)]


def _build_crest_gear_3era() -> Dict[str, Tuple[object, object]]:
    """3-Era Mechanical-Optical Crest Gear variants (2-Spot COLR v0: base ink + accent optical iris)."""
    cx, cy = 400.0, 360.0

    # Present (Default · 2026 Swiss/Ulm): 12-tooth involute bezel + cardinal vernier ticks + optical iris ring & pivot
    b_pres = pathops.OpBuilder()
    b_pres.add(_involute_gear(cx, cy, 224.0, 294.0, teeth=12, rot_deg=15.0, tooth_fill=0.46, tip_taper=0.64), pathops.PathOp.UNION)
    b_pres.add(_disc(cx, cy, 170.0), pathops.PathOp.DIFFERENCE)
    b_pres.add(_bar((cx, cy + 132), (cx, cy + 206), 32), pathops.PathOp.UNION)
    b_pres.add(_bar((cx, cy - 132), (cx, cy - 206), 32), pathops.PathOp.UNION)
    b_pres.add(_bar((cx + 132, cy), (cx + 206, cy), 32), pathops.PathOp.UNION)
    b_pres.add(_bar((cx - 132, cy), (cx - 206, cy), 32), pathops.PathOp.UNION)
    b_pres.add(_disc(cx, cy, 146.0), pathops.PathOp.DIFFERENCE)
    pres_base = _path_to_ttglyph(b_pres.resolve())

    b_pa = pathops.OpBuilder()
    b_pa.add(_disc(cx, cy, 130.0), pathops.PathOp.UNION)
    b_pa.add(_disc(cx, cy, 86.0), pathops.PathOp.DIFFERENCE)
    b_pa.add(_disc(cx, cy, 38.0), pathops.PathOp.UNION)
    pres_acc = _path_to_ttglyph(b_pa.resolve())

    # Past (ss01 · 1790-1935 Archival Brass): 16-tooth fine clockwork bezel + double engraved ring + compass crosshairs
    b_pb = pathops.OpBuilder()
    b_pb.add(_involute_gear(cx, cy, 236.0, 294.0, teeth=16, rot_deg=11.25, tooth_fill=0.44, tip_taper=0.58), pathops.PathOp.UNION)
    b_pb.add(_disc(cx, cy, 200.0), pathops.PathOp.DIFFERENCE)
    b_pb.add(_disc(cx, cy, 174.0), pathops.PathOp.UNION)
    b_pb.add(_disc(cx, cy, 148.0), pathops.PathOp.DIFFERENCE)
    b_pb.add(_bar((cx, cy - 200), (cx, cy + 200), 26), pathops.PathOp.UNION)
    b_pb.add(_bar((cx - 200, cy), (cx + 200, cy), 26), pathops.PathOp.UNION)
    b_pb.add(_disc(cx, cy, 122.0), pathops.PathOp.DIFFERENCE)
    past_base = _path_to_ttglyph(b_pb.resolve())

    b_pacc = pathops.OpBuilder()
    b_pacc.add(_star_poly(cx, cy, 124.0, 62.0, 4, 90.0), pathops.PathOp.UNION)
    b_pacc.add(_disc(cx, cy, 52.0), pathops.PathOp.DIFFERENCE)
    b_pacc.add(_disc(cx, cy, 34.0), pathops.PathOp.UNION)
    past_acc = _path_to_ttglyph(b_pacc.resolve())

    # Future (ss02 · 2045-2090 Segmented Orbital Vernier): 12-tooth machined bezel with 4 diagonal slots + hex aperture iris
    b_fb = pathops.OpBuilder()
    b_fb.add(_involute_gear(cx, cy, 234.0, 292.0, teeth=12, rot_deg=0.0, tooth_fill=0.42, tip_taper=0.70), pathops.PathOp.UNION)
    b_fb.add(_disc(cx, cy, 182.0), pathops.PathOp.DIFFERENCE)
    for ang in (45.0, 135.0, 225.0, 315.0):
        rad = math.radians(ang)
        p0 = (cx + 150.0 * math.cos(rad), cy + 150.0 * math.sin(rad))
        p1 = (cx + 260.0 * math.cos(rad), cy + 260.0 * math.sin(rad))
        b_fb.add(_bar(p0, p1, 34.0), pathops.PathOp.DIFFERENCE)
    fut_base = _path_to_ttglyph(b_fb.resolve())

    b_facc = pathops.OpBuilder()
    b_facc.add(_reg_poly(cx, cy, 140.0, 6, 30.0), pathops.PathOp.UNION)
    b_facc.add(_reg_poly(cx, cy, 90.0, 6, 0.0), pathops.PathOp.DIFFERENCE)
    b_facc.add(_disc(cx, cy, 36.0), pathops.PathOp.UNION)
    fut_acc = _path_to_ttglyph(b_facc.resolve())

    return {
        "default": (pres_base, pres_acc),
        "ss01": (past_base, past_acc),
        "ss02": (fut_base, fut_acc),
    }


# 60 Ordered Sovereign Icon Specifications: (ligature_name, shapes, holes)
def _build_60_icons() -> List[Tuple[str, int, object]]:
    W = 54.0
    specs: List[Tuple[str, List[pathops.Path], List[pathops.Path]]] = [
        # --- Group 1: 24 BrandDesk Archetype Marks (U+E500..U+E517) ---
        ("balance", [
            _rect(373, 120, 427, 620), _rect(240, 100, 560, 154), _bar((140, 560), (660, 560), 48),
            _bar((160, 560), (110, 340), 34), _bar((160, 560), (250, 340), 34), _poly([(90, 340), (270, 340), (240, 270), (120, 270)]),
            _bar((640, 560), (550, 340), 34), _bar((640, 560), (690, 340), 34), _poly([(530, 340), (710, 340), (680, 270), (560, 270)]),
        ], []),
        ("bolt", [_poly([(440, 660), (180, 355), (370, 355), (310, 80), (620, 405), (420, 405)])], []),
        ("air", [
            _cubic_stroke([((110, 510), (290, 510), (490, 510), (580, 510)), ((580, 510), (650, 510), (650, 610), (565, 610))], 48),
            _rect(100, 336, 675, 388),
            _cubic_stroke([((140, 210), (310, 210), (470, 210), (540, 210)), ((540, 210), (610, 210), (610, 110), (525, 110))], 48),
        ], []),
        ("diamond", [_poly([(220, 610), (580, 610), (690, 455), (400, 105), (110, 455)])], [
            _poly([(245, 555), (555, 555), (610, 465), (190, 465)]),
            _poly([(205, 420), (595, 420), (400, 190)]),
        ]),
        ("celebration", [
            _poly([(110, 110), (260, 520), (520, 260)]),
            _star_poly(540, 550, 82, 32, 4, 45), _disc(390, 590, 38), _disc(620, 360, 38),
        ], []),
        ("local_fire_department", [
            _cubic_stroke([((400, 100), (200, 100), (160, 340), (360, 510)), ((360, 510), (440, 575), (445, 645), (400, 665))], 92),
            _cubic_stroke([((400, 100), (610, 100), (645, 360), (440, 535)), ((440, 535), (410, 560), (390, 625), (400, 665))], 92),
            _disc(400, 260, 185, 195),
        ], [_disc(400, 235, 86, 105)]),
        ("eco", [
            _cubic_stroke([((160, 130), (160, 500), (420, 630), (640, 610)), ((640, 610), (650, 330), (470, 130), (160, 130))], 110),
            _bar((120, 100), (470, 430), 46),
        ], [_poly([(245, 240), (390, 450), (550, 520), (500, 320)])]),
        ("settings_input_component", [
            _rect(195, 100, 250, 640), _rect(130, 240, 315, 340),
            _rect(373, 100, 428, 640), _rect(308, 420, 493, 520),
            _rect(550, 100, 605, 640), _rect(485, 220, 670, 320),
        ], []),
        ("visibility_off", [
            _disc(400, 360, 280, 170),
            _bar((120, 130), (680, 590), 56),
        ], [
            _disc(400, 360, 185, 95),
            _bar((120, 185), (680, 645), 34),
        ]),
        ("history", [
            _disc(400, 360, 265),
            _poly([(105, 430), (265, 445), (175, 575)]),
            _bar((400, 350), (400, 490), 42),
            _bar((390, 350), (495, 350), 42),
        ], [
            _disc(400, 360, 198),
            _rect(85, 250, 275, 420),
        ]),
        ("rocket_launch", [
            _poly([(240, 210), (480, 590), (630, 620), (600, 470), (320, 140)]),
            _poly([(180, 310), (310, 380), (260, 240)]),
            _poly([(380, 160), (460, 290), (490, 140)]),
            _bar((130, 110), (225, 205), 48),
        ], [_disc(475, 455, 54)]),
        ("architecture", [
            _disc(400, 595, 68),
            _bar((400, 580), (180, 105), 54), _bar((400, 580), (620, 105), 54),
            _bar((210, 285), (590, 285), 42),
        ], [_disc(400, 595, 26)]),
        ("self_improvement", [
            _disc(400, 565, 68),
            _poly([(400, 455), (275, 265), (525, 265)]),
            _cubic_stroke([((140, 160), (270, 240), (530, 240), (660, 160))], 66),
        ], []),
        ("grid_view", [
            _round_rect(120, 390, 365, 630, 34), _round_rect(435, 390, 680, 630, 34),
            _round_rect(120, 95, 365, 335, 34), _round_rect(435, 95, 680, 335, 34),
        ], []),
        ("factory", [
            _rect(120, 100, 680, 370),
            _poly([(120, 370), (120, 510), (310, 370)]),
            _poly([(310, 370), (310, 510), (500, 370)]),
            _rect(545, 370, 645, 635),
        ], [_rect(200, 175, 295, 275), _rect(365, 175, 460, 275), _rect(530, 175, 615, 275)]),
        ("cloud", [
            _disc(265, 295, 145), _disc(415, 395, 165), _disc(555, 285, 130), _rect(250, 150, 565, 310),
        ], []),
        ("speed", [
            _disc(400, 290, 280),
            _rect(110, 80, 690, 225),
            _bar((400, 275), (565, 465), 48),
            _disc(400, 275, 52),
        ], [_disc(400, 290, 208)]),
        ("minimize", [
            _rect(120, 325, 680, 395), _rect(368, 220, 432, 500),
        ], []),
        ("account_balance", [
            _poly([(110, 475), (690, 475), (400, 650)]),
            _rect(155, 180, 235, 445), _rect(360, 180, 440, 445), _rect(565, 180, 645, 445),
            _rect(105, 100, 695, 165),
        ], []),
        ("child_care", [
            _disc(400, 360, 245), _disc(160, 405, 78), _disc(640, 405, 78),
        ], [
            _disc(315, 400, 36), _disc(485, 400, 36),
            _cubic_stroke([((295, 280), (345, 200), (455, 200), (505, 280))], 44),
        ]),
        ("school", [
            _poly([(95, 440), (400, 610), (705, 440), (400, 270)]),
            _poly([(215, 275), (215, 145), (400, 85), (585, 145), (585, 275), (400, 200)]),
            _rect(635, 175, 685, 435),
        ], []),
        ("stream", [
            _star_poly(400, 360, 295, 92, 4, 0),
            _star_poly(400, 360, 235, 68, 4, 45),
        ], [_disc(400, 360, 56)]),
        ("filter_vintage", [
            _disc(400, 550, 105), _disc(400, 170, 105),
            _disc(565, 455, 105), _disc(235, 455, 105),
            _disc(565, 265, 105), _disc(235, 265, 105),
        ], [_disc(400, 360, 74)]),
        ("smart_toy", [
            _rect(374, 520, 426, 615), _disc(400, 635, 52),
            _round_rect(140, 130, 660, 525, 56),
        ], [_disc(290, 360, 56), _disc(510, 360, 56), _rect(285, 195, 515, 245)]),

        # --- Group 2: 12 Print, Substrate & Workbench UI Icons (U+E518..U+E523) ---
        ("print", [
            _rect(225, 470, 575, 640), _round_rect(110, 230, 690, 455, 42), _rect(225, 90, 575, 255),
        ], [_rect(265, 145, 535, 185), _rect(265, 215, 465, 245), _disc(595, 375, 30)]),
        ("download", [
            _rect(355, 295, 445, 645), _poly([(215, 330), (585, 330), (400, 155)]),
            _rect(130, 95, 670, 155), _rect(130, 95, 190, 265), _rect(610, 95, 670, 265),
        ], []),
        ("lock", [], []),
        ("palette", [
            _disc(390, 375, 275, 240),
            _disc(530, 455, 125, 110),
            _disc(245, 290, 140, 135),
        ], [
            _disc(585, 215, 138, 112),
            _disc(235, 395, 40),
            _disc(325, 515, 40),
            _disc(465, 525, 40),
            _disc(565, 435, 40),
            _disc(325, 215, 54),
        ]),
        ("layers", [
            _poly([(400, 640), (685, 495), (400, 355), (115, 495)]),
            _bar((135, 355), (400, 215), 50), _bar((400, 215), (665, 355), 50),
            _bar((135, 225), (400, 85), 50),  _bar((400, 85),  (665, 225), 50),
        ], []),
        ("tune", [
            _rect(115, 525, 685, 575), _rect(235, 470, 335, 630),
            _rect(115, 335, 685, 385), _rect(485, 280, 585, 440),
            _rect(115, 145, 685, 195), _rect(285, 90, 385, 250),
        ], []),
        ("auto_awesome", [
            _star_poly(350, 365, 265, 78, 4, 0),
            _star_poly(615, 560, 105, 34, 4, 0),
            _star_poly(605, 175, 85, 28, 4, 0),
        ], []),
        ("verified", [
            _star_poly(400, 360, 290, 225, 8, 22.5),
        ], [_bar((255, 350), (365, 235), 56), _bar((350, 235), (560, 465), 56)]),
        ("thermal", [
            _poly([(180, 110), (255, 170), (325, 110), (400, 170), (475, 110), (545, 170), (620, 110), (620, 635), (180, 635)]),
        ], [_rect(260, 480, 540, 540), _rect(260, 365, 540, 425), _rect(260, 250, 455, 310)]),
        ("eink", [
            _round_rect(145, 90, 655, 635, 40),
        ], [_rect(210, 175, 382, 570), _rect(418, 175, 590, 570), _disc(400, 128, 22)]),
        ("oled", [
            _disc(375, 345, 255), _star_poly(635, 545, 92, 32, 4, 0),
        ], [_disc(495, 410, 215)]),
        ("cotton", [
            _round_rect(165, 95, 635, 625, 32),
            _poly([(455, 625), (635, 445), (455, 445)]),
            _rect(265, 315, 535, 365),
            _rect(265, 205, 465, 255),
        ], [_rect(225, 165, 575, 555), _poly([(485, 635), (645, 475), (645, 635)])]),

        # --- Group 3: 12 Brand Crest & PocketGull Display Emblem Primitives (U+E524..U+E52F) ---
        ("crest_shield", [
            _poly([(155, 625), (645, 625), (645, 325), (400, 85), (155, 325)]),
        ], [_poly([(225, 555), (575, 555), (575, 355), (400, 175), (225, 355)])]),
        ("crest_gear", [
            _star_poly(400, 360, 295, 210, 8, 22.5),
            _disc(400, 360, 225),
        ], [_disc(400, 360, 95)]),
        ("crest_sun", [
            _disc(400, 240, 155),
            _rect(115, 165, 685, 220),
            _bar((400, 445), (400, 625), 50),
            _bar((225, 385), (125, 515), 48), _bar((575, 385), (675, 515), 48),
            _bar((300, 425), (245, 585), 48), _bar((500, 425), (555, 585), 48),
        ], [_disc(400, 240, 76)]),
        ("crest_crown", [
            _poly([(120, 200), (145, 560), (290, 350), (400, 610), (510, 350), (655, 560), (680, 200)]),
            _rect(120, 110, 680, 175),
        ], []),
        ("crest_compass", [
            _disc(400, 360, 275),
        ], [
            _disc(400, 360, 210),
            # re-add compass diamond inside via separate star
        ]),
        ("crest_anvil", [
            _poly([(95, 520), (665, 520), (665, 430), (545, 380), (545, 215), (620, 130), (195, 130), (275, 215), (275, 365)]),
        ], []),
        ("crest_leaf", [
            _cubic_stroke([((370, 120), (190, 180), (150, 420), (285, 600))], 88),
            _cubic_stroke([((430, 120), (610, 180), (650, 420), (515, 600))], 88),
            _rect(355, 95, 445, 195),
        ], [_disc(235, 360, 40), _disc(565, 360, 40)]),
        ("crest_wave", [
            _cubic_stroke([((105, 450), (225, 595), (345, 315), (470, 450)), ((470, 450), (555, 540), (630, 520), (695, 440))], 66),
            _cubic_stroke([((105, 240), (225, 385), (345, 105), (470, 240)), ((470, 240), (555, 330), (630, 310), (695, 230))], 66),
        ], []),
        ("crest_hex", [
            _reg_poly(400, 360, 290, 6, 30.0),
        ], [
            _reg_poly(400, 360, 200, 6, 30.0),
            # solid inner badge will be added right after or inverted: keep inner hex + triangle cutout!
        ]),
        ("crest_arch", [
            _disc(400, 425, 225), _rect(175, 105, 625, 425),
        ], [_disc(400, 420, 130), _rect(270, 105, 530, 420)]),
        ("crest_bolt", [
            _reg_poly(400, 360, 285, 6, 30.0),
        ], [_disc(400, 360, 118)]),
        ("crest_seal", [
            _disc(400, 360, 280),
        ], [_disc(400, 360, 205), _rect(145, 332, 655, 388)]),

        # --- Group 4: 12 Optimization Power Pillars, Pod Tiers & Regime Badges (U+E530..U+E53B) ---
        ("pillar_growth", [
            _rect(135, 95, 245, 235),
            _rect(315, 95, 425, 325),
            _rect(495, 95, 605, 420),
            _bar((155, 355), (565, 575), 48),
            _poly([(455, 610), (645, 625), (590, 475)]),
        ], []),
        ("pillar_torque", [], []),
        ("pillar_friction", [
            _rect(115, 470, 685, 550),
            _poly([(180, 470), (260, 470), (220, 385)]),
            _poly([(360, 470), (440, 470), (400, 385)]),
            _poly([(540, 470), (620, 470), (580, 385)]),
            _rect(115, 170, 685, 250),
            _poly([(270, 250), (350, 250), (310, 335)]),
            _poly([(450, 250), (530, 250), (490, 335)]),
        ], []),
        ("pillar_asset", [
            _rect(120, 100, 680, 175),
            _poly([(175, 215), (625, 215), (595, 305), (205, 305)]),
            _poly([(215, 345), (585, 345), (555, 435), (245, 435)]),
            _poly([(255, 475), (545, 475), (515, 565), (285, 565)]),
        ], []),
        ("pillar_human", [
            _disc(400, 555, 86),
            _poly([(225, 150), (575, 150), (540, 420), (260, 420)]),
            _bar((225, 290), (115, 430), 54),
            _bar((575, 290), (685, 430), 54),
        ], []),
        ("pod_solo", [], []),
        ("pod_golden", [], []),
        ("pod_friction", [
            _disc(400, 600, 62), _disc(608, 480, 62), _disc(608, 240, 62),
            _disc(400, 120, 62), _disc(192, 240, 62), _disc(192, 480, 62),
            _bar((400, 600), (608, 480), 38), _bar((608, 480), (608, 240), 38),
            _bar((608, 240), (400, 120), 38), _bar((400, 120), (192, 240), 38),
            _bar((192, 240), (192, 480), 38), _bar((192, 480), (400, 600), 38),
            _bar((400, 600), (400, 120), 38), _bar((608, 480), (192, 240), 38),
            _bar((608, 240), (192, 480), 38),
        ], []),
        ("pod_federated", [], []),
        ("tier_crunch", [
            _rect(120, 100, 680, 160),
            _bar((145, 580), (345, 420), 56),
            _bar((345, 420), (435, 490), 56),
            _bar((435, 490), (605, 280), 56),
            _poly([(495, 275), (655, 215), (635, 385)]),
        ], []),
        ("tier_tension", [
            _poly([(325, 115), (475, 115), (400, 265)]),
            _bar((120, 315), (680, 315), 58),
            _rect(125, 355, 255, 455),
            _rect(545, 355, 675, 455),
            _reg_poly(400, 520, 105, 4, 45.0),
        ], [_reg_poly(400, 520, 46, 4, 45.0)]),
        ("tier_abundance", [
            _disc(400, 360, 130),
            _bar((400, 535), (400, 650), 54), _bar((400, 185), (400, 70), 54),
            _bar((575, 360), (690, 360), 54), _bar((225, 360), (110, 360), 54),
            _bar((524, 484), (610, 570), 50), _bar((276, 236), (190, 150), 50),
            _bar((524, 236), (610, 150), 50), _bar((276, 484), (190, 570), 50),
        ], [_disc(400, 360, 54)]),
    ]

    # Fix crest_compass & crest_hex so center emblems are positive solids!
    comp_ring = pathops.Path()
    pathops.difference([_disc(400, 360, 275)], [_disc(400, 360, 212)], comp_ring.getPen())
    specs_out: List[Tuple[str, int, object]] = []
    for idx, (name, shapes, holes) in enumerate(specs):
        cp = 0xE500 + idx
        if name == "crest_compass":
            ring_b = pathops.OpBuilder()
            ring_b.add(_disc(400, 360, 275), pathops.PathOp.UNION)
            ring_b.add(_disc(400, 360, 208), pathops.PathOp.DIFFERENCE)
            ring_b.add(_star_poly(400, 360, 185, 55, 4, 45), pathops.PathOp.UNION)
            ring_b.add(_disc(400, 360, 28), pathops.PathOp.DIFFERENCE)
            m = ring_b.resolve()
            tp = TTGlyphPen(None)
            m.draw(Cu2QuPen(tp, max_err=1.2, reverse_direction=True))
            gl = _clean_ttglyph(tp.glyph())
        elif name == "history":
            hb = pathops.OpBuilder()
            hb.add(_disc(400, 360, 265), pathops.PathOp.UNION)
            hb.add(_disc(400, 360, 198), pathops.PathOp.DIFFERENCE)
            hb.add(_rect(85, 250, 275, 420), pathops.PathOp.DIFFERENCE)
            hb.add(_poly([(105, 430), (265, 445), (175, 575)]), pathops.PathOp.UNION)
            hb.add(_bar((400, 345), (400, 485), 44), pathops.PathOp.UNION)
            hb.add(_bar((390, 350), (495, 350), 44), pathops.PathOp.UNION)
            m = hb.resolve()
            tp = TTGlyphPen(None)
            m.draw(Cu2QuPen(tp, max_err=1.2, reverse_direction=True))
            gl = _clean_ttglyph(tp.glyph())
        elif name == "speed":
            spb = pathops.OpBuilder()
            spb.add(_disc(400, 290, 280), pathops.PathOp.UNION)
            spb.add(_disc(400, 290, 208), pathops.PathOp.DIFFERENCE)
            spb.add(_rect(110, 80, 690, 225), pathops.PathOp.DIFFERENCE)
            spb.add(_bar((400, 275), (555, 455), 48), pathops.PathOp.UNION)
            spb.add(_disc(400, 275, 54), pathops.PathOp.UNION)
            m = spb.resolve()
            tp = TTGlyphPen(None)
            m.draw(Cu2QuPen(tp, max_err=1.2, reverse_direction=True))
            gl = _clean_ttglyph(tp.glyph())
        elif name == "oled":
            ob = pathops.OpBuilder()
            ob.add(_disc(365, 340, 250), pathops.PathOp.UNION)
            ob.add(_disc(485, 405, 210), pathops.PathOp.DIFFERENCE)
            ob.add(_star_poly(615, 540, 105, 34, 4, 0), pathops.PathOp.UNION)
            m = ob.resolve()
            tp = TTGlyphPen(None)
            m.draw(Cu2QuPen(tp, max_err=1.2, reverse_direction=True))
            gl = _clean_ttglyph(tp.glyph())
        elif name == "cotton":
            cb = pathops.OpBuilder()
            cb.add(_round_rect(165, 95, 635, 625, 32), pathops.PathOp.UNION)
            cb.add(_rect(225, 165, 575, 555), pathops.PathOp.DIFFERENCE)
            cb.add(_poly([(485, 635), (645, 475), (645, 635)]), pathops.PathOp.DIFFERENCE)
            cb.add(_poly([(455, 625), (635, 445), (455, 445)]), pathops.PathOp.UNION)
            cb.add(_rect(275, 330, 525, 375), pathops.PathOp.UNION)
            cb.add(_rect(275, 225, 455, 270), pathops.PathOp.UNION)
            m = cb.resolve()
            tp = TTGlyphPen(None)
            m.draw(Cu2QuPen(tp, max_err=1.2, reverse_direction=True))
            gl = _clean_ttglyph(tp.glyph())
        elif name == "crest_hex":
            hb = pathops.OpBuilder()
            hb.add(_reg_poly(400, 360, 290, 6, 30.0), pathops.PathOp.UNION)
            hb.add(_reg_poly(400, 360, 205, 6, 30.0), pathops.PathOp.DIFFERENCE)
            hb.add(_reg_poly(400, 360, 130, 3, 90.0), pathops.PathOp.UNION)
            m = hb.resolve()
            tp = TTGlyphPen(None)
            m.draw(Cu2QuPen(tp, max_err=1.2, reverse_direction=True))
            gl = _clean_ttglyph(tp.glyph())
        elif name == "lock":
            lb = pathops.OpBuilder()
            lb.add(_disc(400, 505, 150), pathops.PathOp.UNION)
            lb.add(_rect(250, 370, 550, 505), pathops.PathOp.UNION)
            lb.add(_disc(400, 505, 86), pathops.PathOp.DIFFERENCE)
            lb.add(_rect(314, 370, 486, 505), pathops.PathOp.DIFFERENCE)
            lb.add(_round_rect(175, 95, 625, 395, 42), pathops.PathOp.UNION)
            lb.add(_disc(400, 270, 48), pathops.PathOp.DIFFERENCE)
            lb.add(_rect(374, 165, 426, 270), pathops.PathOp.DIFFERENCE)
            m = lb.resolve()
            tp = TTGlyphPen(None)
            m.draw(Cu2QuPen(tp, max_err=1.2, reverse_direction=True))
            gl = _clean_ttglyph(tp.glyph())
        elif name == "crest_seal":
            sb = pathops.OpBuilder()
            sb.add(_disc(400, 360, 280), pathops.PathOp.UNION)
            sb.add(_disc(400, 360, 212), pathops.PathOp.DIFFERENCE)
            sb.add(_disc(400, 360, 145), pathops.PathOp.UNION)
            sb.add(_rect(175, 336, 625, 384), pathops.PathOp.DIFFERENCE)
            m = sb.resolve()
            tp = TTGlyphPen(None)
            m.draw(Cu2QuPen(tp, max_err=1.2, reverse_direction=True))
            gl = _clean_ttglyph(tp.glyph())
        elif name == "pillar_torque":
            tb = pathops.OpBuilder()
            tb.add(_disc(400, 360, 275), pathops.PathOp.UNION)
            tb.add(_disc(400, 360, 200), pathops.PathOp.DIFFERENCE)
            tb.add(_rect(85, 325, 225, 395), pathops.PathOp.DIFFERENCE)
            tb.add(_rect(575, 325, 715, 395), pathops.PathOp.DIFFERENCE)
            tb.add(_poly([(520, 550), (675, 515), (615, 375)]), pathops.PathOp.UNION)
            tb.add(_poly([(280, 170), (125, 205), (185, 345)]), pathops.PathOp.UNION)
            tb.add(_reg_poly(400, 360, 128, 6, 30.0), pathops.PathOp.UNION)
            tb.add(_disc(400, 360, 52), pathops.PathOp.DIFFERENCE)
            m = tb.resolve()
            tp = TTGlyphPen(None)
            m.draw(Cu2QuPen(tp, max_err=1.2, reverse_direction=True))
            gl = _clean_ttglyph(tp.glyph())
        elif name == "pod_solo":
            psb = pathops.OpBuilder()
            psb.add(_disc(400, 360, 275), pathops.PathOp.UNION)
            psb.add(_disc(400, 360, 210), pathops.PathOp.DIFFERENCE)
            psb.add(_disc(400, 445, 58), pathops.PathOp.UNION)
            psb.add(_poly([(285, 225), (515, 225), (485, 360), (315, 360)]), pathops.PathOp.UNION)
            m = psb.resolve()
            tp = TTGlyphPen(None)
            m.draw(Cu2QuPen(tp, max_err=1.2, reverse_direction=True))
            gl = _clean_ttglyph(tp.glyph())
        elif name == "pod_golden":
            pgb = pathops.OpBuilder()
            for nx, ny in [(215, 515), (585, 515), (215, 205), (585, 205)]:
                pgb.add(_disc(nx, ny, 76), pathops.PathOp.UNION)
            pgb.add(_bar((215, 515), (585, 515), 50), pathops.PathOp.UNION)
            pgb.add(_bar((215, 205), (585, 205), 50), pathops.PathOp.UNION)
            pgb.add(_bar((215, 515), (215, 205), 50), pathops.PathOp.UNION)
            pgb.add(_bar((585, 515), (585, 205), 50), pathops.PathOp.UNION)
            pgb.add(_bar((215, 515), (585, 205), 48), pathops.PathOp.UNION)
            pgb.add(_bar((585, 515), (215, 205), 48), pathops.PathOp.UNION)
            pgb.add(_disc(400, 360, 96), pathops.PathOp.UNION)
            pgb.add(_disc(400, 360, 38), pathops.PathOp.DIFFERENCE)
            m = pgb.resolve()
            tp = TTGlyphPen(None)
            m.draw(Cu2QuPen(tp, max_err=1.2, reverse_direction=True))
            gl = _clean_ttglyph(tp.glyph())
        elif name == "pod_federated":
            pfb = pathops.OpBuilder()
            for cx, cy in [(195, 545), (605, 545), (195, 175), (605, 175)]:
                pfb.add(_reg_poly(cx, cy, 94, 4, 45.0), pathops.PathOp.UNION)
                pfb.add(_bar((cx, cy), (400, 360), 50), pathops.PathOp.UNION)
            pfb.add(_reg_poly(400, 360, 118, 4, 45.0), pathops.PathOp.UNION)
            pfb.add(_reg_poly(400, 360, 48, 4, 45.0), pathops.PathOp.DIFFERENCE)
            m = pfb.resolve()
            tp = TTGlyphPen(None)
            m.draw(Cu2QuPen(tp, max_err=1.2, reverse_direction=True))
            gl = _clean_ttglyph(tp.glyph())
        else:
            gl = _compose(shapes, holes)
        specs_out.append((name, cp, gl))
    return specs_out


def _build_14_era_icons() -> List[Tuple[str, int, object, object]]:
    """14 Two-Spot COLR v0 Era Emojis (U+E540..U+E54D): (name, cp, base_glyph, accent_glyph)."""
    specs: List[Tuple[str, object, object]] = []

    def add_simple(name: str, b_shapes, b_holes, a_shapes, a_holes):
        specs.append((name, _compose(b_shapes, b_holes), _compose(a_shapes, a_holes)))

    def finish(builder: pathops.OpBuilder) -> object:
        m = builder.resolve()
        tp = TTGlyphPen(None)
        m.draw(Cu2QuPen(tp, max_err=1.2, reverse_direction=True))
        return _clean_ttglyph(tp.glyph())

    # 1. era_1790 (Scroll + Gold Wax Seal)
    b = pathops.OpBuilder()
    b.add(_round_rect(175, 110, 625, 620, 32), pathops.PathOp.UNION)
    b.add(_rect(235, 180, 565, 550), pathops.PathOp.DIFFERENCE)
    b.add(_poly([(485, 630), (635, 480), (635, 630)]), pathops.PathOp.DIFFERENCE)
    b.add(_poly([(460, 620), (625, 455), (460, 455)]), pathops.PathOp.UNION)
    b.add(_rect(275, 365, 515, 410), pathops.PathOp.UNION)
    b.add(_rect(275, 275, 435, 320), pathops.PathOp.UNION)
    a = pathops.OpBuilder()
    a.add(_disc(525, 225, 86), pathops.PathOp.UNION)
    a.add(_poly([(475, 175), (525, 75), (575, 175)]), pathops.PathOp.UNION)
    a.add(_disc(525, 225, 34), pathops.PathOp.DIFFERENCE)
    specs.append(("era_1790", finish(b), finish(a)))

    # 2. era_1935 (WPA Pylon + Gold Lightning Bolt)
    add_simple(
        "era_1935",
        [
            _bar((185, 100), (315, 620), 54), _bar((615, 100), (485, 620), 54),
            _rect(145, 495, 655, 545), _rect(195, 330, 605, 380), _rect(125, 100, 675, 155),
        ],
        [],
        [_poly([(455, 640), (265, 390), (395, 390), (345, 155), (555, 425), (425, 425)])],
        [],
    )

    # 3. era_1945 (Drafting Columns + Gold Pediment)
    add_simple(
        "era_1945",
        [
            _rect(105, 100, 695, 165),
            _rect(155, 180, 235, 445), _rect(360, 180, 440, 445), _rect(565, 180, 645, 445),
        ],
        [],
        [_poly([(105, 470), (695, 470), (400, 655)])],
        [_poly([(245, 505), (555, 505), (400, 595)])],
    )

    # 4. era_1962 (Apollo Hull + Gold Thrust & Porthole)
    add_simple(
        "era_1962",
        [
            _poly([(245, 215), (480, 595), (630, 625), (600, 475), (325, 145)]),
            _poly([(180, 315), (310, 385), (260, 245)]),
            _poly([(380, 160), (460, 290), (490, 140)]),
        ],
        [_disc(475, 455, 62)],
        [_disc(475, 455, 42), _poly([(115, 95), (275, 200), (205, 265)])],
        [],
    )

    # 5. era_1979 (Fuel Pump + Gold Meter & Fuel Drop)
    add_simple(
        "era_1979",
        [
            _round_rect(175, 100, 525, 620, 40),
            _rect(135, 100, 565, 155),
            _cubic_stroke([((515, 455), (655, 455), (665, 205), (565, 205))], 50),
        ],
        [_rect(235, 390, 465, 545)],
        [
            _rect(250, 405, 450, 530),
            _poly([(350, 325), (285, 215), (350, 175), (415, 215)]),
        ],
        [],
    )

    # 6. era_1998 (CRT Chassis + Gold Phosphor Chevron)
    add_simple(
        "era_1998",
        [
            _round_rect(125, 215, 675, 615, 38),
            _poly([(100, 110), (700, 110), (655, 195), (145, 195)]),
        ],
        [_rect(185, 275, 615, 555)],
        [
            _bar((245, 475), (345, 415), 46), _bar((245, 355), (345, 415), 46),
            _rect(385, 345, 535, 395),
        ],
        [],
    )

    # 7. era_2026 (Baseline Frame + Gold Crunch Arrow)
    add_simple(
        "era_2026",
        [_rect(115, 100, 685, 160), _rect(130, 160, 185, 615)],
        [],
        [
            _bar((195, 565), (370, 410), 54), _bar((370, 410), (455, 480), 54),
            _bar((455, 480), (610, 275), 54), _poly([(500, 265), (660, 210), (640, 380)]),
        ],
        [],
    )

    # 8. era_2032 (Vortex Outer Bars + Gold Funnel Bars)
    add_simple(
        "era_2032",
        [
            _rect(110, 545, 690, 615),
            _rect(195, 325, 640, 395),
            _rect(315, 105, 485, 175),
        ],
        [],
        [
            _rect(160, 435, 605, 505),
            _rect(250, 215, 545, 285),
        ],
        [],
    )

    # 9. era_2035 (Botanical Stem & Right Leaf + Gold Exergy Sprout)
    add_simple(
        "era_2035",
        [
            _rect(370, 100, 430, 410),
            _rect(215, 100, 585, 155),
            _cubic_stroke([((400, 315), (410, 545), (565, 605), (685, 575)), ((685, 575), (675, 405), (555, 315), (400, 315))], 80),
        ],
        [],
        [
            _cubic_stroke([((385, 375), (375, 585), (225, 635), (115, 605)), ((115, 605), (125, 445), (245, 365), (385, 375))], 80),
        ],
        [],
    )

    # 10. era_2036 (Battery Housing + Gold HVDC Twin Charge Bars)
    add_simple(
        "era_2036",
        [
            _round_rect(185, 100, 615, 565, 38),
            _rect(305, 565, 495, 635),
        ],
        [_rect(245, 160, 555, 505)],
        [
            _rect(280, 355, 520, 455),
            _rect(280, 205, 520, 305),
        ],
        [],
    )

    # 11. era_2045 (Automaton Chassis + Gold Optical Eyes & Antenna)
    add_simple(
        "era_2045",
        [
            _round_rect(140, 125, 660, 525, 56),
            _rect(374, 525, 426, 605),
        ],
        [_disc(290, 360, 68), _disc(510, 360, 68), _rect(275, 190, 525, 250)],
        [
            _disc(400, 630, 56),
            _disc(290, 360, 48), _disc(510, 360, 48),
            _rect(290, 200, 510, 242),
        ],
        [],
    )

    # 12. era_2062 (Solar Beacon Ring + Gold Fusion Core)
    add_simple(
        "era_2062",
        [
            _disc(400, 360, 170),
            _bar((400, 555), (400, 660), 54), _bar((400, 165), (400, 60), 54),
            _bar((595, 360), (700, 360), 54), _bar((205, 360), (100, 360), 54),
            _bar((538, 498), (620, 580), 50), _bar((262, 222), (180, 140), 50),
            _bar((538, 222), (620, 140), 50), _bar((262, 498), (180, 580), 50),
        ],
        [_disc(400, 360, 108)],
        [_disc(400, 360, 92)],
        [],
    )

    # 13. era_2090 (Archival Globe Meridians + Gold North Compass Diamond)
    b = pathops.OpBuilder()
    b.add(_disc(400, 360, 275), pathops.PathOp.UNION)
    b.add(_disc(400, 360, 210), pathops.PathOp.DIFFERENCE)
    b.add(_rect(125, 336, 675, 384), pathops.PathOp.UNION)
    b.add(_rect(376, 85, 424, 635), pathops.PathOp.UNION)
    specs.append(("era_2090", finish(b), _compose([_reg_poly(400, 360, 130, 4, 45.0)], [_reg_poly(400, 360, 52, 4, 45.0)])))

    # 14. era_live (Rotary Dial Bezel + Gold Live Puck Needle)
    b = pathops.OpBuilder()
    b.add(_disc(400, 360, 275), pathops.PathOp.UNION)
    b.add(_disc(400, 360, 205), pathops.PathOp.DIFFERENCE)
    b.add(_rect(115, 85, 685, 185), pathops.PathOp.DIFFERENCE)
    specs.append(("era_live", finish(b), _compose([_disc(400, 360, 68), _bar((400, 360), (575, 535), 54)], [])))

    return [(name, 0xE540 + i, bg, ag) for i, (name, bg, ag) in enumerate(specs)]


PALETTES = [
    [(0.878, 0.659, 0.243, 1.0)],  # 0: Workshop Gold (#E0A83E)
    [(0.604, 0.357, 0.047, 1.0)],  # 1: Parchment Brass (#9A5B0C)
    [(0.360, 0.340, 0.310, 1.0)],  # 2: 1-Ink Print Slate (#5C564E)
]


def _build_hvar_table(tt: TTFont) -> None:
    """Emit OpenType 1.8 HVAR table for locked zero-delta 0-CLS advance widths."""
    hvar = newTable("HVAR")
    hvar.table = ot.HVAR()
    hvar.table.Version = 0x00010000
    fvar_axes = tt["fvar"].axes
    region_list = ot.VarRegionList()
    region_list.RegionAxisCount = len(fvar_axes)
    region_list.Region = []
    var_data = ot.VarData()
    var_data.Item = []
    var_data.VarRegionIndex = []
    var_data.NumShorts = 0
    hvar.table.VarStore = buildVarStore(region_list, [var_data])
    hvar.table.AdvWidthMap = None
    hvar.table.LsbMap = None
    hvar.table.RsbMap = None
    tt["HVAR"] = hvar


def _compute_normal_deltas(gl, outer_shift: float, hole_shift: float) -> List[Tuple[int, int]]:
    """Exact contour-normal displacement with zero topology change (CW=solid, CCW=hole)."""
    if gl.numberOfContours <= 0:
        return []
    coords = list(gl.coordinates)
    ends = list(gl.endPtsOfContours)
    deltas: List[Tuple[int, int]] = [(0, 0)] * len(coords)
    start = 0
    for end in ends:
        pts = coords[start : end + 1]
        n = len(pts)
        area = _signed_area(pts)
        shift = outer_shift if area < 0 else hole_shift
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        span = max(1.0, min(max(xs) - min(xs), max(ys) - min(ys)))
        cap = 0.22 * span
        if abs(shift) > cap:
            shift = math.copysign(cap, shift)
        for i in range(n):
            p_prev = pts[(i - 1) % n]
            p_curr = pts[i]
            p_next = pts[(i + 1) % n]
            d1x, d1y = p_curr[0] - p_prev[0], p_curr[1] - p_prev[1]
            d2x, d2y = p_next[0] - p_curr[0], p_next[1] - p_curr[1]
            l1 = math.hypot(d1x, d1y) or 1.0
            l2 = math.hypot(d2x, d2y) or 1.0
            n1x, n1y = -d1y / l1, d1x / l1
            n2x, n2y = -d2y / l2, d2x / l2
            ax, ay = 0.5 * (n1x + n2x), 0.5 * (n1y + n2y)
            alen = math.hypot(ax, ay)
            if alen < 1e-4:
                ux, uy, miter = n1x, n1y, 1.0
            else:
                ux, uy = ax / alen, ay / alen
                miter = min(1.35, 1.0 / max(0.5, alen))
            deltas[start + i] = (int(round(ux * shift * miter)), int(round(uy * shift * miter)))
        start = end + 1
    return deltas + [(0, 0), (0, 0), (0, 0), (0, 0)]


def _build_base_table(tt: TTFont) -> None:
    base = newTable("BASE")
    base.table = ot.BASE()
    base.table.Version = 0x00010000
    horiz = ot.Axis()
    btl = ot.BaseTagList()
    btl.BaselineTag = ["ideo", "romn"]
    horiz.BaseTagList = btl
    bsl = ot.BaseScriptList()
    rec = ot.BaseScriptRecord()
    rec.BaseScriptTag = "latn"
    rec.BaseScript = ot.BaseScript()
    rec.BaseScript.BaseLangSysRecord = []
    rec.BaseScript.DefaultMinMax = None
    bv = ot.BaseValues()
    bv.DefaultIndex = 1
    c0, c1 = ot.BaseCoord(), ot.BaseCoord()
    c0.Format, c0.Coordinate = 1, -200
    c1.Format, c1.Coordinate = 1, 0
    bv.BaseCoord = [c0, c1]
    rec.BaseScript.BaseValues = bv
    bsl.BaseScriptRecord = [rec]
    horiz.BaseScriptList = bsl
    base.table.HorizAxis = horiz
    base.table.VertAxis = None
    tt["BASE"] = base


def render_proof_png(icons: List[Tuple[str, int, object]]) -> None:
    PROOF_PNG.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (2180, 1180), "#F8F4EA")
    d = ImageDraw.Draw(img)
    f_hdr = ImageFont.truetype(str(SRC_REG), 22)
    f_sm = ImageFont.truetype(str(SRC_REG), 14)
    f_icon = ImageFont.truetype(str(OUT_TTF), 86)

    d.rectangle([28, 20, 2152, 26], fill="#161616")
    d.text((32, 38), "POCKETGULL-ICONS v4.200 · 60 MONOCHROME GLYPHS + 14 2-SPOT COLR ERA EMOJIS + VF WGHT x THRM (OTS PASS)", fill="#161616", font=f_hdr)
    d.line([(28, 74), (2152, 74)], fill="#BDB39E", width=2)

    for idx, (name, cp, _) in enumerate(icons):
        col, row = idx % 10, idx // 10
        x0 = 32 + col * 212
        y0 = 90 + row * 176
        d.rectangle([x0, y0, x0 + 198, y0 + 164], fill="#FFFDF8", outline="#C9C0AE", width=1)
        d.text((x0 + 8, y0 + 8), f"U+{cp:04X}", fill="#6B6257", font=f_sm)
        d.text((x0 + 8, y0 + 136), name[:22], fill="#1F2E4C", font=f_sm)
        d.text((x0 + 54, y0 + 36), chr(cp), fill="#161616", font=f_icon)

    img.save(str(PROOF_PNG))


def render_vf_colr_proof_png(era_icons: List[Tuple[str, int, object, object]]) -> None:
    VF_PROOF_PNG.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1960, 1140), "#F8F4EA")
    d = ImageDraw.Draw(img)
    f_hdr = ImageFont.truetype(str(SRC_REG), 22)
    f_sub = ImageFont.truetype(str(SRC_REG), 16)
    f_sm = ImageFont.truetype(str(SRC_REG), 14)

    d.rectangle([28, 20, 1932, 26], fill="#161616")
    d.text((32, 38), "POCKETGULL-ICONS v4.200 · 14 2-SPOT COLR/CPAL ERA EMOJIS + VARIABLE WGHT (300..700) x THRM (0..1) AXIS PROOF", fill="#161616", font=f_hdr)
    d.line([(28, 74), (1932, 74)], fill="#BDB39E", width=2)
    d.text((32, 86), "SECTION A · 14 2-SPOT COLR v0 + CPAL ERA EMOJIS (INK BASE + PARCHMENT BRASS #9A5B0C ACCENT PLATE)", fill="#1F2E4C", font=f_sub)

    tt = TTFont(str(OUT_TTF))
    cmap_inv = {gn: cp for cp, gn in tt.getBestCmap().items()}
    tmp_acc_ttf = VF_PROOF_PNG.with_suffix(".acc.tmp.ttf")
    acc_tt = copy.deepcopy(tt)
    acc_cmap = acc_tt.getBestCmap()
    for name, cp, _, _ in era_icons:
        acc_cmap[cp] = f"era.{name}.accent"
    acc_tt.save(str(tmp_acc_ttf))

    f_base = ImageFont.truetype(str(OUT_TTF), 84)
    f_acc = ImageFont.truetype(str(tmp_acc_ttf), 84)

    for idx, (name, cp, _, _) in enumerate(era_icons):
        col, row = idx % 7, idx // 7
        x0 = 32 + col * 270
        y0 = 118 + row * 170
        d.rectangle([x0, y0, x0 + 254, y0 + 156], fill="#FFFDF8", outline="#C9C0AE", width=1)
        d.text((x0 + 8, y0 + 8), f"U+{cp:04X}", fill="#6B6257", font=f_sm)
        d.text((x0 + 8, y0 + 130), name, fill="#1F2E4C", font=f_sm)
        d.text((x0 + 84, y0 + 30), chr(cp), fill="#161616", font=f_base)
        d.text((x0 + 84, y0 + 30), chr(cp), fill="#9A5B0C", font=f_acc)

    d.line([(28, 474), (1932, 474)], fill="#BDB39E", width=2)
    d.text((32, 488), "SECTION B · VARIABLE AXES SPECIMEN (INSTANTIATED VIA fontTools.varLib.instancer: wght=300 / 400 / 700 & THRM=1.0)", fill="#1F2E4C", font=f_sub)

    inst_specs = [
        ("wght 300 / IRIS 0 (Stopped Down)", {"wght": 300.0, "THRM": 0.0, "IRIS": 0.0}),
        ("wght 400 / IRIS 50 (Default f/2.8)", {"wght": 400.0, "THRM": 0.0, "IRIS": 50.0}),
        ("wght 700 / IRIS 100 (Heavy Wide Open)", {"wght": 700.0, "THRM": 0.0, "IRIS": 100.0}),
        ("THRM 1.0 / IRIS 65 (203 DPI Thermal)", {"wght": 480.0, "THRM": 1.0, "IRIS": 65.0}),
    ]
    sample_names = ["bolt", "rocket_launch", "factory", "pillar_torque", "pod_golden", "crest_gear"]
    sample_cps = [cmap_inv[f"icon.{sn}"] for sn in sample_names]

    tmp_inst_paths = []
    for r_idx, (label, coords) in enumerate(inst_specs):
        inst = instantiateVariableFont(copy.deepcopy(tt), coords)
        p_inst = VF_PROOF_PNG.with_suffix(f".inst_{r_idx}.tmp.ttf")
        inst.save(str(p_inst))
        tmp_inst_paths.append(p_inst)
        fi = ImageFont.truetype(str(p_inst), 82)
        y_row = 528 + r_idx * 145
        d.rectangle([32, y_row, 1932, y_row + 132], fill="#FFFDF8", outline="#C9C0AE", width=1)
        d.text((48, y_row + 54), label, fill="#1F2E4C", font=f_sub)
        for c_idx, (sn, scp) in enumerate(zip(sample_names, sample_cps)):
            cx = 560 + c_idx * 224
            d.text((cx, y_row + 18), chr(scp), fill="#161616", font=fi)
            d.text((cx - 8, y_row + 104), sn, fill="#6B6257", font=f_sm)

    img.save(str(VF_PROOF_PNG))

    # Render dedicated 3-Era 2-Spot COLR crest_gear x IRIS proof plate
    g_img = Image.new("RGB", (1440, 560), "#F8F4EA")
    gd = ImageDraw.Draw(g_img)
    gd.rectangle([24, 18, 1416, 24], fill="#161616")
    gd.text((28, 34), "CREST_GEAR v4.200 · 3-ERA GSUB (ss01 PAST / DEFAULT PRESENT / ss02 FUTURE) x 2-SPOT COLR x IRIS (0..100)", fill="#161616", font=f_hdr)
    gd.line([(24, 68), (1416, 68)], fill="#BDB39E", width=2)
    era_gear_cols = [
        ("PAST (ss01 · 1790-1935)", "icon.crest_gear.ss01", "icon.crest_gear.ss01.accent", "#161616", "#9A5B0C", "#FFFDF8"),
        ("PRESENT (Default · 2026)", "icon.crest_gear", "icon.crest_gear.accent", "#161616", "#D4622A", "#FFFDF8"),
        ("FUTURE (ss02 · 2045-2090)", "icon.crest_gear.ss02", "icon.crest_gear.ss02.accent", "#F2EEE4", "#E0A83E", "#151922"),
    ]
    iris_stops = [("IRIS 0 (f/16)", 0.0), ("IRIS 50 (f/2.8)", 50.0), ("IRIS 100 (f/1.2)", 100.0)]
    for col_i, (etitle, bgn, agn, fg_col, acc_col, card_bg) in enumerate(era_gear_cols):
        cx0 = 28 + col_i * 468
        gd.rectangle([cx0, 86, cx0 + 448, 530], fill=card_bg, outline="#BDB39E", width=2)
        gd.text((cx0 + 18, 102), etitle, fill=fg_col, font=f_sub)
        for row_i, (ilabel, ival) in enumerate(iris_stops):
            inst = instantiateVariableFont(copy.deepcopy(tt), {"wght": 385.0 if col_i == 2 else 400.0, "THRM": 0.0, "IRIS": ival})
            tmp_b = VF_PROOF_PNG.with_suffix(f".gb_{col_i}_{row_i}.tmp.ttf")
            tmp_a = VF_PROOF_PNG.with_suffix(f".ga_{col_i}_{row_i}.tmp.ttf")
            inst_b = copy.deepcopy(inst)
            inst_b.getBestCmap()[0xE590] = bgn
            inst_b.save(str(tmp_b))
            inst_a = copy.deepcopy(inst)
            inst_a.getBestCmap()[0xE590] = agn
            inst_a.save(str(tmp_a))
            fb_i = ImageFont.truetype(str(tmp_b), 110)
            fa_i = ImageFont.truetype(str(tmp_a), 110)
            gy = 140 + row_i * 126
            gd.text((cx0 + 24, gy), chr(0xE590), fill=fg_col, font=fb_i)
            gd.text((cx0 + 24, gy), chr(0xE590), fill=acc_col, font=fa_i)
            gd.text((cx0 + 160, gy + 44), ilabel, fill=fg_col, font=f_sub)
            tmp_b.unlink(missing_ok=True)
            tmp_a.unlink(missing_ok=True)
    crest_plate_path = ROOT / "private" / "crest_gear_3era_iris_proof.png"
    g_img.save(str(crest_plate_path))
    tmp_acc_ttf.unlink(missing_ok=True)
    for tp in tmp_inst_paths:
        tp.unlink(missing_ok=True)


def build() -> None:
    src = TTFont(str(SRC_REG))
    src_cmap = src.getBestCmap()
    src_glyf = src["glyf"]
    src_hmtx = src["hmtx"].metrics
    src_gs = src.getGlyphSet()

    fb = FontBuilder(1000, isTTF=True)
    glyph_order = [".notdef"]
    glyf_dict: Dict[str, object] = {".notdef": _clean_ttglyph(src_glyf[".notdef"])}
    metrics: Dict[str, Tuple[int, int]] = {".notdef": src_hmtx[".notdef"]}
    cmap: Dict[int, str] = {}

    seen_src = {".notdef"}
    for cp in GF_LATIN_CORE:
        src_gn = src_cmap.get(cp)
        if not src_gn:
            continue
        if src_gn not in seen_src:
            seen_src.add(src_gn)
            src_g = src_glyf[src_gn]
            if src_g.isComposite():
                rp = DecomposingRecordingPen(src_gs)
                src_gs[src_gn].draw(rp)
                pen = TTGlyphPen(None)
                rp.replay(pen)
                g_obj = _clean_ttglyph(pen.glyph())
            else:
                g_copy = TTGlyphPen(None).glyph()
                if src_g.numberOfContours > 0:
                    g_copy.numberOfContours = src_g.numberOfContours
                    g_copy.coordinates = GlyphCoordinates(list(src_g.coordinates))
                    g_copy.flags = array.array("B", list(src_g.flags))
                    g_copy.endPtsOfContours = list(src_g.endPtsOfContours)
                g_obj = _clean_ttglyph(g_copy)
            glyph_order.append(src_gn)
            glyf_dict[src_gn] = g_obj
            adv, lsb = src_hmtx[src_gn]
            metrics[src_gn] = (adv, g_obj.xMin if g_obj.numberOfContours > 0 else lsb)
        cmap[cp] = src_gn

    icons = _build_60_icons()
    var_targets: List[Tuple[str, object]] = []
    for name, cp, g_obj in icons:
        gn = f"icon.{name}"
        glyph_order.append(gn)
        glyf_dict[gn] = g_obj
        metrics[gn] = (800, g_obj.xMin if g_obj.numberOfContours > 0 else 0)
        cmap[cp] = gn
        var_targets.append((gn, g_obj))

    era_icons = _build_14_era_icons()
    colr_layers: Dict[str, List[Tuple[str, int]]] = {}
    iris_targets: Set[str] = set()

    # Upgrade icon.crest_gear to 2-spot COLR + 3-Era GSUB variants (ss01 Past, Default Present, ss02 Future)
    gear_variants = _build_crest_gear_3era()
    g_pres_base, g_pres_acc = gear_variants["default"]
    glyf_dict["icon.crest_gear"] = g_pres_base
    metrics["icon.crest_gear"] = (800, g_pres_base.xMin if g_pres_base.numberOfContours > 0 else 0)
    var_targets = [(gn, g_pres_base if gn == "icon.crest_gear" else gl) for (gn, gl) in var_targets]
    glyph_order.append("icon.crest_gear.accent")
    glyf_dict["icon.crest_gear.accent"] = g_pres_acc
    metrics["icon.crest_gear.accent"] = (800, g_pres_acc.xMin if g_pres_acc.numberOfContours > 0 else 0)
    colr_layers["icon.crest_gear"] = [("icon.crest_gear", 0xFFFF), ("icon.crest_gear.accent", 0)]
    var_targets.append(("icon.crest_gear.accent", g_pres_acc))
    iris_targets.add("icon.crest_gear.accent")

    for ss_tag in ("ss01", "ss02"):
        sb, sa = gear_variants[ss_tag]
        gn = f"icon.crest_gear.{ss_tag}"
        agn = f"icon.crest_gear.{ss_tag}.accent"
        glyph_order.extend([gn, agn])
        glyf_dict[gn] = sb
        glyf_dict[agn] = sa
        metrics[gn] = (800, sb.xMin if sb.numberOfContours > 0 else 0)
        metrics[agn] = (800, sa.xMin if sa.numberOfContours > 0 else 0)
        colr_layers[gn] = [(gn, 0xFFFF), (agn, 0)]
        var_targets.append((gn, sb))
        var_targets.append((agn, sa))
        iris_targets.add(agn)

    for name, cp, base_obj, acc_obj in era_icons:
        gn = f"era.{name}"
        agn = f"era.{name}.accent"
        glyph_order.extend([gn, agn])
        glyf_dict[gn] = base_obj
        glyf_dict[agn] = acc_obj
        metrics[gn] = (800, base_obj.xMin if base_obj.numberOfContours > 0 else 0)
        metrics[agn] = (800, acc_obj.xMin if acc_obj.numberOfContours > 0 else 0)
        cmap[cp] = gn
        colr_layers[gn] = [(gn, 0xFFFF), (agn, 0)]
        var_targets.append((gn, base_obj))
        var_targets.append((agn, acc_obj))

    EMOJI_ALIASES: Dict[int, str] = {
        0x26A1: "icon.bolt",                   # ⚡
        0x2696: "icon.balance",                # ⚖
        0x2601: "icon.cloud",                  # ☁
        0x2600: "icon.crest_sun",              # ☀
        0x2699: "icon.crest_gear",             # ⚙
        0x1F48E: "icon.diamond",               # 💎
        0x1F525: "icon.local_fire_department", # 🔥
        0x1F331: "icon.eco",                   # 🌱
        0x1F680: "icon.rocket_launch",         # 🚀
        0x1F3ED: "icon.factory",               # 🏭
        0x1F3DB: "icon.account_balance",       # 🏛
        0x1F916: "icon.smart_toy",             # 🤖
        0x1F393: "icon.school",                # 🎓
        0x1F512: "icon.lock",                  # 🔒
        0x1F3A8: "icon.palette",               # 🎨
        0x1F6E1: "icon.crest_shield",          # 🛡
        0x1F451: "icon.crest_crown",           # 👑
        0x1F30A: "icon.crest_wave",            # 🌊
        0x1F4C8: "icon.pillar_growth",         # 📈
        0x1F4C9: "icon.tier_crunch",           # 📉
        0x1F32A: "icon.pillar_friction",       # 🌪
        0x1F50B: "icon.tier_abundance",        # 🔋
        0x1F30D: "icon.pod_federated",         # 🌍
        0x1F4DC: "icon.cotton",                # 📜
        0x26FD: "era.era_1979",                # ⛽
        0x1F4BB: "era.era_1998",               # 💻
    }
    for ecp, gn in EMOJI_ALIASES.items():
        cmap[ecp] = gn

    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyf_dict)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1069, descent=-293, lineGap=0)
    fb.setupNameTable({
        "copyright": "Copyright 2026 The PocketGull Project Authors (https://github.com/pocketgull-app/pocketgull-font)",
        "familyName": "PocketGull Icons",
        "styleName": "Regular",
        "uniqueFontIdentifier": "4.200;PGLL;PocketGull-Icons",
        "fullName": "PocketGull Icons Regular",
        "version": "Version 4.200; The PocketGull Project Authors; OFL 1.1",
        "psName": "PocketGull-Icons",
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        "licenseInfoURL": "https://openfontlicense.org",
    })
    fb.setupOS2(
        version=4, fsType=0x0000, achVendID="PGLL",
        sTypoAscender=1069, sTypoDescender=-293, sTypoLineGap=0,
        usWinAscent=1069, usWinDescent=293, sxHeight=536, sCapHeight=714,
        fsSelection=0x00C0,
    )
    fb.setupPost(isFixedPitch=0)

    tt = fb.font
    tt["head"].fontRevision = 4.200

    # OpenType Variable Tables (wght: 300..400..700 x THRM: 0..1 x IRIS: 0..50..100)
    name_tbl = tt["name"]
    wght_nid = name_tbl.addMultilingualName({"en": "Weight"})
    thrm_nid = name_tbl.addMultilingualName({"en": "Thermal Inset"})
    iris_nid = name_tbl.addMultilingualName({"en": "Optical Iris"})
    inst_helm_nid = name_tbl.addMultilingualName({"en": "Helmholtz 385"})
    inst_reg_nid = name_tbl.addMultilingualName({"en": "Regular"})
    inst_thrm_nid = name_tbl.addMultilingualName({"en": "Thermal 203 DPI"})
    inst_hvy_nid = name_tbl.addMultilingualName({"en": "Shop Heavy"})

    fvar = newTable("fvar")
    ax_w = Axis()
    ax_w.axisTag, ax_w.minValue, ax_w.defaultValue, ax_w.maxValue, ax_w.axisNameID = "wght", 300.0, 400.0, 700.0, wght_nid
    ax_t = Axis()
    ax_t.axisTag, ax_t.minValue, ax_t.defaultValue, ax_t.maxValue, ax_t.axisNameID = "THRM", 0.0, 0.0, 1.0, thrm_nid
    ax_i = Axis()
    ax_i.axisTag, ax_i.minValue, ax_i.defaultValue, ax_i.maxValue, ax_i.axisNameID = "IRIS", 0.0, 50.0, 100.0, iris_nid
    fvar.axes = [ax_w, ax_t, ax_i]
    fvar.instances = []
    for nid, coords_map in [
        (inst_helm_nid, {"wght": 385.0, "THRM": 0.0, "IRIS": 50.0}),
        (inst_reg_nid, {"wght": 400.0, "THRM": 0.0, "IRIS": 50.0}),
        (inst_thrm_nid, {"wght": 480.0, "THRM": 1.0, "IRIS": 65.0}),
        (inst_hvy_nid, {"wght": 700.0, "THRM": 0.0, "IRIS": 50.0}),
    ]:
        ni = NamedInstance()
        ni.subfamilyNameID = nid
        ni.coordinates = coords_map
        fvar.instances.append(ni)
    tt["fvar"] = fvar

    buildStatTable(
        tt,
        axes=[
            dict(
                tag="wght",
                name="Weight",
                ordering=0,
                values=[
                    dict(value=385.0, name="Helmholtz 385"),
                    dict(value=400.0, name="Regular", flags=0x2),
                    dict(value=700.0, name="Shop Heavy"),
                ],
            ),
            dict(
                tag="THRM",
                name="Thermal Inset",
                ordering=1,
                values=[
                    dict(value=0.0, name="Clean", flags=0x2),
                    dict(value=1.0, name="203 DPI Thermal"),
                ],
            ),
            dict(
                tag="IRIS",
                name="Optical Iris",
                ordering=2,
                values=[
                    dict(value=0.0, name="Stopped Down (f/16)"),
                    dict(value=50.0, name="Balanced (f/2.8)", flags=0x2),
                    dict(value=100.0, name="Wide Open (f/1.2)"),
                ],
            ),
        ],
    )

    gvar = newTable("gvar")
    gvar.version = 1
    gvar.reserved = 0
    gvar.variations = {gn: [] for gn in glyph_order}
    for gn, gl in var_targets:
        if gl.numberOfContours <= 0:
            continue
        d_light = _compute_normal_deltas(gl, -9.0, -9.0)
        d_heavy = _compute_normal_deltas(gl, +14.0, +14.0)
        d_thrm = _compute_normal_deltas(gl, -6.0, -16.0)
        tvs = [
            TupleVariation({"wght": (-1.0, -1.0, 0.0)}, d_light),
            TupleVariation({"wght": (0.0, 1.0, 1.0)}, d_heavy),
            TupleVariation({"THRM": (0.0, 1.0, 1.0)}, d_thrm),
        ]
        if gn in iris_targets:
            d_iris_min = _compute_radial_deltas(gl, 400.0, 360.0, -0.20)
            d_iris_max = _compute_radial_deltas(gl, 400.0, 360.0, +0.18)
            tvs.append(TupleVariation({"IRIS": (-1.0, -1.0, 0.0)}, d_iris_min))
            tvs.append(TupleVariation({"IRIS": (0.0, 1.0, 1.0)}, d_iris_max))
        gvar.variations[gn] = tvs
    tt["gvar"] = gvar
    _build_hvar_table(tt)

    # 2-Spot COLR v0 + CPAL
    tt["CPAL"] = buildCPAL(PALETTES)
    tt["COLR"] = buildCOLR(colr_layers, version=0)

    # Longest-name-first OpenType standard ligature substitution (liga) + tnum/ss01 for VarSpector parity
    def _seq(word: str) -> str:
        return " ".join(cmap[ord(ch)] for ch in word)

    all_liga_pairs = [(name, f"icon.{name}") for name, _, _ in icons] + [(name, f"era.{name}") for name, _, _, _ in era_icons]
    liga_rules = sorted(all_liga_pairs, key=lambda item: len(item[0]), reverse=True)
    liga_body = "\n      ".join(f"sub {_seq(name)} by {target};" for name, target in liga_rules)
    zero_gn = cmap[ord("0")]
    one_gn = cmap[ord("1")]
    fea = f"""
    languagesystem DFLT dflt;
    languagesystem latn dflt;
    feature liga {{
      {liga_body}
    }} liga;
    feature tnum {{
      sub {zero_gn} by {zero_gn};
    }} tnum;
    feature ss01 {{
      sub icon.crest_gear by icon.crest_gear.ss01;
      sub {one_gn} by {one_gn};
    }} ss01;
    feature ss02 {{
      sub icon.crest_gear by icon.crest_gear.ss02;
    }} ss02;
    """
    addOpenTypeFeaturesFromString(tt, fea)
    _build_base_table(tt)
    tt["name"].names = [n for n in tt["name"].names if n.platformID != 1]
    tt["glyf"].padding = 2

    OUT_TTF.parent.mkdir(parents=True, exist_ok=True)
    tt.save(str(OUT_TTF))
    res = ots.sanitize(str(OUT_TTF), check=True)
    assert res.returncode == 0, f"OTS sanitize failed: {res.stderr}"

    tt_w2 = TTFont(str(OUT_TTF))
    tt_w2.flavor = "woff2"
    OUT_WOFF2.parent.mkdir(parents=True, exist_ok=True)
    tt_w2.save(str(OUT_WOFF2))

    render_proof_png(icons)
    render_vf_colr_proof_png(era_icons)

    # Audit zero-pinhole minimum contour areas across all monochrome icons and 2-spot era layers
    check_tt = TTFont(str(OUT_TTF))
    check_glyf = check_tt["glyf"]
    small_contours = []
    for gn, _ in var_targets:
        g = check_glyf[gn]
        if g.numberOfContours <= 0:
            continue
        st = 0
        for end in g.endPtsOfContours:
            pts = g.coordinates[st : end + 1]
            area = abs(0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))))
            if area < 300:
                small_contours.append((gn, round(area, 1)))
            st = end + 1

    print(
        f"Built {OUT_TTF.name} ({os.path.getsize(OUT_TTF):,} B) + "
        f"{OUT_WOFF2.name} ({os.path.getsize(OUT_WOFF2):,} B) | "
        f"{len(cmap)} cmap ({len(icons)} Mono + {len(era_icons)} 2-Spot Era COLR + {len(EMOJI_ALIASES)} Emoji + 256 Braille) | "
        f"VF: wght(300..700) x THRM(0..1) | OTS: PASS | SmallContours(<300): {small_contours} | Proofs: {PROOF_PNG.name}, {VF_PROOF_PNG.name}"
    )


if __name__ == "__main__":
    build()

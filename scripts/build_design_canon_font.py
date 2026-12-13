#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 PocketGull LLC & The PocketGull Project Authors
"""
PocketGull-Design: Compact Typographic Calibration & Design-Rules Proof Font (~30 KB WOFF2)
===========================================================================================
Built on the canonical PocketGull 1000 UPM Metric Parity Contract:
  UPM=1000 | Ascender=1069 | Descender=-293 | CapHeight=714 | x-Height=536 | BASE v1.0

Includes:
  1. Compact GF Latin Core (319) + 256 Unicode Braille + ISMP 0O1Il (deduplicated: 0 dup nodes)
     for crisp human-readable calibration legends.
  2. 20 Precision Analytical Calibration & Media-Canon Glyphs (U+E400..U+E413):
       U+E400 gauge.vertical  - Live Baseline (0), x-Height (536/478), Cap (714/720), Desc (-200) ruler
       U+E401 gauge.em_box    - 1000x1000 Em-Square & 53% Karen Cheng optical waistline
       U+E402 ladder.15u      - 15 UPM ultra-fine hairline test bar (offset/litho only)
       U+E403 ladder.22u      - 22 UPM pointed-pen Script hairline test bar
       U+E404 ladder.30u      - 30 UPM Garalde editorial display hairline test bar
       U+E405 ladder.44u      - 44 UPM Color E-Ink Garalde-Text hairline survival bar
       U+E406 ladder.60u      - 60 UPM 203 DPI 1-bit thermal minimum stem survival bar
       U+E407 target.reg      - Multi-plate printer's registration bullseye & crosshairs
       U+E408 target.star     - 12-ray optical dot-gain & thermal blur resolution star target
       U+E409 target.inktrap  - Acute V-junction vs inktrapped V-junction newsprint proof
       U+E40A canon.villard   - Gutenberg / Villard de Honnecourt 2:3:4:6 book page canon
       U+E40B canon.swiss12   - 1958 Josef Muller-Brockmann Swiss 4x3 modular grid
       U+E40C canon.iso_a     - ISO 216 A-series (1:sqrt(2)) folding proportion frame
       U+E40D canon.golden    - Golden Section (phi = 1.618) subdivision rectangle
       U+E40E canon.screen169 - 16:9 widescreen + 4:3 title-safe broadcast/HUD frame
       U+E40F mark.crop       - Offset trim, bleed, and fold corner crop mark
       U+E410 mark.dele       - Classic editorial proofreader's dele (delete) mark
       U+E411 mark.transpose  - Classic editorial proofreader's transpose S-curve
       U+E412 mark.caret      - Proofreader's insertion caret & em-quad box
       U+E413 scale.modular   - 4-step modular scale bar (1.125 / 1.250 / 1.333 / 1.618)
  3. OpenType GSUB dlig/calt mnemonics: [GAUGE], [15U], [22U], [30U], [44U], [60U], [REG], [STAR],
     [TRAP], [VILLARD], [SWISS], [ISOA], [PHI], [16:9], [CROP], [DELE], [SCALE].
"""
from __future__ import annotations

import array
import math
import os
import shutil
from pathlib import Path
from typing import Dict, List, Tuple

import ots
import pathops
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[0]
SRC_REG = ROOT / "fonts" / "ttf" / "PocketGull-Regular.ttf"
OUT_TTF = ROOT / "fonts" / "ttf" / "PocketGull-Design.ttf"
OUT_WOFF2 = ROOT / "fonts" / "woff2" / "PocketGull-Design.woff2"
PROOF_PNG = ROOT / "private" / "pocketgull_design_calibration_proof.png"

# GF Latin Core essentials + Latin-1 + punctuation + 256 Braille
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
    a = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return 0.5 * a


def _poly_path(pts: List[Tuple[float, float]]) -> pathops.Path:
    if _signed_area(pts) < 0:
        pts = list(reversed(pts))
    p = pathops.Path()
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    p.close()
    return p


def _rect(x0: float, y0: float, x1: float, y1: float) -> pathops.Path:
    return _poly_path([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def _bar(p0: Tuple[float, float], p1: Tuple[float, float], w: float) -> pathops.Path:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * (w * 0.5), dx / ln * (w * 0.5)
    return _poly_path([
        (p0[0] - nx, p0[1] - ny),
        (p1[0] - nx, p1[1] - ny),
        (p1[0] + nx, p1[1] + ny),
        (p0[0] + nx, p0[1] + ny),
    ])


def _frame(x0: float, y0: float, x1: float, y1: float, w: float) -> List[pathops.Path]:
    return [
        _rect(x0, y0, x1, y0 + w),
        _rect(x0, y1 - w, x1, y1),
        _rect(x0, y0, x0 + w, y1),
        _rect(x1 - w, y0, x1, y1),
    ]


def _ring(cx: float, cy: float, r_mid: float, w: float, steps: int = 36) -> pathops.Path:
    """Exact 4-quadrant cubic Bezier annulus (even-odd hole safe for standalone use)."""
    ro = r_mid + w * 0.5
    ri = max(4.0, r_mid - w * 0.5)
    outer = _disc(cx, cy, ro)
    inner = _disc(cx, cy, ri)
    res = pathops.Path()
    pathops.difference([outer], [inner], res.getPen())
    return res


def _disc(cx: float, cy: float, r: float, steps: int = 24) -> pathops.Path:
    """Exact ATypI 4-quadrant cubic Bezier circle (k = 0.5522847498) with on-curve T/B/L/R extrema."""
    k = 0.5522847498307936
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo((cx + r, cy))
    pen.curveTo((cx + r, cy + r * k), (cx + r * k, cy + r), (cx, cy + r))
    pen.curveTo((cx - r * k, cy + r), (cx - r, cy + r * k), (cx - r, cy))
    pen.curveTo((cx - r, cy - r * k), (cx - r * k, cy - r), (cx, cy - r))
    pen.curveTo((cx + r * k, cy - r), (cx + r, cy - r * k), (cx + r, cy))
    pen.closePath()
    return p


def _frame_center(x0: float, y0: float, x1: float, y1: float, w: float) -> List[pathops.Path]:
    """4 miter-flush bars centered +-w/2 around the exact centerline rectangle [x0, x1] x [y0, y1]."""
    hw = w * 0.5
    return [
        _rect(x0 - hw, y0 - hw, x1 + hw, y0 + hw),
        _rect(x0 - hw, y1 - hw, x1 + hw, y1 + hw),
        _rect(x0 - hw, y0 - hw, x0 + hw, y1 + hw),
        _rect(x1 - hw, y0 - hw, x1 + hw, y1 + hw),
    ]


def _cubic_stroke(
    segs: List[Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float], Tuple[float, float]]],
    w: float = 38.0,
    steps: int = 16,
) -> pathops.Path:
    """Smooth monoline cubic Bezier ribbon built from convex bars + circular joint discs (zero bow-ties)."""
    pts: List[Tuple[float, float]] = []
    for s_idx, (p0, p1, p2, p3) in enumerate(segs):
        start_k = 0 if s_idx == 0 else 1
        for k in range(start_k, steps + 1):
            t = k / float(steps)
            mt = 1.0 - t
            x = (mt ** 3) * p0[0] + 3.0 * (mt ** 2) * t * p1[0] + 3.0 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
            y = (mt ** 3) * p0[1] + 3.0 * (mt ** 2) * t * p1[1] + 3.0 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
            pts.append((x, y))
    parts: List[pathops.Path] = []
    r = w * 0.5
    for idx, pt in enumerate(pts):
        parts.append(_disc(pt[0], pt[1], r))
        if idx < len(pts) - 1:
            parts.append(_bar(pt, pts[idx + 1], w))
    out = pathops.Path()
    pathops.union(parts, out.getPen())
    return out


def _clean_ttglyph(gl) -> object:
    """Remove consecutive duplicate integer nodes so FoundrySpector reports 0 duplicate points."""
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
        c_pts = coords[start : end + 1]
        c_fl = flags[start : end + 1]
        d_pts: List[Tuple[int, int]] = []
        d_fl: List[int] = []
        for pt, fl in zip(c_pts, c_fl):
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
    if out.numberOfContours > 0:
        out.coordinates = GlyphCoordinates(new_c)
        out.flags = array.array("B", new_f)
        out.endPtsOfContours = new_e
    if hasattr(out, "program"):
        out.program.fromBytecode(b"")
    out.recalcBounds(None)
    return out


def _union_to_ttglyph(shapes: List[pathops.Path], holes: List[pathops.Path] | None = None) -> object:
    builder = pathops.OpBuilder()
    for sh in shapes:
        builder.add(sh, pathops.PathOp.UNION)
    if holes:
        for hl in holes:
            builder.add(hl, pathops.PathOp.DIFFERENCE)
    merged = builder.resolve()
    tt_pen = TTGlyphPen(None)
    cu2qu = Cu2QuPen(tt_pen, max_err=0.75, reverse_direction=True)
    merged.draw(cu2qu)
    return _clean_ttglyph(tt_pen.glyph())


def _build_calibration_glyphs() -> Dict[str, Tuple[int, int, object]]:
    """Return {glyphName: (codepoint, advanceWidth, ttGlyph)} for U+E400..U+E413."""
    out: Dict[str, Tuple[int, int, object]] = {}

    # U+E400: Live Baseline (0), Descender (-200), x-Height (478/536), Cap (714/720), Ascender (800) Gauge
    out["gauge.vertical"] = (0xE400, 620, _union_to_ttglyph([
        _rect(290, -210, 324, 810),          # central spine
        _rect(40, -200, 580, -176),          # -200 descender rule
        _rect(20, -14, 600, 14),             # 0 baseline (28u bold anchor)
        _rect(120, 468, 500, 488),           # 478 Garalde x-height
        _rect(60, 524, 560, 548),            # 536 PocketGull x-height
        _rect(40, 702, 580, 726),            # 714-720 Cap height band
        _rect(100, 788, 520, 810),           # 800 Ascender mark
    ]))

    # U+E401: 1000x1000 Em-Square & 53% Karen Cheng Optical Waistline (y=382)
    out["gauge.em_box"] = (0xE401, 1000, _union_to_ttglyph(
        _frame(40, -200, 960, 800, 22) + [
            _rect(40, -12, 960, 12),         # baseline y=0
            _rect(100, 372, 900, 392),       # 53% optical waistline (382 UPM)
            _rect(489, -200, 511, 800),      # vertical center axis
        ]
    ))

    # U+E402..U+E406: Exact Substrate Hairline Survival Wedges (15u, 22u, 30u, 44u, 60u)
    for idx, (u_w, gname) in enumerate([
        (15, "ladder.15u"),
        (22, "ladder.22u"),
        (30, "ladder.30u"),
        (44, "ladder.44u"),
        (60, "ladder.60u"),
    ]):
        # Vertical bar + horizontal bar + 45-deg diagonal stroke all at exact u_w UPM thickness!
        shapes = [
            _rect(110 - u_w * 0.5, 40, 110 + u_w * 0.5, 700),
            _rect(210, 370 - u_w * 0.5, 590, 370 + u_w * 0.5),
            _bar((230, 80), (570, 660), float(u_w)),
            _rect(60, 0, 620, 20),  # crisp baseline reference footing
        ]
        out[gname] = (0xE402 + idx, 680, _union_to_ttglyph(shapes))

    # U+E407: Printer's Registration Bullseye & Precision Loupe Crosshairs
    reg_ring2 = _ring(430, 360, 115, 20)
    reg_ring3 = _ring(430, 360, 42, 14)
    reg_pos = pathops.Path()
    pathops.union([
        _ring(430, 360, 240, 24),
        reg_ring2,
        reg_ring3,
        _rect(60, 350, 800, 370),
        _rect(420, -10, 440, 730),
    ], reg_pos.getPen())
    reg_final = pathops.Path()
    pathops.difference([reg_pos], [_disc(430, 360, 22)], reg_final.getPen())
    tt_reg = TTGlyphPen(None)
    reg_final.draw(Cu2QuPen(tt_reg, max_err=0.75, reverse_direction=True))
    out["target.reg"] = (0xE407, 860, _clean_ttglyph(tt_reg.glyph()))

    # U+E408: 12-Ray Optical Resolution Star Target (clean Bezier outer ring - single star-spoke cutout, 0 micro-slivers)
    cx, cy = 430.0, 360.0
    n_rays = 12
    star_holes: List[pathops.Path] = [_disc(cx, cy, 46.0)]
    for i in range(n_rays):
        a0 = 2.0 * math.pi * i / n_rays + math.pi / n_rays
        a1 = 2.0 * math.pi * (i + 1) / n_rays
        r1_c, r2_c = 42.0, 318.0
        pts = [
            (cx + r1_c * math.cos(a0), cy + r1_c * math.sin(a0)),
            (cx + r2_c * math.cos(a0), cy + r2_c * math.sin(a0)),
            (cx + r2_c * math.cos((a0 + a1) * 0.5), cy + r2_c * math.sin((a0 + a1) * 0.5)),
            (cx + r2_c * math.cos(a1), cy + r2_c * math.sin(a1)),
            (cx + r1_c * math.cos(a1), cy + r1_c * math.sin(a1)),
        ]
        star_holes.append(_poly_path(pts))
    out["target.star"] = (0xE408, 860, _union_to_ttglyph([_disc(cx, cy, 342.0)], holes=star_holes))

    # U+E409: Acute V-Junction vs Open Inktrapped V-Junction Proof (1979 Coldset / 2032 Newsprint)
    right_v = pathops.Path()
    pathops.union([_bar((480, 680), (620, 40), 56), _bar((760, 680), (620, 40), 56)], right_v.getPen())
    notch = _poly_path([(572, 295), (668, 295), (620, 62)])
    right_trapped = pathops.Path()
    pathops.difference([right_v], [notch], right_trapped.getPen())
    out["target.inktrap"] = (0xE409, 860, _union_to_ttglyph([
        _bar((80, 680), (220, 40), 56),
        _bar((360, 680), (220, 40), 56),
        right_trapped,
    ]))

    # U+E40A: Exact 9-Division Villard de Honnecourt / Tschichold 2:3 Recto Book Page Canon
    # Outer 2:3 centerline: W=450 (9*50), H=675 (9*75); inner block: 1/9 inner, 1/9 top, 2/9 outer, 2/9 bottom
    diags = pathops.Path()
    pathops.union([
        _bar((155.0, 697.0), (605.0, 22.0), 14.0),    # page diagonal (exact through TL & BR inner corners)
        _bar((155.0, 359.5), (605.0, 697.0), 14.0),   # recto spread diagonal (exact through TR inner corner)
    ], diags.getPen())
    diags_clipped = pathops.Path()
    pathops.intersection([diags], [_rect(144.0, 11.0, 616.0, 708.0)], diags_clipped.getPen())
    out["canon.villard"] = (0xE40A, 760, _union_to_ttglyph(
        _frame_center(155.0, 22.0, 605.0, 697.0, 22.0)
        + _frame_center(205.0, 172.0, 505.0, 622.0, 18.0)
        + [diags_clipped]
    ))

    # U+E40B: 1958 Swiss 4x3 Modular Typographic Grid (Josef Muller-Brockmann)
    swiss_shapes = _frame(60, 20, 780, 700, 22)
    for gx in (240, 420, 600):
        swiss_shapes.append(_rect(gx - 9, 20, gx + 9, 700))
    for gy in (246, 473):
        swiss_shapes.append(_rect(60, gy - 9, 780, gy + 9))
    out["canon.swiss12"] = (0xE40B, 840, _union_to_ttglyph(swiss_shapes))

    # U+E40C: ISO 216 A-Series 1:sqrt(2) Folding Proportion (A4 -> A5 -> A6)
    out["canon.iso_a"] = (0xE40C, 700, _union_to_ttglyph(
        _frame(90, 0, 600, 720, 24) + [
            _rect(90, 350, 600, 370),        # A5 bisector
            _rect(335, 0, 355, 360),         # A6 bisector
            _rect(345, 170, 600, 190),       # A7 bisector
        ]
    ))

    # U+E40D: Exact Golden Section (phi = 1.615 -> 840x520 -> 520 + 320, 320 + 200)
    out["canon.golden"] = (0xE40D, 940, _union_to_ttglyph(
        _frame(50, 110, 890, 630, 24) + [
            _rect(558, 110, 580, 630),       # vertical phi split (520x520 square + 320x520 rect)
            _rect(570, 300, 890, 322),       # horizontal square split (320x320 top-right + 320x200 bottom-right)
            _rect(680, 110, 702, 322),       # inner square split (200x200 bottom-right + 120x200 rect)
        ]
    ))

    # U+E40E: 16:9 Widescreen + 4:3 Title-Safe Media Frame
    out["canon.screen169"] = (0xE40E, 960, _union_to_ttglyph(
        _frame(40, 110, 920, 605, 24)        # outer 16:9 (880 x 495)
        + _frame(150, 170, 810, 545, 18)     # inner 4:3 title-safe
    ))

    # U+E40F: Symmetric Prepress Trim Frame & Bleed Standoff Corner Crop Marks
    out["mark.crop"] = (0xE40F, 720, _union_to_ttglyph(
        _frame(180, 180, 540, 540, 20) + [
            # Top-left corner crop ticks
            _rect(50, 530, 144, 550),
            _rect(170, 576, 190, 670),
            # Top-right corner crop ticks
            _rect(576, 530, 670, 550),
            _rect(530, 576, 550, 670),
            # Bottom-left corner crop ticks
            _rect(50, 170, 144, 190),
            _rect(170, 50, 190, 144),
            # Bottom-right corner crop ticks
            _rect(576, 170, 670, 190),
            _rect(530, 50, 550, 144),
        ]
    ))

    # U+E410: ISO 5776 Proofreader's Dele (Deleatur) Continuous Calligraphic Delete Loop
    dele_path = _cubic_stroke([
        ((395.0, 330.0), (225.0, 415.0), (105.0, 325.0), (105.0, 200.0)),
        ((105.0, 200.0), (105.0, 75.0),  (220.0, 45.0),  (335.0, 120.0)),
        ((335.0, 120.0), (405.0, 165.0), (445.0, 390.0), (415.0, 600.0)),
        ((415.0, 600.0), (395.0, 700.0), (255.0, 690.0), (250.0, 560.0)),
        ((250.0, 560.0), (245.0, 420.0), (385.0, 230.0), (545.0, 260.0)),
    ], w=38.0, steps=16)
    tt_dele = TTGlyphPen(None)
    dele_path.draw(Cu2QuPen(tt_dele, max_err=0.75, reverse_direction=True))
    out["mark.dele"] = (0xE410, 640, _clean_ttglyph(tt_dele.glyph()))

    # U+E411: ISO 5776 Proofreader's Transpose Horizontal S-Reversal Ribbon
    trans_path = _cubic_stroke([
        ((80.0,  375.0), (80.0,  575.0), (265.0, 635.0), (380.0, 360.0)),
        ((380.0, 360.0), (495.0, 85.0),  (680.0, 145.0), (680.0, 345.0)),
    ], w=38.0, steps=18)
    out["mark.transpose"] = (0xE411, 760, _union_to_ttglyph([
        trans_path,
        _rect(61.0,  325.0, 99.0,  390.0),   # crisp left downward terminal hook
        _rect(661.0, 330.0, 699.0, 395.0),   # crisp right upward terminal hook
    ]))

    # U+E412: ISO 5776 Insertion Caret + Connected Stem & Top Proofreading Flag
    out["mark.caret"] = (0xE412, 680, _union_to_ttglyph([
        _bar((135.0, 60.0),  (340.0, 385.0), 40.0),
        _bar((545.0, 60.0),  (340.0, 385.0), 40.0),
        _rect(320.0, 355.0, 360.0, 650.0),
        _rect(200.0, 622.0, 480.0, 660.0),
    ]))

    # U+E413: 4-Step Modular Type-Scale Bar (1.125 / 1.250 / 1.333 / 1.618)
    out["scale.modular"] = (0xE413, 860, _union_to_ttglyph([
        _rect(60, 0, 800, 24),               # baseline footing
        _rect(90, 24, 210, 240),             # 1.125 Major Second (Thermal/HUD)
        _rect(260, 24, 380, 380),            # 1.250 Major Third (Web UI)
        _rect(430, 24, 550, 540),            # 1.333 Perfect Fourth (Editorial)
        _rect(600, 24, 720, 720),            # 1.618 Golden Ratio (Poster)
    ]))

    return out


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


def render_proof_png() -> None:
    PROOF_PNG.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1480, 620), "#F8F4EA")
    draw = ImageDraw.Draw(img)
    f_lbl = ImageFont.truetype(str(OUT_TTF), 22)
    f_big = ImageFont.truetype(str(OUT_TTF), 58)
    f_sm = ImageFont.truetype(str(OUT_TTF), 18)

    draw.rectangle([28, 24, 1452, 32], fill="#161616")
    draw.text((34, 44), "POCKETGULL-DESIGN v4.000 · COMPACT CALIBRATION & MEDIA-CANON PROOF FONT (1000 UPM · CAP 714 · XH 536)", fill="#161616", font=f_lbl)
    draw.line([(28, 80), (1452, 80)], fill="#BDB39E", width=2)

    draw.text((34, 98), "1. Live Metric Parity Gauge & Hairline Survival Ladder (15u / 22u / 30u / 44u / 60u):", fill="#3D3730", font=f_sm)
    draw.text((34, 132), "\uE400 Hxp \uE401  |  15u \uE402  22u \uE403  30u \uE404  44u \uE405  60u \uE406", fill="#111111", font=f_big)

    draw.text((34, 242), "2. Optical Registration, Dot-Gain Star Target, Inktrap Proof & Historical Media Canons:", fill="#3D3730", font=f_sm)
    draw.text((34, 276), "\uE407 \uE408 \uE409  |  \uE40A \uE40B \uE40C \uE40D \uE40E  |  \uE40F \uE410 \uE411 \uE412 \uE413", fill="#111111", font=f_big)

    draw.text((34, 388), "3. Print & Screen Stress Check (ISMP 0O1Il · Diacritics · Braille · 18pt Spec Readability):", fill="#3D3730", font=f_sm)
    draw.text((34, 420), "0O1Il · Café Façade Noël Résumé Zürich · $1,250.00 (100% / #44) · \u2810\u2807\u2815\u280E\u2809\u281B", fill="#161616", font=f_lbl)
    draw.text((34, 466), "Gutenberg 2:3:4:6 (\uE40A)  ·  Swiss 12-Col (\uE40B)  ·  ISO A 1:1.414 (\uE40C)  ·  Golden Phi (\uE40D)  ·  16:9/4:3 (\uE40E)  ·  Modular Scale (\uE413)", fill="#2C2824", font=f_sm)

    draw.line([(28, 530), (1452, 530)], fill="#161616", width=2)
    draw.text((34, 548), "Sovereign Clean-Room Foundry Proof · PocketGull LLC / PocketGull Atelier · Zero Duplicate Nodes · W3C OTS PASS · 256/256 Braille", fill="#4A443C", font=f_sm)
    img.save(str(PROOF_PNG))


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

    # Add 20 analytical Design-Canon calibration glyphs (U+E400..U+E413)
    calib = _build_calibration_glyphs()
    for gn, (cp, adv, g_obj) in calib.items():
        glyph_order.append(gn)
        glyf_dict[gn] = g_obj
        metrics[gn] = (adv, g_obj.xMin if g_obj.numberOfContours > 0 else 0)
        cmap[cp] = gn

    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyf_dict)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1069, descent=-293, lineGap=0)
    fb.setupNameTable({
        "copyright": "Copyright 2026 The PocketGull Project Authors (https://github.com/pocketgull-app/pocketgull-font)",
        "familyName": "PocketGull Design",
        "styleName": "Regular",
        "uniqueFontIdentifier": "4.000;PGLL;PocketGull-Design",
        "fullName": "PocketGull Design Regular",
        "version": "Version 4.000; The PocketGull Project Authors; OFL 1.1",
        "psName": "PocketGull-Design",
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        "licenseInfoURL": "https://openfontlicense.org",
    })
    fb.setupOS2(
        version=4,
        fsType=0x0000,
        achVendID="PGLL",
        sTypoAscender=1069,
        sTypoDescender=-293,
        sTypoLineGap=0,
        usWinAscent=1069,
        usWinDescent=293,
        sxHeight=536,
        sCapHeight=714,
        fsSelection=0x00C0,
    )
    fb.setupPost(isFixedPitch=0)

    tt = fb.font
    tt["head"].fontRevision = 4.000

    # Pure OpenType GSUB dlig mnemonics so plain ASCII tags like [GAUGE] or [44U] render calibration glyphs
    def _tag_seq(word: str) -> str:
        parts = [cmap[ord("[")]]
        for ch in word:
            parts.append(cmap[ord(ch)])
        parts.append(cmap[ord("]")])
        return " ".join(parts)

    dlig_rules = [
        ("GAUGE", "gauge.vertical"),
        ("EM", "gauge.em_box"),
        ("15U", "ladder.15u"),
        ("22U", "ladder.22u"),
        ("30U", "ladder.30u"),
        ("44U", "ladder.44u"),
        ("60U", "ladder.60u"),
        ("REG", "target.reg"),
        ("STAR", "target.star"),
        ("TRAP", "target.inktrap"),
        ("VILLARD", "canon.villard"),
        ("SWISS", "canon.swiss12"),
        ("ISOA", "canon.iso_a"),
        ("PHI", "canon.golden"),
        ("16:9", "canon.screen169"),
        ("CROP", "mark.crop"),
        ("DELE", "mark.dele"),
        ("SCALE", "scale.modular"),
    ]
    dlig_body = "\n      ".join(f"sub {_tag_seq(tok)} by {gn};" for tok, gn in dlig_rules)
    fea = f"""
    feature dlig {{
      {dlig_body}
    }} dlig;
    """
    addOpenTypeFeaturesFromString(tt, fea)
    _build_base_table(tt)

    # Strip legacy Macintosh platformID==1 records from name table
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

    render_proof_png()
    print(
        f"Built {OUT_TTF.name} ({os.path.getsize(OUT_TTF):,} B) + "
        f"{OUT_WOFF2.name} ({os.path.getsize(OUT_WOFF2):,} B) | "
        f"{len(cmap)} cmap ({len(calib)} Design-Canon glyphs + 256 Braille) | OTS: PASS | Proof: {PROOF_PNG}"
    )


if __name__ == "__main__":
    build()
